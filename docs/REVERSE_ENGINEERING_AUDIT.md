# WE2110 Panel — Reverse-engineering and compatibility audit

Status: engineering review in progress. This document records evidence from the
original HBM software bundle and the current application. It is not a claim of
complete physical-device acceptance.

## HBM reference material examined

The repository's `HBM/` directory contains the original 2002 Windows panel
software and reference data:

- `HBM/WE2110/WE2110.exe` — original executable (P54-era application).
- `HBM/WE2110/BaWeIntro.txt` and `BaWe0.txt` … `BaWe9.txt` — original
  English help covering connection, measurement, parameters, serial setup,
  adjustment, I/O, linearisation, display, command console and I/O tests.
- `HBM/WE2110/WE2110.par` — original-format sample parameter file.
- `HBM/WE2110/we2110p.ini` — original serial setup defaults.
- `HBM/Screenshots/1.png` … `13.png` — original application screenshots.
- `HBM/commands.txt` — command summary.

The source bundle is used as a compatibility reference; the original binary is
not executed by the test pipeline.

## Page-to-feature correspondence

| Original HBM page | Current application area | Audit focus |
|---|---|---|
| Select WE2110 | Connection / address selection | COM, baud, parity, data bits, stop bits, address, Sxx |
| Measurement | Measurement | MSV parsing, Gross/Net, ZERO, TARE, MIN/MAX, ASF |
| Parameters | Parameters | General settings, LBT, CLK, QAF, persistent storage |
| Serial setup | Serial setup | BDR, COF, PRS, PST, AFT, PFT |
| Adjustment | Calibration | WMD, IAD, ICR, CWT, LDW, LWT, TDD |
| I/O control | I/O Control | LIV1..4 and RBT1..4 |
| Linearisation | Linearisation | LIC1..5 |
| Display | Viewer / file | Text and help display |
| Commander | Commands | Manual command validation, query/write separation |
| I/O Tests | Commands / I/O test | POR? polling and guarded physical outputs |
| Print menu | Print all / Setup Printer | Printer selection and page setup |

## Original INI settings

The reference `we2110p.ini` stores COM1, 9600 baud, address 31, parity code 0
and 8 data bits. The current application's clean-install address defaults to
1 to match the physical reference unit used for protocol verification; existing
`settings.json` values always take precedence. Address 31 remains selectable
and is used by the original sample profile. This is a documented default
difference, not an automatic device-address rewrite.

## Confirmed compatibility details

1. The original help specifies a maximum of 50 characters for AFT and 250
   characters for PFT. The current form limit has been corrected accordingly.
2. The sample PAR file contains the real-world legacy keys for IDN, ADR, BDR,
   COF, ASF, TAS, ENU, TAV, MTD, LBT, ZST, PRS, WMD, IAD, CWT, ICR, LIC, LIV,
   LDW, LWT, MDD, PFT, AFT, RBT, QAF and DPF. GUI smoke tests now parse the
   repository's actual sample file and assert representative indexed values.
3. The original help identifies the first command after connection as Sxx.
   The application keeps this requirement in the device connection path.
4. The original help states that the command interface requires SER 1 = NET;
   AUTO.LO/AUTO.HI continuously transmit weight and ignore commands.
5. The original help warns that the legacy HBM panel is not applicable to
   equipment certified for legal-for-trade use. The English About/help content
   carries the same limitation.
