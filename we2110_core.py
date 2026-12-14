"""WE2110 serial protocol layer.

Protocol summary (from HBM command set 1-WE2110/DOC):
  * command   : 3 ASCII chars, e.g. IDN
  * query     : 4 ASCII chars ending in '?', e.g. IDN?
  * parameters: comma separated, strings in double quotes, may be omitted
  * terminator: ';' or LF or CRLF or LFCR
  * response  : always CRLF terminated
        "0"  -> command accepted
        "?"  -> not understood / could not be performed
        "1"  -> scale in motion
        "2"  -> range out
        "3"  -> system error
        "4"  -> device not ready
        other -> requested data
  * the first command must always be Sxx (select unit)

Weight frames (continuous output, AUTO.LO / AUTO.HI):
  factory default : 0x02 (STX) ... 0x03 (ETX)
  this unit       : 0x21 ('!') ... 0x23 ('#')   e.g.  !- 48.700E#
"""

import queue
import re
import threading
import time

import serial
from serial.tools import list_ports as _list_ports

STX, ETX = 0x02, 0x03
BANG, HASH = 0x21, 0x23
CRLF = b"\r\n"

NUM_RE = re.compile(r"(-?)\s*(\d+(?:[.,]\d+)?)")

OK = "0"
NOT_UNDERSTOOD = "?"

RESPONSE_TEXT = {
    "0": "انجام شد",
    "?": "دستور شناخته نشد / اجرا نشد",
    "1": "ترازو در حرکت است",
    "2": "خارج از رنج",
    "3": "خطای سیستم",
    "4": "دستگاه آماده نیست",
}


# --------------------------------------------------------------------- ports
VIRTUAL_PORT = "VIRTUAL:WE2110"


def available_ports():
    """Return [(device, description)] for all serial ports."""
    out = []
    for p in _list_ports.comports():
        desc = p.description or ""
        out.append((p.device, "" if desc == p.device else desc))
    out.append((VIRTUAL_PORT, "شبیه‌ساز داخلی HBM WE2110"))
    return sorted(out, key=lambda x: (x[0] != VIRTUAL_PORT, x[0]))


def open_port(port, baud=9600, timeout=0.05, parity="N", bytesize=8, stopbits=1):
    if port == VIRTUAL_PORT:
        from we2110_simulator import SimulatorSerial
        return SimulatorSerial(timeout=timeout)
    if serial is None:
        raise LinkError("pyserial is not installed")
    stopbits = int(stopbits)
    if stopbits not in (1, 2):
        raise LinkError("stop bits must be 1 or 2")
    parity_code = {"N": serial.PARITY_NONE, "E": serial.PARITY_EVEN,
                   "O": serial.PARITY_ODD}.get(str(parity).upper(), serial.PARITY_NONE)
    bits = serial.SEVENBITS if int(bytesize) == 7 else serial.EIGHTBITS
    stopbits_code = serial.STOPBITS_TWO if stopbits == 2 else serial.STOPBITS_ONE
    return serial.Serial(
        port=port, baudrate=baud, bytesize=bits, parity=parity_code,
        stopbits=stopbits_code, timeout=timeout,
    )


# ---------------------------------------------------------------- weight frame
class FrameParser:
    """Splits a byte stream into frames delimited by start/end characters."""

    def __init__(self, start=None, end=None, max_buf=8192):
        self.start = start
        self.end = end
        self.buf = bytearray()
        self.max_buf = max_buf

    def reset(self):
        self.buf.clear()

    def _detect(self):
        if self.start is not None:
            return True
        if STX in self.buf:
            self.start, self.end = STX, ETX
            return True
        if BANG in self.buf:
            self.start, self.end = BANG, HASH
            return True
        return False

    def feed(self, data):
        """Feed raw bytes, return a list of payload byte strings."""
        self.buf.extend(data)
        if len(self.buf) > self.max_buf:
            del self.buf[: len(self.buf) - self.max_buf]
        if not self._detect():
            return []

        frames = []
        while True:
            try:
                si = self.buf.index(self.start)
            except ValueError:
                self.buf.clear()
                return frames
            if si:
                del self.buf[:si]
            try:
                ei = self.buf.index(self.end, 1)
            except ValueError:
                break
            frames.append(bytes(self.buf[1:ei]))
            del self.buf[: ei + 1]
        return frames


def parse_frame(payload):
    """payload -> dict(weight=float|None, status=str, raw=str)."""
    text = payload.decode("ascii", "replace")
    m = NUM_RE.search(text)
    if not m:
        return {"weight": None, "status": text.strip(), "raw": text}
    sign = -1.0 if m.group(1) == "-" else 1.0
    try:
        value = sign * float(m.group(2).replace(",", "."))
    except ValueError:
        return {"weight": None, "status": text.strip(), "raw": text}
    status = (text[: m.start()] + text[m.end():]).strip()
    return {"weight": value, "status": status, "raw": text}


def parse_msv_weight(reply):
    """Parse the numeric weight from an MSV? reply.

    Firmware/COF combinations may append a unit or status suffix, so unlike
    ordinary parameter replies the whole line is not required to be numeric.
    Returns None when no plausible numeric value is present.
    """
    text = str(reply).strip()
    match = re.search(r"(?<![A-Za-z0-9_])([+-]?)\s*(\d+(?:[.,]\d+)?)", text)
    if not match:
        return None
    try:
        value = float(match.group(2).replace(",", "."))
    except ValueError:
        return None
    return -value if match.group(1) == "-" else value


