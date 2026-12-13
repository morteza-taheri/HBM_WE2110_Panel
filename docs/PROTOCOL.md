# Protocol notes — HBM WE2110

Everything below was established against a real unit
(`WE"WE2110","3137782",P54i`, address 1, 9600 baud, `n81-2-`) and cross-checked
against the HBM command set document `1-WE2110/DOC` and the 2002
`WE2110_Panel` help texts.

---

## 1. Frame format

### Commands and queries

| Item | Format |
|---|---|
| Command | 3 ASCII characters, e.g. `IDN` |
| Query | 4 ASCII characters ending in `?`, e.g. `IDN?` |
| Parameters | comma separated, strings in double quotes |
| Terminator | `;` or LF or CRLF or LFCR |
| Response terminator | **always CRLF** |

Responses:

| Reply | Meaning |
|---|---|
| `0` | accepted / done |
| `?` | not understood, or could not be performed |
| `1` | scale in motion |
| `2` | range out |
| `3` | system error |
| `4` | device not ready (e.g. printer) |
| anything else | the requested data |

Parameters may be omitted, so `IAD1,,2;` changes only the decimal point.

### First command

> Under all circumstances the first command must be `Sxx` (select unit).

Format: `S%02d;` — e.g. `S01;`. Only `Sxx` and `RES` never answer.

### Continuous weight frames

Delimited by a start and an end character. Factory default is `STX … ETX`
(`0x02 … 0x03`); the unit used here sends `!… #` (`0x21 … 0x23`):

```
!- 48.700E#
```

The application sniffs the delimiters once when the port is opened, then removes
frames from the stream statefully so that a frame split across two serial reads
is still handled correctly.

---

## 2. `SER 1` modes — the reason commands "don't work"

`SER 1` can be `OFF / AUTO.LO / AUTO.HI / SINGLE / NET`.

| Mode | Behaviour |
|---|---|
| `OFF` | silent |
| `AUTO.LO` / `AUTO.HI` | **streams weight continuously and ignores every command** |
| `SINGLE` | one frame per request |
| `NET` | **full command interface**; weight must be polled with `MSV?` |

This cost hours of debugging. `STP;` does not even stop an `AUTO.LO` stream,
which is the giveaway: the unit is transmitting but not listening.

**Consequence for the application:** in `NET` mode nothing arrives by itself, so
after connecting the app waits ~1.4 s; if no frames have been seen it starts
polling `MSV?` every ~220 ms.

### Serial 1 vs Serial 2

| Interface | Pins |
|---|---|
| Serial 1 | 2 = RxD, 3 = TxD, 5 = Gnd, 6–9 = RS-422/485 (TB/TA/RB/RA) — **full duplex** |
| Serial 2 | 3 = TxD, 4 = DTR, 5 = Gnd — **no RxD**, printer / remote display only |

### Physical wiring (verified against HBM operating manual A2181-1.0, page 11)

The following pin numbers are for the **WE2110 side**. The manual's DB9
connector drawing is viewed from the solder side; do not mirror the numbering
when checking a plug from its mating/front side.

**RS-232, Serial 1 (PC/USB-RS232 adapter to WE2110):**

| PC/adapter DB9 signal | PC/adapter pin | WE2110 Serial 1 signal | WE2110 pin |
|---|---:|---|---:|
| TxD | 3 | RxD | 2 |
| RxD | 2 | TxD | 3 |
| GND | 5 | GND | 5 |

This is a **TX/RX crossover (null-modem) connection**, not a pin-for-pin
straight-through cable. Use a genuine RS-232 adapter; do not connect TTL UART
signals directly to the WE2110.

**RS-422/485, Serial 1:**

- WE2110 pins 6–9 are TB, TA, RB, RA respectively.
- Use the HBM full-duplex four-wire connection diagram: host transmit pair
  connects to the WE2110 receive pair, and host receive pair to the WE2110
  transmit pair. Confirm A/B or TA/TB polarity against the actual converter
  terminal labels; naming conventions differ between vendors.
- Do not tie transmit and receive pairs together to create a two-wire bus.
  The cited HBM drawing shows separate transmit/receive pairs; it does not
  provide a two-wire shorting instruction.
