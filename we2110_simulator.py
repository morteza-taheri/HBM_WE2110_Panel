"""Deterministic, protocol-level HBM WE2110 simulator.

The simulator implements the same byte-stream contract used by pyserial:
read(), write(), flush(), close(), and is_open. It intentionally operates in
NET mode: commands are answered and weight is supplied through MSV? polling,
which exercises the application's real reader, demultiplexer, command queue,
poller, forms, and backup/restore paths without a physical COM port.
"""
from __future__ import annotations

import math
import queue
import re
import threading
import time


VIRTUAL_PORT = "VIRTUAL:WE2110"
_INDEXED = {"IAD", "LIC", "LIV", "LBT", "PST", "RBT", "MDD"}
_TRADE_GUARDED = {"IAD", "ICR", "LDW", "LWT", "LIC", "MDD", "MTD", "WMD", "ENU"}

_DEFAULTS = {
    "ADR": "1", "IDN": 'WE"WE2110","SIM-0001",P54i',
    "BDR": "6,0,8,1,0", "COF": "3", "ASF": "9,0",
    "AFT": '!- 000.000E#', "TAS": "0", "ENU": "2", "TAV": "0",
    "WMD": "1,1", "MTD": "2", "ICR": "50", "CWT": "60000",
    "ZST": "0,0,3,0", "PRS": "1,1,1,0,0,1",
    "PFT": "0", "QAF": "0,23,7,10", "CLK": "12,0,0,13,12,26",
    "DPF": "000000", "DPS": "000000", "TDD": "17", "ESR": "00C0",
    "VAL": "1.234", "LDW": "0", "LWT": "0", "POR": "0,0,0,0,0,0,0,0",
}
_INDEX_DEFAULTS = {
    "IAD": {1: "60000,3,5,0,0", 2: "6000,3,2,0,0"},
    "LIC": {i: "0,0" for i in range(1, 6)},
    "LIV": {i: "0,1,1,0,0,0,1,0,0" for i in range(1, 5)},
    "LBT": {1: "1", 2: "1", 3: "1"},
    "PST": {1: '"            WEIGHT            "', 2: '"            TICKET            "',
            3: '""', 4: '""', 5: '""', 6: '""'},
    "RBT": {1: "1", 2: "2", 3: "3", 4: "4"},
    "MDD": {1: "0"},
}


def _zst_merge(current, incoming):
    old = (str(current or "0,0,3,0").split(",") + ["0"] * 4)[:4]
    new = list(old)
    for index, value in enumerate(incoming[:4]):
        value = str(value).strip()
        if value:
            new[index] = value
    trade_requested = any(str(incoming[index]).strip()
                           for index in range(1, min(4, len(incoming))))
    return ",".join(new), trade_requested