def strip_frames(raw, start=BANG, end=HASH):
    """Remove complete frame sequences from a raw byte stream."""
    out = bytearray()
    i, n = 0, len(raw)
    while i < n:
        if raw[i] == start:
            j = raw.find(bytes([end]), i + 1)
            if j == -1:
                break
            i = j + 1
            continue
        out.append(raw[i])
        i += 1
    return bytes(out)


# ------------------------------------------------------------------- demux
class Demux:
    """Stateful splitter: separates weight frames from protocol bytes.

    Unlike strip_frames() this keeps its state between reads, so a frame that
    is split across two serial reads is still removed correctly, and completed
    frames are handed back to the caller.
    """

    def __init__(self, start=None, end=None):
        self.start = start
        self.end = end
        self.in_frame = False
        self.protocol = bytearray()
        self._cur = bytearray()

    def reset(self):
        self.in_frame = False
        self.protocol.clear()
        self._cur.clear()

    def feed(self, data):
        """Feed bytes. Returns a list of completed weight-frame payloads."""
        done = []
        for b in data:
            if self.in_frame:
                if b == self.end:
                    self.in_frame = False
                    done.append(bytes(self._cur))
                    self._cur.clear()
                else:
                    self._cur.append(b)
                    if len(self._cur) > 8192:
                        self._cur.clear()
                        self.in_frame = False
                continue
            if self.start is not None and b == self.start:
                self.in_frame = True
                self._cur.clear()
                continue
            if self.start is None:          # learn the delimiters
                if b == BANG:
                    self.start, self.end = BANG, HASH
                    self.in_frame = True
                    self._cur.clear()
                    continue
                if b == STX:
                    self.start, self.end = STX, ETX
                    self.in_frame = True
                    self._cur.clear()
                    continue
            self.protocol.append(b)
            if len(self.protocol) > 65536:
                del self.protocol[:-8192]
        return done

    def take_line(self):
        """Return the first CRLF terminated protocol line, or None.

        Only CRLF terminated data counts as a response - the WE2110 always
        terminates responses with CRLF. Anything else is either the tail of a
        weight frame joined mid-way or line noise, so it is never a response.
        """
        i = self.protocol.find(CRLF)
        if i < 0:
            return None
        line = bytes(self.protocol[:i])
        del self.protocol[: i + 2]
        return line.strip(b"\x00 !#\x02\x03\r\n")

    def junk(self):
        """Bytes sitting in the buffer without a CRLF - discardable noise."""
        return len(self.protocol)

    def text(self):
        return bytes(self.protocol).decode("latin-1", "replace")


class LinkError(Exception):
    pass