- RS-422/485 is selected in the WE2110 SERIAL/BITS configuration. When this
  mode is selected, Serial 2 is not active. Pins 6–9 are shared with Serial 1.
- Configure bus termination only at the physical bus ends and according to
  the actual network topology and HBM interface specification.

**Serial 2 (printer/remote output):** WE2110 pin 3 = TxD, pin 4 = DTR,
pin 5 = GND. It is an output path; it has no receive pin for command
communication. Do not use Serial 2 for this application's bidirectional
command protocol.

HBM specifies shielded connection cables and a broad-area shield connection
to the connector housings at both ends for EMC protection.

Official reference: [HBM WE2110 Operating Manual A2181-1.0, page 11](https://www.hbm.com/fileadmin/mediapool/hbmdoc/technical/a2181.pdf#page=11).

### Optional digital I/O card (ZS) wiring

The application's four-output test and four remote-input status display require
the optional **WE2110/ZS** card. They are not available from the serial DB9
connector and must not be wired to it. The ZS card uses a separate DB15-M
connector; pin numbering below follows the HBM drawing's solder-side view.

| ZS DB15 pin | Signal |
|---:|---|
| 3 | OutCom |
| 1 | Out 1 |
| 9 | Out 2 |
| 2 | Out 3 |
| 10 | Out 4 |
| 6 | InCom |
| 14 | In 1 |
| 7 | In 2 |
| 15 | In 3 |
| 8 | In 4 |
| Connector shell | Cable shield |

**Outputs:** the ZS outputs are transistor/open-collector sinking outputs as shown in the HBM wiring diagram.
Use an external 12–28 V DC supply; HBM specifies a maximum of 0.3 A. Connect
OutCom to the supply return as shown by HBM, and wire each external relay/load
between the positive supply and its corresponding Out1…Out4 pin. Do not drive
a load directly from the PC or from the serial interface.

**Inputs:** use the separate external 12–28 V DC input circuit. Connect InCom
to the supply return and apply the positive input voltage to In1…In4 through
the external contact/switch circuit as shown in the HBM diagram. Do not apply
24 V to any RS-232/RS-422/485 or load-cell connector pin.

The WE2110/ZCC combination card has a different DB15 pinout and analog
signals; do not use the ZS pin table for a ZCC card. The application's digital
I/O functions must be validated against the installed option-card type before
connecting real relays or PLC wiring.

Official reference: [HBM WE2110 Operating Manual A2181-1.0, page 13](https://www.hbm.com/fileadmin/mediapool/hbmdoc/technical/a2181.pdf#page=13).

### Load-cell and supply wiring (hardware reference)

The application does not configure or test the load-cell bridge wiring, but
these WE2110 connector assignments matter when inspecting the complete
installation. The load-cell connector is a separate DB9-M connector:

| DB9 pin | 6-wire load cell | 4-wire load cell |
|---:|---|---|
| 1 | Excitation + | Excitation + |
| 2 | Sense + | not used |
| 9 | Signal + | Signal + |
| 4 | Sense − | not used |
| 3 | Excitation − | Excitation − |
| 8 | Signal − | Signal − |
| Shell | Cable shield | Cable shield |

Use the manufacturer's connection diagram for bridge wiring and shield
termination; do not confuse this load-cell DB9 with the serial interface DB9.

**Identify the power-supply variant from the device label before wiring:**
the AC variant is specified for 110–240 V AC, 48–60 Hz (8 VA); the DC variant is
specified for 12–24 V DC nominal (10 VA; HBM specifications list 10–30 V DC maximum). HBM explicitly warns that connecting 230 V AC to
the 12–24 V DC variant will destroy the unit. Power and internal service work
must be performed by qualified personnel with the unit isolated as specified
in the operating manual.

Official reference: [HBM WE2110 Operating Manual A2181-1.0, pages 5, 11–12](https://www.hbm.com/fileadmin/mediapool/hbmdoc/technical/a2181.pdf).

---

## 3. Reply formats of the indexed parameters

This is the part that bites. Indexed queries do **not** agree on whether the
index is echoed in the reply.

| Query | Example reply | Index echoed? |
|---|---|---|
| `IAD?1` | `1,60000,3,5,0,0` | yes |
| `LIV?1` | `1,0,1,1,0,0,0,1,0,0` | yes |
| `LIC?1` | `0,0` | no |
| `PST?1` | `"            WEIGHT            "` | no |
| `LBT?1` | `1` | no (single value) |
| `RBT?1` | `1` | no (single value) |
| `QAF?` | `0,23,7,10` | not indexed |

Two rules follow:

1. **Strip the leading value only when it equals the index *and* the reply has
   more than one value.** `LBT?1` answers `1`; stripping that would throw the
   value away.
2. **Keep the exact number of slices the unit returned** and send them back
   verbatim. Do not "helpfully" reshape a parameter whose meaning is not fully
   documented — a round trip must be loss free.

### Observed values on the reference unit

```
IDN   WE"WE2110","3137782",P54i     ADR   1
BDR   6,0,8,1,0                     COF   3
ASF   9,0                           ZST   0,0,3,0
TAS   0                             ENU   2          TAV  0
MTD   2                             ICR   50         CWT  60000
PRS   1,1,1,0,0,1                   WMD   1,1
PST1  "            WEIGHT            "
PST2  "            TICKET            "
LBT?1 1    LBT?2 1    LBT?3 1    LBT?4 (no answer)
RBT?1 1    RBT?2 2    RBT?3 3    RBT?4 4
LIV?1 1,0,1,1,0,0,0,1,0,0           (index, then 9 values)
IAD?1 1,60000,3,5,0,0               (index, then 5 values)
IAD?2 2,6000,3,2,0,0
LIC?1 0,0                           POR   0,0,0,0,0,0,0,0
CLK   21,37,54,13,12,26             (hh,mm,ss,dd,mm,yy)
TDD   17                            ESR   00C0
```

`LBT?4` answering nothing suggests this software status exposes only three
lockable buttons even though the 2002 `.par` format has four fields.

---

## 4. Parameter slice layout

The 2002 software writes one field per slice into its `*.par` file, and those
field names are the most reliable description of each argument list:

| Command | Slices | Field names in `.par` |
|---|---|---|
| `ASF` | 2 | `ASF1`, `ASF2` — filter, anti-jitter |
| `ZST` | 4 | `ZST1..4` — zero on start-up, zero tracking, zero range, zero dead band |
| `PRS` | 6 | `PRS1..6` — serial 2 function, printout type, columns, rows, source, reserved |
| `WMD` | 2 | `WMD1`, `WMD2` — weighing mode, industrial / legal for trade |
| `IAD` | 5 | `IAD_Load`, `IAD_Point`, `IAD_Ziffs`, `IAD_Res` (+ 1 undocumented) |
| `LIV` | 9 | `active`, `Input`, `Dir`, `Target`, `Preflight`, `Hysteresis`, `Level`, `Lock`, `Alarm` |
| `QAF` | 4 | `QAF1..4` — on/off, day, month, year |
| `LIC` | 2 | `LICn` — value, active |
| `PST` | 1 | `PSTn` — header line, padded with spaces |

`BDR` = `baud, parity, databits, stopbits, bus_termination`
(e.g. `6,0,8,1,0` → 9600, none, 8, 1, termination off).

`BITS` string format: `n81-2-` = parity(n/o/e), data bits(8/7), stop bits(1/2),
RS-485 termination (`t`/`-`), 2 = RS-232 / 4 = RS-485, `d`/`-` = DTR handshake.

---

## 5. Trade counter

All trade-relevant settings are guarded by the trade counter, readable with
`TDD?`. It increments on every write of `IAD`, `CWT`, `LIC`, `ZST`, `WMD`, `ENU`,
`LDW`, `LWT`, `MDD` — whether the value actually changed or not.

At `60000` the indicator is blocked and must be returned to the factory.

`TDD` can also save or restore the whole unit setup (see the command summary),
but that path is not used by this application because it is not reversible from
the documented command set alone.

---

## 6. Pitfalls found while building this

| Symptom | Cause |
|---|---|
| No data at all on COM1 | the serial output setting had never been saved; leave SETUP until `SAVING` appears |
| Commands never answered | `SER 1` was in `AUTO.LO` — it transmits but ignores commands |
| `0E#` parsed as a command reply | a weight frame split across two reads leaked into the protocol buffer; fixed by requiring CRLF termination |
| Segfault when opening the port | the delimiter sniff and the reader thread both read the same serial handle; fixed by sniffing before the thread starts |
| Printer header lost its padding | `PST` strings are positional; trimming spaces breaks the layout |
| `LBT1` + `1` → `LBT11` | indexed setters need a comma: `LBT1,1` |
| `CLK` rejected | the unit wants six numbers `hh,mm,ss,dd,mm,yy`, not a dotted string |


---

## 7. Built-in software simulator

The application exposes `VIRTUAL:WE2110` as a synthetic serial port. The
endpoint implements the pyserial byte-stream surface and is consumed by the
same `Device` reader thread and `Demux` used for a physical port.

- Select-unit command `Sxx` is required before requests are accepted.
- The default simulated address is 1; BusScan should find only that address.
- Query/set commands use CRLF-terminated replies. Successful writes return
  `0`, unsupported requests return `?`; the simulator returns synthetic
  non-zero code `3` when a trade-guarded write is attempted at/after TDD 60000.
- Indexed parameters reproduce the observed reply differences: IAD/LIV echo
  the index, while LIC/PST/LBT/RBT/MDD do not.
- `MSV?` returns a smoothly varying numeric weight; the application reads it
  through its normal NET-mode poller.
- `PORd,d,d,d` controls the four digital outputs using the comma-separated
  values sent by the I/O test page (the compact `PORdddd` form is also accepted
  by the simulator); `POR?` reflects those four output states followed by the
  four simulated remote-input states.
- Trade-guarded writes increment the simulated TDD counter and stop being
  accepted at 60000. This lock response is a simulator convention, not a claim
  that the physical firmware uses the same numeric error code.
- The simulator has no connection to a real indicator and cannot increment a
  real device's counter.
- `RES` silently resets the selected communication session and requires a
  new `Sxx`; persistent parameters and the monotonic trade counter are kept.
  This avoids treating a unit reset as a factory-default restore.
- Its byte reader follows pyserial's FIFO and partial-read semantics. Partial
  chunks are retained in a private buffer so a later reply can never overtake
  the remainder of an earlier reply.

This is a protocol-level test double, not a complete firmware emulator.
Electrical signalling, physical serial timing, noise, disconnections caused by
hardware, and undocumented firmware behaviour remain outside its scope.


### Device-side persistence and access control

WE2110 P54 settings that specify TDD1 must be committed to non-volatile
memory with the dedicated Save TDD1 action after parameter writes. TDD1 saves
current settings; TDD2 reloads the previously saved settings; TDD0 loads
factory defaults and is intentionally blocked. Full interface access can be
password-protected with DPF; use the masked Full password field to unlock.
The password is not stored by the application.


## TDD persistence and DPF access

- TDD1: commit current settings to non-volatile memory.
- TDD2: reload the last saved settings; unsaved RAM changes are discarded.
- TDD0: restore factory defaults and affect the trade counter. The application
  blocks all direct TDD setter commands; only the explicit TDD1 save button is
  exposed.
- DPF?: query Full-interface lock state. When locked, send DPF followed by
  the six-digit Full password to unlock. The application uses a masked field
  and does not store or log the password.
- DPS is the separate Safe-setup password and is not used as the Full
  interface password.


### Trade-counter classification (P54)

- Trade-counter protected: ENU, IAD, ICR, LDW, LIC, LWT, MDD, MTD and WMD.
- ZST: field 1 is not trade-counted; fields 2–4 are.
- CWT: requires persistent saving where specified, but does not increment the
  trade counter.
- TDD0 is destructive factory-default restore and is blocked by the app.


For inductive external loads (for example relay coils), provide suppression
appropriate to the load and wiring design; do not assume the indicator output
has external-load protection beyond the rating stated in the HBM manual.


### BDR reference note

The P54 command reference's BDR summary says “4 parameters”, but its parameter
table and worked command example contain five values: baud code, parity, data
bits, stop bits and RS-485 termination. The application follows the five-field
table/example and refuses to write the Serial page if the first four fields
do not match the open PC COM-port framing. The separate SERIAL/BITS selection
(RS-232 versus RS-485 and DTR) remains a device-side setting.