6. The existing serial transport used Latin-1 with replacement, which could silently turn Persian or other unsupported text into question marks. The transport is now strict: non-Latin-1 command text is rejected before bytes are written, and backup restore reports such values as blocked. Extended-character support must be verified on a real indicator before any broader encoding is enabled.
7. Legacy PAR import now detects UTF-8 (including BOM) and otherwise falls back to byte-preserving Latin-1. PAR export is strict Latin-1; it no longer silently replaces unencodable characters. The sample HBM PAR fixture remains a regression test.
8. The original HBM executable exposes PRS3 as “Auto Transmit Format” with choices 1–4 (formats A–D) and 5 (Customer Format). The current form now provides that editable combo. The P54 `PRS?` example returns five fields for PRS1, PRS2, PRS4, PRS5 and PRS6; the form inserts an empty PRS3 position for that reply, while six-field PAR backups can restore PRS3 explicitly. PAR export maps five-field replies to 1,2,4,5,6 and does not invent PRS3. The setter uses the documented `PRS,` syntax. PRS4 is 0–20 columns and PRS5 is 0–10 rows.
9. The original adjustment help exposes four IAD settings (nominal load, decimal point, resolution and x10). The PAR mapping can contain a fifth “extra” value, so the current form preserves that field read-only rather than treating it as a user-editable fifth setting. Both `IAD?i` and `LIV?i` replies include the range/channel index as the first CSV field; that field is now removed before filling the setting editors, preventing every value from shifting one position.
10. The original Print menu contains both Print All Parameters and Setup Printer.
11. The original linearisation help says an active LIC point disables both its editor and Write button. The current application now applies that state and re-enables both controls only after a successful deletion.
12. The P54 command reference defines COF0/2/4/6/8 as binary and COF1/3/5/7/9/10/11 as ASCII; COF9 is not recommended for bus mode. The COF field is now a 0–11 selector. Connection setup reads COF? and starts live-weight polling only for verified ASCII formats; binary or unknown formats stop polling rather than displaying corrupt weight. Full binary weight decoding remains an explicit open item pending confirmation of scaling and signedness.
   Setup Printer has been restored using a persistent in-session QPrinter and
   QPageSetupDialog; the selected printer/page setup is reused by subsequent prints.

## Safety corrections and controls

- TDD0 is not exposed by the general command console and is never issued by the
  dedicated save workflow.
- TDD1 is treated as a separate persistent-save action, not as an ordinary
  parameter write.
- Before TDD1, POR? must return exactly four valid output bits and four valid
  input bits, and all four outputs must be OFF. Missing, malformed or timed-out
  POR? now blocks TDD1 (fail-closed).
- Physical output testing remains gated by a valid POR? response and explicit
  user acknowledgement. Disconnect attempts to turn test outputs OFF and
  refuses to disconnect while the link is still open if safe-off is unconfirmed.
- Trade-relevant writes are preflighted against DPF? and TDD? to avoid reaching
  the 60000 lock threshold.

## Deliberate differences requiring review

1. **BusScan scope:** the current BusScan searches addresses 0..31 using the
   currently selected serial settings. The original HBM help describes trying
   multiple baud/parity/data-bit combinations and changing responding devices
   to a nominal baud rate. The current implementation does not silently rewrite
   BDR on every discovered unit. This is an intentional safety difference;
   any expanded serial-configuration scan must be an explicit, separately
   confirmed workflow and tested on a controlled bus.
2. **COF handling:** the original program temporarily selected COF8 for its
   measurement display and restored the prior format on normal exit. The
   current application parses the active MSV? format and avoids silently
   changing COF. This avoids an implicit device configuration write, but
   requires physical testing across all supported COF formats.
3. **Power-loss persistence:** TDD1 acceptance in the simulator does not prove
   EEPROM persistence on a real indicator. A controlled real-device power-cycle
   test is still required.
4. **I/O safety:** simulator tests cannot establish that a physical relay,
   actuator, external supply or field wiring is safe. Commissioning must verify
   the option card, DB15 pinout, external load isolation and actual output state.

## English localization

The application now has a persistent Persian / English selector. The UI
translation layer covers navigation, controls, tooltips, status messages,
standard dialogs, the About dialog and a separate English command reference.
Protocol commands, parameter keys, numeric values and raw device replies are
not translated. English GUI smoke tests verify switching to LTR and restoring
Persian RTL without changing protocol values.

Localization remains under test; every page and every dynamic state must be
visually reviewed before describing the translation as complete.