# -------------------------------------------------------------------- device
class Device:
    """One WE2110 on a serial port.

    A single reader thread owns the port, so the continuous weight stream and
    the command responses never fight over the handle. Weight frames are
    delivered through `on_frame`; protocol lines are matched to the command
    that is currently waiting.
    """

    def __init__(self, port, baud=9600, on_frame=None, on_error=None, sniff=0.35,
                 parity="N", bytesize=8, stopbits=1):
        self.port = port
        self.baud = baud
        self.parity = parity
        self.bytesize = bytesize
        self.stopbits = int(stopbits)
        if self.stopbits not in (1, 2):
            raise LinkError("stop bits must be 1 or 2")
        self.ser = open_port(port, baud, parity=parity, bytesize=bytesize,
                             stopbits=self.stopbits)
        self.is_simulated = bool(getattr(self.ser, "is_simulated", False))
        self.demux = Demux()
        self.address = None
        self.log = []                 # [(dir, text)]
        self._log_max = 3000
        self.on_frame = on_frame
        self.on_error = on_error
        self.raw_sink = None          # optional callable(bytes) for raw monitoring
        self.delims = None

        self._cmd_lock = threading.RLock()
        self._resp_event = threading.Event()
        self._resp_lock = threading.Lock()
        self._resp_line = None
        self._running = True

        # Learn the frame delimiters BEFORE the reader thread starts - two
        # threads must never read the same serial handle.
        if sniff:
            self.delims = self._sniff(sniff)

        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _sniff(self, seconds):
        seen = bytearray()
        t0 = time.time()
        while time.time() - t0 < seconds:
            try:
                chunk = self.ser.read(256)
            except Exception:
                return None
            if chunk:
                seen.extend(chunk)
        if not seen:
            return None
        if STX in seen and ETX in seen:
            self.demux.start, self.demux.end = STX, ETX
        elif BANG in seen and HASH in seen:
            self.demux.start, self.demux.end = BANG, HASH
        else:
            return None
        self.demux.reset()
        return (self.demux.start, self.demux.end)

    # -- reader ------------------------------------------------------------
    def _run(self):
        while self._running:
            try:
                chunk = self.ser.read(256)
            except Exception as exc:
                self._running = False
                if self.on_error:
                    try:
                        self.on_error(str(exc))
                    except Exception:
                        pass
                return
            if not chunk:
                continue
            sink = self.raw_sink
            if sink:
                try:
                    sink(chunk)
                except Exception:
                    pass
            for payload in self.demux.feed(chunk):
                if self.on_frame:
                    try:
                        self.on_frame(payload)
                    except Exception as exc:
                        self._note("!!", "frame callback: %s" % exc)
            while True:
                line = self.demux.take_line()
                if line is None:
                    break
                text = line.decode("latin-1", "replace")
                self._note("<<", text)
                with self._resp_lock:
                    if self._resp_line is None:
                        self._resp_line = text
                    self._resp_event.set()

    def _note(self, direction, text):
        self.log.append((direction, text))
        if len(self.log) > self._log_max:
            del self.log[: len(self.log) - self._log_max]

    # -- lifecycle ---------------------------------------------------------
    def close(self):
        self._running = False
        with self._resp_lock:
            self._resp_event.set()
        try:
            self._thread.join(timeout=0.8)
        except Exception:
            pass
        try:
            if self.ser and self.ser.is_open:
                self.ser.close()
        except Exception:
            pass

    @property
    def is_open(self):
        return bool(self._running and self.ser and self.ser.is_open)

    # -- low level ---------------------------------------------------------
    def _write(self, text):
        try:
            payload = text.encode("latin-1")
        except UnicodeEncodeError as exc:
            raise LinkError(
                "متن فرمان شامل نویسه‌ای خارج از Latin-1 است؛ ارسال برای جلوگیری از جایگزینی داده لغو شد."
            ) from exc
        self.ser.write(payload)
        self.ser.flush()
        self._note(">>", text)

    def sniff_delimiters(self, seconds=0.4):
        """Return the frame delimiters learned at open time (never re-reads)."""
        return self.delims

    # -- command / response ------------------------------------------------
    def command(self, cmd, addr=None, timeout=1.0):
        """Send one command/query. Returns the response line or None."""
        with self._cmd_lock:
            if not self.is_open:
                raise LinkError("port is closed")

            if addr is not None:
                self.address = addr
                self._write("S%02d;" % addr)
                time.sleep(0.03)

            # Clear the previous reply and write atomically with respect to
            # the reader thread. Otherwise a late line can race between clear
            # and write, or a second line can overwrite the current response.
            with self._resp_lock:
                self._resp_line = None
                self._resp_event.clear()
                self._write(cmd + ";")

            if self._resp_event.wait(timeout):
                with self._resp_lock:
                    line = self._resp_line
                    self._resp_line = None
                    self._resp_event.clear()
                return line
            with self._resp_lock:
                self._resp_line = None
                self._resp_event.clear()
            if self.demux.junk():
                self._note("<<", "(%d bytes without CRLF, ignored)" % self.demux.junk())
            self.demux.protocol.clear()
            return None

    def select(self, addr, timeout=0.6):
        """Sxx must be the first thing sent. True when the unit answers."""
        r = self.command("ADR?", addr=addr, timeout=timeout)
        if r is None or r.strip() == NOT_UNDERSTOOD:
            return False
        self.address = addr
        return True

    def query(self, cmd, timeout=1.0):
        """Query returning data; raises LinkError when the unit rejects it."""
        r = self.command(cmd, timeout=timeout)
        if r is None:
            raise LinkError("بدون پاسخ به %s" % cmd)
        r = r.strip()
        if r == NOT_UNDERSTOOD:
            raise LinkError("%s رد شد (?)" % cmd)
        return r

    def query_quiet(self, cmd, timeout=0.7):
        """Query returning data, or None instead of raising."""
        try:
            result = self.query(cmd, timeout)
            if result is not None and str(result).strip() == NOT_UNDERSTOOD:
                return None
            return result
        except LinkError:
            return None

    def execute(self, cmd, timeout=1.0):
        """Send a set-command. Returns (code, message)."""
        r = self.command(cmd, timeout=timeout)
        if r is None:
            return None, "بدون پاسخ (تایم‌اوت)"
        r = r.strip()
        return r, RESPONSE_TEXT.get(r, r)

    # -- scanning ----------------------------------------------------------
    def scan(self, addresses=range(32), timeout=0.3, progress=None, cancel=None):
        """Find every address that answers. Returns {addr: ADR value}."""
        found = {}
        for a in addresses:
            if cancel and cancel():
                break
            if progress:
                progress(a)
            try:
                r = self.command("ADR?", addr=a, timeout=timeout)
            except LinkError:
                break
            if r is not None:
                r = r.strip()
                if r and r != NOT_UNDERSTOOD:
                    found[a] = r
        return found


# ------------------------------------------------------------------ polling
class Poller(threading.Thread):
    """Repeatedly query MSV? to read the weight when the unit is in NET mode.

    In NET mode Serial 1 does not stream weight by itself - the master has to
    ask for it. Sxx is sent once, then MSV? is polled at `interval`.
    """

    def __init__(self, dev, addr, interval=0.2, timeout=0.6):
        super().__init__(daemon=True)
        self.dev = dev
        self.addr = addr
        self.interval = interval
        self.timeout = timeout
        self.values = queue.Queue()
        self._stop_event = threading.Event()

    def run(self):
        try:
            ok = self.dev.select(self.addr)
        except LinkError as exc:
            self.values.put(("__error__", str(exc)))
            return
        if not ok:
            self.values.put(("__error__",
                             "دستگاه به آدرس %d پاسخ نداد" % self.addr))
            return
        while not self._stop_event.is_set():
            try:
                r = self.dev.command("MSV?", addr=None, timeout=self.timeout)
            except LinkError as exc:
                self.values.put(("__error__", str(exc)))
                return
            if r is not None:
                self.values.put(("ok", r))
            self._stop_event.wait(self.interval)

    def stop(self):
        self._stop_event.set()


