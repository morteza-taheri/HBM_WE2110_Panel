# WE2110 wiring audit

## Scope and evidence

This document cross-checks the application's serial and optional digital-I/O
assumptions against the HBM WE2110 Operating Manual A2181-1.0, especially the
connection drawings on pages 11–13. It is a wiring reference, not a declaration
that a particular installation has been physically inspected. Confirm the
model label, installed option card, connector gender and pin numbering on the
actual unit before energizing any circuit.

Official HBM reference:
https://www.hbm.com/fileadmin/mediapool/hbmdoc/technical/a2181.pdf

## 1. Power input — identify the exact variant first

| Variant | HBM rating |
|---|---|
| AC version | 110–240 V AC, 48–60 Hz, 8 VA |
| DC version | 12–24 V DC nominal, 10 VA; HBM specifications list 10–30 V DC maximum |

**Critical:** the DC version must never be connected to 230 V AC. HBM explicitly
warns that this destroys the unit. Use the voltage printed on the individual
device label and have power wiring performed by qualified personnel. Provide
an accessible two-pole isolator where required. The DC supply must be safely
isolated from mains.

## 2. Serial 1 — bidirectional application connection

Serial 1 is the application's command/response interface. For RS-232, use a
real RS-232 adapter or isolated USB-RS232 converter; never connect 3.3 V or 5 V
TTL UART directly to the WE2110.

| PC/adapter DB9 | Signal | WE2110 Serial 1 DB9 | Signal |
|---:|---|---:|---|
| 3 | TxD | 2 | RxD |
| 2 | RxD | 3 | TxD |
| 5 | GND | 5 | GND |

This is a TX/RX crossover. Verify the adapter's pin numbering from its mating
side and the HBM connector drawing's solder-side view; do not mirror the
numbers.

For four-wire RS-422/485, HBM identifies WE2110 Serial 1 pins 6–9 as TB, TA,
RB, RA. Connect host TX+ / TX− to the WE2110 receive pair and host RX+ / RX−
to the WE2110 transmit pair. Vendor A/B naming is inconsistent, so verify
polarity against the converter's own documentation. Do not short the
transmit and receive pairs together to create a two-wire bus.

The WE2110 SERIAL/BITS setup selects RS-232 or RS-485. When RS-485 is selected,
Serial 2 is not active. The application does not switch this front-panel
interface mode; configure it on the indicator before connecting.

## 3. Serial 2 — output only

| WE2110 DB9 pin | Signal |
|---:|---|
| 3 | TxD |
| 4 | DTR |
| 5 | GND |

Serial 2 has no receive pin and is intended for a printer or remote display.
It is not a valid bidirectional connection for this application's command
protocol.

## 4. Load-cell DB9

The load-cell connector is separate from the serial connectors.

| DB9 pin | 6-wire load cell | 4-wire load cell |
|---:|---|---|
| 1 | Excitation + | Excitation + |
| 2 | Sense + | Not used |
| 9 | Signal + | Signal + |
| 4 | Sense − | Not used |
| 3 | Excitation − | Excitation − |
| 8 | Signal − | Signal − |
| Shell | Cable shield to connector backshell | Cable shield to connector backshell |

Do not connect a serial cable to the load-cell DB9 or apply external supply
voltage to its signal/sense pins. HBM specifies shielded cables and a broad,
low-impedance shield bond to connector housings for EMC protection.

## 5. Optional WE2110/ZS setpoint card — DB15

The application's four-output test and four-input status functions are
intended for the optional ZS card. HBM's drawing gives this pin map:

| DB15 pin | Signal |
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
| Shell | Cable shield |

**Outputs:** the ZS card uses transistor outputs. HBM shows an external
12–28 V DC supply and a maximum output current of 0.3 A. Follow the HBM
sinking-output diagram: OutCom is the common return and each Out pin switches
its external load. Do not drive a load above the published rating.

**Inputs:** use the external 12–28 V DC input circuit shown by HBM, with InCom
as the common return and the external switching/contact circuit feeding In1
through In4. Do not apply 24 V to any RS-232, RS-422/485 or load-cell pin.

For inductive external loads such as relay coils, provide suppression
appropriate to the load and wiring design; do not assume protection beyond
what HBM specifies.

The app now polls POR? once per second while connected. It expects exactly
eight binary flags: output 1–4 followed by input 1–4. New output tests are
disabled until a valid POR? response is received. The operator must still
confirm that a ZS card is installed and that the DB15 wiring is correct; a
serial response alone cannot prove the external wiring or load rating.

## 6. Optional WE2110/ZCC combination card

The ZCC card is not interchangeable with the ZS card. HBM documents analog
outputs (0–10 V or 4–20 mA, menu-selected), two digital outputs and one digital
input. The application's four-output/four-input ZS test page must not be used
as a complete ZCC wiring map. The ZCC DB15 pinout is different; use the HBM
page 13 drawing for the installed card.

## 7. Option-card installation

HBM explicitly requires the indicator to be switched off or disconnected
before fitting or removing ZS/ZCC option cards. Never hot-plug an option card;
the power-supply board can be damaged.

## 8. Application-side checks

- Serial framing is compared against the five-field BDR? response: baud code,
  parity, data bits, stop bits and termination. The P54 reference lists four
  parameters in its summary line but then documents five fields and a
  five-field example; the implementation follows the actual table/example.
- The PC serial framing must match the first four BDR fields. Termination is
  configured separately and only at the physical bus ends.
- SERIAL/BITS interface mode (RS-232 versus RS-485) is a device-side setup
  item and is not changed by the application.
- SER 1 must be set to NET for full command/response operation. AUTO.LO and
  AUTO.HI stream weight and ignore commands.
- POR? must return eight binary flags before the output-test controls are
  enabled. If the response is missing or malformed, new output activation is
  blocked; a command to turn all outputs off remains permitted.
- TDD1 saves current device settings and may also save the current tare
  value. Before using it, disable output-test mode. The application now
  requires a valid POR? response containing exactly four output and four input
  bits, and all four outputs must be OFF. A missing, malformed or timed-out
  POR? response blocks TDD1; an unknown state is never treated as OFF.

## 9. Physical commissioning checklist

1. Read the device label and confirm AC or DC supply variant before wiring.
2. Isolate power before opening the case or installing an option card.
3. Verify connector type and pin numbering from the solder-side drawing.
4. Verify RS-232 crossover or RS-422/485 four-wire polarity with power off.
5. Verify the load-cell wiring and shield termination independently.
6. Confirm the installed option card is ZS or ZCC before using DB15.
7. For ZS, verify external 12–28 V supply polarity, common return and load
   current; keep loads disconnected during the first POR output test.
8. Confirm POR? status changes correctly for each input/output channel.
9. Confirm SER 1 is NET and BDR framing matches the PC adapter.
10. Only then test read/write operations. Keep TDD0 blocked; use TDD1 only
    after reviewing tare and output states.

**Verification status:** the pin maps and electrical ratings above are
documented from HBM's operating manual. The application changes are covered
by simulator/CI tests. Physical continuity, polarity, option-card identity,
external supply and load operation still require on-site verification.