class SimulatorSerial:
    """Thread-safe in-memory serial endpoint speaking the WE2110 command set."""

    is_simulated = True

    def __init__(self, timeout=0.05, address=1):
        self.timeout = timeout
        self.is_open = True
        self._rx = queue.Queue()
        self._write_lock = threading.RLock()
        self._read_lock = threading.RLock()
        self._read_buffer = bytearray()
        self._state_lock = threading.RLock()
        self._pending = bytearray()
        self._address = int(address)
        self._selected = None
        self._params = dict(_DEFAULTS)
        self._indexed = {key: dict(values) for key, values in _INDEX_DEFAULTS.items()}
        self._trade_count = int(self._params["TDD"])
        self._full_password = "000000"
        self._full_password_set = False
        self._full_locked = False
        self._safe_password = "000000"
        self._safe_password_set = False
        self._saved_params = dict(self._params)
        self._saved_indexed = {key: dict(values) for key, values in self._indexed.items()}
        self._saved_full_password = self._full_password
        self._saved_full_password_set = self._full_password_set
        self._saved_safe_password = self._safe_password
        self._saved_safe_password_set = self._safe_password_set
        self._zero = 0.0
        self._tare = 0.0
        self._weight_origin = time.monotonic()
        self._motion = False

    def _weight(self):
        elapsed = time.monotonic() - self._weight_origin
        return 48.700 + math.sin(elapsed * 0.7) * 0.035 - self._zero - self._tare

    def _reply(self, value):
        self._rx.put((str(value) + "\r\n").encode("latin-1", "replace"))

    @staticmethod
    def _split_args(raw):
        if not raw:
            return ""
        return raw.strip()

    def _handle(self, command):
        command = command.strip().strip("\x00")
        if not command:
            return
        if re.fullmatch(r"S\d{2}", command):
            self._selected = int(command[1:])
            if self._full_password_set:
                self._full_locked = True
            return
        if command == "RES":
            # RES is a silent unit reset, not a factory-default restore.
            # Keep persistent settings and the monotonic trade counter; require
            # the host to select an address again before issuing more commands.
            with self._state_lock:
                self._selected = None
            return

        query = re.fullmatch(r"([A-Z]{3})\?(?:(\d+))?", command)
        if query:
            key, idx_text = query.groups()
            if self._selected != self._address:
                self._reply("?")
                return
            if key == "MSV" and idx_text is None:
                self._reply("%.3f" % self._weight())
                return
            if key == "ADR" and idx_text is None:
                self._reply(str(self._address))
                return
            if key == "TDD" and idx_text is None:
                self._reply(str(self._trade_count))
                return
            if key == "DPF" and idx_text is None:
                self._reply("1" if self._full_password_set and self._full_locked else "0")
                return
            if key == "DPS" and idx_text is None:
                self._reply("1" if self._safe_password_set else "0")
                return
            if key in _INDEXED and idx_text is not None:
                idx = int(idx_text)
                value = self._indexed.get(key, {}).get(idx)
                if key == "LBT" and idx == 4:
                    return
                if value is None:
                    self._reply("?")
                elif key in {"IAD", "LIV"}:
                    self._reply("%d,%s" % (idx, value))
                else:
                    self._reply(value)
                return
            if idx_text is not None:
                self._reply("?")
                return
            value = self._params.get(key)
            if key == "PRS" and value is not None:
                fields = str(value).split(",")
                if len(fields) >= 6:
                    value = ",".join(fields[:2] + fields[3:6])
            self._reply(value if value is not None else "?")
            return

        # Four digital outputs are controlled as a compact POR bit mask.
        # The status query exposes outputs followed by four remote inputs.
        por = re.fullmatch(r"POR([01]{4}|[01],[01],[01],[01])", command)
        if por:
            if self._selected != self._address:
                self._reply("?")
                return
            with self._state_lock:
                states = self._params.get("POR", "0,0,0,0,0,0,0,0").split(",")
                states = (states + ["0"] * 8)[:8]
                states[:4] = list(por.group(1).replace(",", ""))
                self._params["POR"] = ",".join(states)
            self._reply("0")
            return

        # Indexed setter: LIV1,... / IAD2,...; ordinary setters: ADR2 / TAS1.
        match = re.fullmatch(r"([A-Z]{3})(\d+)(?:,(.*))?", command)
        if match:
            key, number, args = match.groups()
            number = int(number)
            if self._selected != self._address:
                self._reply("?")
                return
            if key == "TDD" and args is None:
                if number == 1:
                    self._saved_params = dict(self._params)
                    self._saved_indexed = {name: dict(values)
                                           for name, values in self._indexed.items()}
                    self._saved_full_password = self._full_password
                    self._saved_full_password_set = self._full_password_set
                    self._saved_safe_password = self._safe_password
                    self._saved_safe_password_set = self._safe_password_set
                    if self._full_password_set:
                        self._full_locked = True
                    self._reply("0")
                elif number == 2:
                    self._params = dict(self._saved_params)
                    self._indexed = {name: dict(values)
                                     for name, values in self._saved_indexed.items()}
                    self._full_password = self._saved_full_password
                    self._full_password_set = self._saved_full_password_set
                    self._safe_password = self._saved_safe_password
                    self._safe_password_set = self._saved_safe_password_set
                    if self._full_password_set:
                        self._full_locked = True
                    self._reply("0")
                else:
                    self._reply("?")
                return
            if key == "DPF" and args is None:
                password = "%06d" % number
                if not self._full_password_set:
                    self._full_password = password
                    self._full_password_set = password != "000000"
                    self._full_locked = self._full_password_set
                    self._reply("0")
                elif password == self._full_password:
                    self._full_locked = False
                    self._reply("0")
                else:
                    self._reply("?")
                return
            if key == "ZST":
                incoming = [str(number)] if args is None else [str(number)] + args.split(",")
                merged, trade_changed = _zst_merge(self._params.get("ZST"), incoming)
                if self._full_password_set and self._full_locked and trade_changed:
                    self._reply("?")
                    return
                if trade_changed and self._trade_count >= 60000:
                    self._reply("3")
                    return
                self._params["ZST"] = merged
                if trade_changed:
                    self._bump_trade("ZST", force=True)
                self._reply("0")
                return
            if self._full_password_set and self._full_locked and key in _TRADE_GUARDED:
                self._reply("?")
                return
            if key in _INDEXED:
                if number not in self._indexed.get(key, {}):
                    self._reply("?")
                    return
                if args is not None:
                    if key in _TRADE_GUARDED and self._trade_count >= 60000:
                        self._reply("3")
                        return
                    self._indexed[key][number] = self._split_args(args)
                    self._bump_trade(key)
                self._reply("0")
                return
            if key == "ADR":
                if 0 <= number <= 31:
                    self._address = number
                    self._params["ADR"] = str(number)
                    self._selected = number
                    self._reply("0")
                else:
                    self._reply("2")
                return
            if args is None:
                self._set_param(key, str(number))
            else:
                self._set_param(key, "%d,%s" % (number, args))
            return

        match = re.fullmatch(r"([A-Z]{3})(.*)", command)
        if match:
            key, suffix = match.groups()
            args = suffix[1:] if suffix.startswith(",") else suffix
            if self._selected != self._address:
                self._reply("?")
                return
            if key == "PRS":
                old_fields = (self._params.get("PRS", "1,1,1,0,0,1").split(",") + [""] * 6)[:6]
                incoming = [] if args is None else args.split(",")
                for pos, field in enumerate(incoming[:6]):
                    if field.strip():
                        old_fields[pos] = field
                self._params["PRS"] = ",".join(old_fields)
                self._reply("0")
                return
            if key == "CDL":
                self._zero = self._weight() + self._zero + self._tare
                self._tare = 0.0
                self._reply("0")
                return
            if key == "TAR":
                self._tare = self._weight() + self._tare
                self._reply("0")
                return
            if key == "STP":
                self._reply("0")
                return
            if key == "PRT":
                self._reply("4")
                return
            if key == "ZERO":
                self._zero = self._weight() + self._zero + self._tare
                self._tare = 0.0
                self._reply("0")
                return
            if key == "TAS":
                self._set_param(key, args or "0")
                return
            if key == "ZST":
                incoming = suffix.split(",")
                merged, trade_changed = _zst_merge(self._params.get("ZST"), incoming)
                if self._full_password_set and self._full_locked and trade_changed:
                    self._reply("?")
                    return
                if trade_changed and self._trade_count >= 60000:
                    self._reply("3")
                    return
                self._params["ZST"] = merged
                if trade_changed:
                    self._bump_trade("ZST", force=True)
                self._reply("0")
                return
            if key in {"LDW", "LWT"}:
                if self._full_password_set and self._full_locked:
                    self._reply("?")
                    return
                if self._trade_count >= 60000:
                    self._reply("3")
                    return
                if key == "LDW":
                    self._zero = self._weight() + self._zero + self._tare
                    self._tare = 0.0
                self._bump_trade(key)
                self._reply("0")
                return
            if args is not None:
                self._set_param(key, args)
                return
            self._reply("?")
            return
        self._reply("?")

    def _bump_trade(self, key, force=False):
        if force or key in _TRADE_GUARDED:
            self._trade_count += 1
            self._params["TDD"] = str(self._trade_count)

    def _set_param(self, key, value):
        if key not in _DEFAULTS or key in {"IDN", "TDD", "ESR", "VAL", "LDW", "LWT", "POR", "MSV"}:
            self._reply("?")
            return
        if key in _TRADE_GUARDED and self._trade_count >= 60000:
            self._reply("3")
            return
        self._params[key] = value
        self._bump_trade(key)
        self._reply("0")

    def write(self, data):
        if isinstance(data, str):
            data = data.encode("latin-1", "replace")
        with self._write_lock:
            if not self.is_open:
                raise OSError("simulator port is closed")
            self._pending.extend(data)
            while b";" in self._pending or b"\n" in self._pending:
                semi = self._pending.find(b";")
                lf = self._pending.find(b"\n")
                positions = [p for p in (semi, lf) if p >= 0]
                if not positions:
                    break
                end = min(positions)
                raw = bytes(self._pending[:end])
                del self._pending[:end + 1]
                if raw.endswith(b"\r"):
                    raw = raw[:-1]
                self._handle(raw.decode("latin-1", "replace"))
        return len(data)

    def read(self, size=1):
        """Read up to *size* bytes, preserving FIFO order like pyserial.

        Keep a private remainder buffer instead of putting a partial queue item
        back at the tail: doing that can move the remainder behind a later
        response when the reader and writer run concurrently.
        """
        size = max(0, int(size))
        if size == 0 or not self.is_open:
            return b""
        timeout = self.timeout
        with self._read_lock:
            # A virtual endpoint has no UART byte-arrival delay. Wait only for
            # the first available chunk, then drain already-queued chunks
            # without imposing a physical-port sized read latency on every
            # short protocol response.
            if not self._read_buffer and self.is_open:
                try:
                    if timeout is None:
                        self._read_buffer.extend(self._rx.get())
                    elif float(timeout) <= 0:
                        self._read_buffer.extend(self._rx.get_nowait())
                    else:
                        self._read_buffer.extend(self._rx.get(timeout=float(timeout)))
                except queue.Empty:
                    pass
            while len(self._read_buffer) < size and self.is_open:
                try:
                    self._read_buffer.extend(self._rx.get_nowait())
                except queue.Empty:
                    break
            count = min(size, len(self._read_buffer))
            result = bytes(self._read_buffer[:count])
            del self._read_buffer[:count]
            return result

    def flush(self):
        return None

    def reset_input_buffer(self):
        with self._read_lock:
            self._read_buffer.clear()
            while True:
                try:
                    self._rx.get_nowait()
                except queue.Empty:
                    break

    def close(self):
        # Wake a reader blocked with timeout=None before clearing its buffer.
        self.is_open = False
        self._rx.put(b"")
        with self._read_lock:
            self._read_buffer.clear()