# ----------------------------------------------------------------- parameters
# (key, query, setter-or-None, indexed?, description)
# indexed -> the query takes a number: LBT?1 ... and the setter takes it too.
PARAMS = [
    ("IDN", "IDN?", None,   False, "شناسه دستگاه (مدل، شماره سریال، نرم‌افزار)"),
    ("ADR", "ADR?", "ADR",  False, "آدرس شبکه 00 تا 31"),
    ("BDR", "BDR?", "BDR",  False, "نرخ باد / پریتی / بیت داده / بیت استاپ / ترمینیشن"),
    ("COF", "COF?", "COF",  False, "فرمت خروجی وزن (MSV)"),
    ("ASF", "ASF?", "ASF",  False, "تنظیمات فیلتر"),
    ("AFT", "AFT?", "AFT",  False, "فرمت خودکار سفارشی"),
    ("TAS", "TAS?", "TAS",  False, "حالت Gross / Net"),
    ("ENU", "ENU?", "ENU",  False, "واحد وزن"),
    ("TAV", "TAV?", "TAV",  False, "مقدار تار"),
    ("WMD", "WMD?", "WMD",  False, "حالت توزین (Single / Dual / ...)"),
    ("MTD", "MTD?", "MTD",  False, "تنظیمات تشخیص حرکت"),
    ("ICR", "ICR?", "ICR",  False, "نرخ اندازه‌گیری"),
    ("CWT", "CWT?", "CWT",  False, "وزنه کالیبراسیون"),
    ("ZST", "ZST?", "ZST",  False, "تنظیمات صفر"),
    ("PRS", "PRS?", "PRS",  False, "تنظیمات Serial 2 / پرینتر"),
    ("PFT", "PFT?", "PFT",  False, "فرمت تیکت مشتری"),
    ("QAF", "QAF?", "QAF",  False, "تاریخ سرویس / QA"),
    ("CLK", "CLK?", "CLK",  False, "ساعت و تاریخ داخلی دستگاه"),
    ("DPF", "DPF?", "DPF",  False, "پسورد Full (000000 = بدون قفل)"),
    ("DPS", "DPS?", "DPS",  False, "پسورد Safe"),
    ("IAD", "IAD?", "IAD",  True,  "ساختار رنج (Max / e / اعشار / x10)"),
    ("LIC", "LIC?", "LIC",  True,  "نقاط لینریزاسیون"),
    ("LIV", "LIV?", "LIV",  True,  "تنظیمات ست‌پوینت (Limit switch)"),
    ("LBT", "LBT?", "LBT",  True,  "قفل کلیدها"),
    ("PST", "PST?", "PST",  True,  "خطوط هدر پرینت"),
    ("RBT", "RBT?", "RBT",  True,  "توابع ورودی ریموت"),
    ("MDD", "MDD?", "MDD",  True,  "کالیبراسیون / انتقال کالیبراسیون"),
    # read-only
    ("TDD", "TDD?", None,   False, "شمارنده تجاری (Trade counter)"),
    ("ESR", "ESR?", None,   False, "وضعیت خطا"),
    ("VAL", "VAL?", None,   False, "قرائت جاری در mV/V"),
    ("LDW", "LDW?", None,   False, "وضعیت کالیبراسیون صفر"),
    ("LWT", "LWT?", None,   False, "وضعیت کالیبراسیون اسپن"),
    ("POR", "POR?", None,   False, "وضعیت خروجی‌ها و ورودی‌ها"),
    ("MSV", "MSV?", None,   False, "قرائت وزن"),
]

# how many indices to probe for the indexed parameters
INDEX_COUNT = {"IAD": 2, "LIC": 5, "LIV": 4, "LBT": 4, "PST": 6, "RBT": 4, "MDD": 1}

# parameters that must never be written back automatically
READ_ONLY = {"IDN", "TDD", "ESR", "VAL", "LDW", "LWT", "POR", "MSV", "CLK"}

# parameters that bump the trade counter when written
# Commands that always increment the P54 trade counter when written.
# CWT requires TDD1 but does NOT increment the counter; ZST is field-sensitive.
TRADE_GUARDED = {"IAD", "ICR", "LDW", "LWT", "LIC", "MDD", "MTD", "WMD", "ENU"}
GENERIC_RESTORE_BLOCKED = {"ADR", "BDR", "DPF", "DPS", "CLK", "TAV", "MDD"}


def command_is_trade(command):
    """Return whether a P54 command can increment the trade counter."""
    cmd = str(command or "").strip().upper()
    if len(cmd) < 3 or not re.match(r"^[A-Z]{3}", cmd):
        return False
    base, tail = cmd[:3], cmd[3:]
    if tail.startswith("?"):
        return False
    if base in TRADE_GUARDED:
        return True
    if base == "ZST":
        fields = tail.split(",")
        return any(field.strip() for field in fields[1:4])
    return False


def trade_metadata_for_key(key):
    base = str(key or "").upper()[:3]
    return base in TRADE_GUARDED or base == "ZST"


def device_identity_compatible(backup_idn, live_idn):
    """Allow cross-unit restore only when model and firmware identity match.

    The serial number is intentionally not part of the compatibility key:
    the application exists to copy settings between indicators. Unknown IDN
    formats remain strict (exact-string match only).
    """
    backup = str(backup_idn or "").strip()
    live = str(live_idn or "").strip()
    if backup == live and backup:
        return True
    pattern = re.compile(r'\s*([A-Z]{0,4})"([^"]+)","([^"]+)",([^,\s]+)\s*', re.I)
    left = pattern.fullmatch(backup)
    right = pattern.fullmatch(live)
    if not left or not right:
        return False
    return (left.group(1).strip().casefold(), left.group(2).strip().casefold(),
            left.group(4).strip().casefold()) == (
        right.group(1).strip().casefold(), right.group(2).strip().casefold(),
        right.group(4).strip().casefold()
    )


def parse_por(value):
    """Parse the eight POR? flags: outputs 1..4 followed by inputs 1..4."""
    parts = [part.strip() for part in str(value if value is not None else "").split(",")]
    if len(parts) != 8 or any(part not in {"0", "1"} for part in parts):
        return None
    return {"outputs": tuple(parts[:4]), "inputs": tuple(parts[4:])}


def parse_bdr(value):
    """Decode WE2110 BDR? as baud code, parity, data bits, stop bits and termination."""
    try:
        parts = [part.strip() for part in str(value).split(",")]
        if len(parts) < 5:
            return None
        baud_map = {1: 300, 2: 600, 3: 1200, 4: 2400,
                    5: 4800, 6: 9600, 7: 19200}
        parity_map = {0: "N", 1: "O", 2: "E"}
        baud_code = int(parts[0])
        parity_code = int(parts[1])
        bytesize = int(parts[2])
        stopbits = int(parts[3])
        if baud_code not in baud_map or parity_code not in parity_map:
            return None
        if bytesize not in (7, 8) or stopbits not in (1, 2):
            return None
        termination = {"0": "0", "1": "1", "-": "0", "t": "1"}.get(parts[4])
        if termination is None:
            return None
        return {
            "baud": baud_map[baud_code], "baud_code": baud_code,
            "parity": parity_map[parity_code], "parity_code": parity_code,
            "bytesize": bytesize, "stopbits": stopbits,
            "termination": termination,
        }
    except (TypeError, ValueError):
        return None


def bdr_mismatches(config, baud, parity, bytesize, stopbits):
    if not config:
        return ["BDR? نامعتبر یا ناقص است"]
    mismatches = []
    if int(baud) != config["baud"]:
        mismatches.append("baud دستگاه %s / PC %s" % (config["baud"], baud))
    if str(parity).upper() != config["parity"]:
        mismatches.append("parity دستگاه %s / PC %s" % (config["parity"], parity))
    if int(bytesize) != config["bytesize"]:
        mismatches.append("data bits دستگاه %s / PC %s" % (config["bytesize"], bytesize))
    if int(stopbits) != config["stopbits"]:
        mismatches.append("stop bits دستگاه %s / PC %s" % (config["stopbits"], stopbits))
    return mismatches


def trade_preflight(link, count, limit=60000):
    """Read TDD and refuse a batch that would reach the irreversible lock limit."""
    try:
        count = int(count)
    except (TypeError, ValueError):
        return {"ok": False, "before": None, "projected": None,
                "reason": "تعداد نوشتن تجاری معتبر نیست."}
    if count <= 0:
        return {"ok": True, "before": None, "projected": None, "reason": ""}
    access = link.query_quiet("DPF?", timeout=0.8)
    if access is None or str(access).strip() not in {"0", "1"}:
        return {"ok": False, "before": None, "projected": None,
                "reason": "وضعیت قفل Full از DPF? قابل تأیید نیست؛ هیچ فرمان تجاری ارسال نشد."}
    if str(access).strip() == "1":
        return {"ok": False, "before": None, "projected": None,
                "reason": "دسترسی Full دستگاه قفل است؛ ابتدا رمز شش‌رقمی DPF را در صفحه اتصال وارد کنید."}
    raw = link.query_quiet("TDD?", timeout=0.8)
    if raw is None or not re.fullmatch(r"\s*\d+\s*", str(raw)):
        return {"ok": False, "before": None, "projected": None,
                "reason": "خواندن TDD ناموفق بود؛ برای جلوگیری از قفل دستگاه، نوشتن لغو شد."}
    before = int(str(raw).strip())
    projected = before + count
    if projected >= int(limit):
        return {"ok": False, "before": before, "projected": projected,
                "reason": "این عملیات شمارنده TDD را به %d می‌رساند یا از آن عبور می‌دهد؛ دستگاه ممکن است قفل شود." % projected}
    return {"ok": True, "before": before, "projected": projected, "reason": ""}


def validate_manual_command(text):
    """Validate one console command and classify writes needing TDD protection."""
    command = str(text or "").strip()
    try:
        command.encode("latin-1")
    except UnicodeEncodeError:
        return {"ok": False, "command": "", "trade": False,
                "reason": "متن فرمان شامل نویسه‌ای خارج از Latin-1 است؛ ارسال برای جلوگیری از جایگزینی داده لغو شد."}
    if command.endswith(";"):
        command = command[:-1].strip()
    if not command:
        return {"ok": False, "command": "", "trade": False,
                "reason": "دستور خالی است."}
    if any(ch in command for ch in (";", "\r", "\n", "\x00")) or any(ord(ch) < 32 for ch in command):
        return {"ok": False, "command": "", "trade": False,
                "reason": "در هر بار فقط یک دستور مجاز است؛ جداکننده و نویسه کنترلی پذیرفته نمی‌شود."}
    upper = command.upper()
    match = re.match(r"^([A-Z]{3})", upper)
    if not match:
        return {"ok": False, "command": "", "trade": False,
                "reason": "ساختار دستور معتبر نیست."}
    base = match.group(1)
    query = bool(re.match(r"^[A-Z]{3}\?\d*$", upper))
    if base == "PRS" and not query:
        if not command.startswith("PRS,"):
            return {"ok": False, "command": "", "trade": False,
                    "reason": "دستور PRS باید با ویرگول پس از نام فرمان نوشته شود؛ نمونه: PRS,2,3,,2,3"}
        if not valid_prs_offsets(command[4:]):
            return {"ok": False, "command": "", "trade": False,
                    "reason": "PRS4 باید بین ۰ تا ۲۰ و PRS5 بین ۰ تا ۱۰ باشد؛ مقدار نامعتبر ارسال نشد."}
    if not query and base in {"ADR", "BDR", "TDD", "MDD", "LDW", "LWT", "IDN", "POR", "CDL", "TAR", "RES", "STP", "DPF", "DPS", "CLK", "TAV"}:
        return {"ok": False, "command": "", "trade": False,
                "reason": "این فرمان نوشتن از کنسول عمومی مجاز نیست؛ از روند اختصاصی و محافظت‌شده استفاده کنید."}
    if not query:
        definition = next((item for item in PARAMS if item[0] == base), None)
        if definition is None or definition[2] is None or base in READ_ONLY:
            return {"ok": False, "command": "", "trade": False,
                    "reason": "نوشتن این فرمان در برنامه پیاده‌سازی و ممیزی نشده است؛ فقط Query آن مجاز است."}
    return {"ok": True, "command": command,
            "trade": (not query and command_is_trade(command)), "reason": ""}


def restore_values_equal(base, index, current, target):
    """Compare readback with backup while accounting for echoed IAD/LIV index."""
    current_text = str(current).strip()
    target_text = str(target).strip()
    if base in {"IAD", "LIV"} and index is not None:
        prefix = "%s," % index
        if current_text.startswith(prefix):
            current_text = current_text[len(prefix):]
        if target_text.startswith(prefix):
            target_text = target_text[len(prefix):]
    if base == "PRS":
        # PRS? omits PRS3; compare the common visible fields consistently.
        current_text = normalize_prs_query(current_text)
        target_text = normalize_prs_query(target_text)
    return current_text == target_text


def read_one(link, key, index=None, timeout=0.7):
    """Query a single parameter, with or without an index. None on no answer."""
    cmd = "%s?" % key if index is None else "%s?%d" % (key, index)
    return link.query_quiet(cmd, timeout)


def read_group(link, specs, timeout=0.7, progress=None, cancel=None):
    """Read a list of (key, index) pairs.

    Returns {(key, index): raw_answer_or_None}. Used by the form pages, which
    need the raw comma separated answer rather than a parsed value.
    """
    out = {}
    total = len(specs)
    for n, spec in enumerate(specs):
        if cancel and cancel():
            break
        key, index = spec
        if progress:
            progress(n, total, "%s%s" % (key, "" if index is None else index))
        out[spec] = read_one(link, key, index, timeout)
    return out


def write_group(link, commands, timeout=1.2, progress=None, cancel=None):
    """Send a list of (label, command) pairs with live trade-budget checks."""
    results = []
    total = len(commands)
    remaining_trade = sum(1 for _label, cmd in commands if command_is_trade(cmd))
    for n, (label, cmd) in enumerate(commands):
        if cancel and cancel():
            break
        if progress:
            progress(n, total, label)
        is_trade = command_is_trade(cmd)
        if is_trade:
            budget_now = trade_preflight(link, remaining_trade)
            if not budget_now["ok"]:
                results.append((label, cmd, "blocked", budget_now["reason"]))
                continue
        try:
            code, msg = link.execute(cmd, timeout=timeout)
        except LinkError as exc:
            code, msg = None, str(exc)
        results.append((label, cmd, code, msg))
        if is_trade and code == "0":
            remaining_trade = max(0, remaining_trade - 1)
    return results


def read_all(link, timeout=0.8, progress=None, cancel=None):
    """Query every parameter. Returns a list of dicts.

    A parameter that does not answer is recorded with value None so the backup
    still shows the full structure of the unit.
    """
    out = []
    total = len(PARAMS)
    for n, (key, query, setter, indexed, desc) in enumerate(PARAMS):
        if cancel and cancel():
            break
        if progress:
            progress(n, total, key)
        if indexed:
            for i in range(1, INDEX_COUNT.get(key, 4) + 1):
                if cancel and cancel():
                    break
                val = link.query_quiet("%s%d" % (query, i), timeout)
                if val is not None:
                    out.append({
                        "key": "%s%d" % (key, i), "query": "%s%d" % (query, i),
                        "setter": setter, "index": i, "value": val,
                        "writable": key not in READ_ONLY,
                        "trade": trade_metadata_for_key(key), "desc": desc,
                    })
        else:
            val = link.query_quiet(query, timeout)
            out.append({
                "key": key, "query": query, "setter": setter, "index": None,
                "value": val, "writable": (setter is not None and key not in READ_ONLY),
                "trade": trade_metadata_for_key(key), "desc": desc,
            })
    return out


COF_BINARY_FORMATS = frozenset((0, 2, 4, 6, 8))
COF_ASCII_FORMATS = frozenset((1, 3, 5, 7, 9, 10, 11))


def parse_cof_format(value):
    try:
        match = re.match(r"^\s*(\d+)", str(value if value is not None else ""))
        number = int(match.group(1)) if match else None
        return number if number in COF_BINARY_FORMATS | COF_ASCII_FORMATS else None
    except (TypeError, ValueError):
        return None


def is_ascii_cof(value):
    return parse_cof_format(value) in COF_ASCII_FORMATS


def is_binary_cof(value):
    return parse_cof_format(value) in COF_BINARY_FORMATS


def prs_query_to_par_fields(value):
    """Map PRS? reply fields to the legacy PAR parameter names."""
    parts = str(value or "").split(",")
    if len(parts) >= 6:
        return {"PRS%d" % n: parts[n - 1] for n in range(1, 7)}
    if len(parts) == 5:
        return {
            "PRS1": parts[0], "PRS2": parts[1],
            "PRS4": parts[2], "PRS5": parts[3], "PRS6": parts[4],
        }
    return {}


def normalize_prs_query(value):
    """Expand the five PRS? reply fields to six setter positions.

    The query omits PRS3; the setter keeps that position empty to preserve it.
    """
    parts = str(value or "").split(",")
    if len(parts) == 5:
        parts.insert(2, "")
    return ",".join(parts)


def valid_prs_offsets(value):
    """Validate HBM PRS4 (columns 0..20) and PRS5 (rows 0..10)."""
    parts = str(value or "").split(",")
    if len(parts) > 6:
        return False
    for position, maximum in ((3, 20), (4, 10)):
        if position >= len(parts) or not parts[position].strip():
            continue
        try:
            number = int(parts[position].strip())
        except ValueError:
            return False
        if not 0 <= number <= maximum:
            return False
    return True


def build_command(it, include_indexed=True):
    """Build a safe setter command from a known WE2110 parameter item.

    Backup files are user-controlled input. Never trust their setter, writable
    flag, or command text: derive the only permitted setter from PARAMS and
    reject command separators/control characters before writing to hardware.
    """
    key = str(it.get("key", "")).upper()
    match = re.fullmatch(r"([A-Z]{3})([1-9][0-9]*)?", key)
    if not match:
        return None
    base, index_text = match.groups()
    spec = next((p for p in PARAMS if p[0] == base), None)
    if spec is None:
        return None
    expected_setter, indexed = spec[2], spec[3]
    if not expected_setter or base in READ_ONLY:
        return None
    # Older JSON/TXT backups may omit the setter metadata. The setter is
    # always derived from the trusted PARAMS table above; a supplied setter is
    # accepted only when it agrees, and is never used to construct the command.
    supplied_setter = it.get("setter")
    if supplied_setter not in (None, "", expected_setter):
        return None
    if indexed:
        if not include_indexed or index_text is None:
            return None
        index = int(index_text)
        if index < 1 or index > INDEX_COUNT.get(base, 0):
            return None
    elif index_text is not None:
        return None

    value = str(it.get("value") if it.get("value") is not None else "")
    if not value or len(value) > 4096 or any(ch in value for ch in (";", "\r", "\n", "\x00")):
        return None
    try:
        value.encode("latin-1")
    except UnicodeEncodeError:
        return None
    if base == "PRS":
        value = normalize_prs_query(value)
        if not valid_prs_offsets(value):
            return None
    if base == "COF":
        cof = parse_cof_format(value)
        if cof is None:
            return None
        return "COF%d" % cof
    if indexed:
        head = value.split(",")[0].strip().strip('"')
        # Only IAD and LIV echo the index in their replies. LIC, PST, LBT,
        # RBT and MDD return payload-only values, even when the first value
        # happens to equal the selected index.
        if base in ("IAD", "LIV") and head == str(index):
            return "%s%s" % (expected_setter, value)
        return "%s%d,%s" % (expected_setter, index, value)
    if base == "PRS":
        return "%s,%s" % (expected_setter, value)
    return "%s%s" % (expected_setter, value)



def plan_restore(link, items, include_indexed=True):
    """Build a read-before-write restore plan without changing the indicator.

    The plan verifies the backup identity, deduplicates keys, skips values that
    already match, and protects communication/calibration-critical settings.
    """
    plan = {
        "writes": [], "unchanged": [], "blocked": [], "errors": [],
        "tdd_before": None, "trade_writes": 0, "estimated_tdd": None,
        "fatal": False,
    }
    if not isinstance(items, (list, tuple)):
        plan["fatal"] = True
        plan["errors"].append("ساختار فهرست پارامترهای بکاپ معتبر نیست؛ Restore لغو شد.")
        return plan

    by_key = {}
    duplicates = set()
    for it in items:
        if not isinstance(it, dict):
            plan["blocked"].append({
                "key": "<invalid>", "reason": "رکورد پارامتر ساختار معتبری ندارد"
            })
            continue
        key = str(it.get("key", "")).upper()
        if not key:
            plan["blocked"].append({
                "key": "<empty>", "reason": "رکورد فاقد شناسه پارامتر است"
            })
            continue
        if key in by_key:
            duplicates.add(key)
        else:
            by_key[key] = it

    for key in duplicates:
        by_key.pop(key, None)
        plan["blocked"].append({
            "key": key, "reason": "کلید تکراری در فایل بکاپ؛ برای جلوگیری از نوشتن دوگانه حذف شد"
        })
    if "IDN" in duplicates:
        plan["fatal"] = True
        plan["errors"].append("شناسه دستگاه در بکاپ تکراری است؛ Restore لغو شد.")
        return plan

    backup_idn = by_key.get("IDN", {}).get("value")
    if backup_idn in (None, ""):
        plan["fatal"] = True
        plan["errors"].append(
            "فایل بکاپ فاقد شناسه دستگاه (IDN) است؛ برای جلوگیری از بازیابی روی دستگاه اشتباه، Restore لغو شد."
        )
        return plan
    live_idn = link.query_quiet("IDN?", timeout=0.8)
    if live_idn is None:
        plan["fatal"] = True
        plan["errors"].append("شناسه دستگاه مقصد خوانده نشد؛ امکان تطبیق با بکاپ وجود ندارد.")
        return plan
    if not device_identity_compatible(backup_idn, live_idn):
        plan["fatal"] = True
        plan["errors"].append(
            "مدل یا نسخه نرم‌افزار دستگاه مقصد با بکاپ سازگار نیست؛ "
            "هیچ پارامتری نوشته نشد. شماره سریال متفاوت به‌تنهایی مانع انتقال نیست."
        )
        return plan

    for it in by_key.values():
        key = str(it.get("key", "")).upper()
        try:
            str(it.get("value") if it.get("value") is not None else "").encode("latin-1")
        except UnicodeEncodeError:
            plan["blocked"].append({
                "key": key,
                "reason": "مقدار شامل نویسه‌ای خارج از Latin-1 است و برای جلوگیری از تغییر داده ارسال نمی‌شود",
            })
            continue
        if key == "PRS":
            prs_value = normalize_prs_query(
                it.get("value") if it.get("value") is not None else "")
            if not valid_prs_offsets(prs_value):
                plan["blocked"].append({
                    "key": key,
                    "reason": "PRS4 باید بین ۰ تا ۲۰ و PRS5 بین ۰ تا ۱۰ باشد؛ مقدار نامعتبر ارسال نشد.",
                })
                continue
            it = dict(it)
            it["value"] = prs_value
        cmd = build_command(it, include_indexed)
        if not cmd:
            plan["blocked"].append({
                "key": str(it.get("key", "")).upper(),
                "reason": "پارامتر فقط‌خواندنی، ناشناخته، خارج از محدوده یا دارای مقدار ناسازگار/ناامن است",
            })
            continue
        key = str(it.get("key", "")).upper()
        match = re.fullmatch(r"([A-Z]{3})([1-9][0-9]*)?", key)
        if not match:
            plan["blocked"].append({"key": key, "reason": "شناسه پارامتر نامعتبر"})
            continue
        base, index_text = match.groups()
        query = "%s?%s" % (base, index_text or "")
        current = link.query_quiet(query, timeout=0.8)
        if current is None:
            plan["blocked"].append({
                "key": key, "reason": "خواندن مقدار فعلی از دستگاه ناموفق بود"
            })
            continue
        target = str(it.get("value", "")).strip()
        if restore_values_equal(base, int(index_text) if index_text else None, current, target):
            plan["unchanged"].append(key)
            continue
        if base in GENERIC_RESTORE_BLOCKED:
            reasons = {
                "ADR": "تغییر تنظیم ارتباط نیازمند عملیات جداگانه و اتصال مجدد است",
                "BDR": "تغییر تنظیم ارتباط نیازمند عملیات جداگانه و اتصال مجدد است",
                "DPF": "تغییر رمز Full باید جداگانه و با تأیید صریح انجام شود تا دسترسی دستگاه قفل نشود",
                "DPS": "تغییر رمز Safe باید جداگانه و با تأیید صریح انجام شود تا دسترسی دستگاه قفل نشود",
                "CLK": "ساعت دستگاه داده پویا است و نباید از نسخه پشتیبان قدیمی بازگردانی شود",
                "TAV": "مقدار تار جاری داده پویا است و نباید از نسخه پشتیبان قدیمی بازگردانی شود",
                "MDD": "داده کالیبراسیون MDD فقط با روند اختصاصی و تأیید جداگانه مجاز است",
            }
            plan["blocked"].append({"key": key, "reason": reasons[base]})
            continue
        plan["writes"].append(it)

    for it in plan["writes"]:
        command = build_command(it, include_indexed)
        if command and command_is_trade(command):
            plan["trade_writes"] += 1

    if plan["trade_writes"]:
        budget = trade_preflight(link, plan["trade_writes"])
        plan["tdd_before"] = budget["before"]
        plan["estimated_tdd"] = budget["projected"]
        if not budget["ok"]:
            plan["fatal"] = True
            plan["errors"].append(budget["reason"])
            plan["writes"] = []
            return plan
    return plan


def write_params(link, items, timeout=1.2, dry_run=False, include_indexed=True,
                 progress=None, cancel=None):
    """Write parameters back, echoing each stored value as the setter argument.

    items: list as produced by read_all(). Only writable entries with a value
    are written. Returns a list of dicts with the outcome of every attempt.
    """
    results = []
    todo = []
    for it in items:
        # The low-level writer must not bypass the generic restore exclusions.
        key = str(it.get("key", "")).upper()
        base_match = re.fullmatch(r"([A-Z]{3})(?:[1-9][0-9]*)?", key)
        base = base_match.group(1) if base_match else key
        if base in GENERIC_RESTORE_BLOCKED:
            results.append({"key": key, "cmd": None, "code": "blocked",
                            "message": "این پارامتر فقط با روند اختصاصی قابل تغییر است"})
            continue
        # Do not trust a serialized "writable" flag: backups created by older
        # releases may not contain it (or may contain stale metadata). The
        # trusted PARAMS/READ_ONLY map in build_command is authoritative.
        cmd = build_command(it, include_indexed)
        if cmd:
            todo.append((it, cmd))

    total = len(todo)
    trade_count = sum(1 for _it, cmd in todo if command_is_trade(cmd))
    if trade_count and not dry_run:
        budget = trade_preflight(link, trade_count)
        if not budget["ok"]:
            return [{
                "key": it.get("key", ""), "cmd": cmd, "code": "blocked",
                "message": budget["reason"],
            } for it, cmd in todo]

    remaining_trade = trade_count
    for n, (it, cmd) in enumerate(todo):
        if cancel and cancel():
            break
        if progress:
            progress(n, total, it["key"])
        if dry_run:
            results.append({"key": it["key"], "cmd": cmd, "code": "dry",
                            "message": "فقط آزمایش"})
            continue
        is_trade = command_is_trade(cmd)
        if is_trade and not dry_run:
            budget_now = trade_preflight(link, remaining_trade)
            if not budget_now["ok"]:
                results.append({"key": it["key"], "cmd": cmd, "code": "blocked",
                                "message": budget_now["reason"]})
                continue
        try:
            code, msg = link.execute(cmd, timeout=timeout)
        except LinkError as exc:
            code, msg = None, str(exc)
        results.append({"key": it["key"], "cmd": cmd, "code": code, "message": msg})
        if is_trade and code == "0":
            remaining_trade = max(0, remaining_trade - 1)
    return results


def to_par_text(items, header=None):
    """Render parameters in the same [KEY] / value layout as WE2110.par."""
    lines = []
    if header:
        lines.append(header)
    for it in items:
        if it.get("value") is None:
            continue
        lines.append("[%s]" % it["key"])
        lines.append(str(it["value"]))
    return "\n".join(lines) + "\n"
