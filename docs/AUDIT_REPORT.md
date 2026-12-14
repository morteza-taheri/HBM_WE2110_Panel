# WE2110 Panel — Technical Audit Report

> **Note (2026-12-14):** this report documents the 3.1.0 audit baseline and is
> kept as a historical record. The current release is 3.2.0.

**Audit branch:** \`feature/we2110-virtual-device-audit\`  
**Target baseline:** \`main\`  
**Application version on this branch:** 3.1.0  
**Status:** Repository-level audit and implementation are in progress. Historical simulator, GUI and Windows-build runs are recorded below; the current localization, original-PAR regression and fail-closed TDD1 changes require the latest queued CI run. Physical-indicator validation remains pending.

## Scope reviewed

- Serial transport, reader thread, command queue, demultiplexer, weight poller, and parameter helpers in \`we2110_core.py\`.
- Main window, serial selection, parameter pages, calibration, I/O, linearisation, diagnostics, and backup/restore paths in \`we2110_panel_qt.py\`.
- Form parsing and field construction in \`we2110_forms.py\`.
- Theme handling, application packaging, requirements, build script, PyInstaller spec, README, protocol notes, and the original HBM \`.par\` reference file.
- New simulator implementation, unit tests, GUI smoke test, and GitHub Actions workflow.

## Findings and changes

### 1. Virtual WE2110 endpoint

Added \`VIRTUAL:WE2110\` to the serial-port enumeration. Selecting it creates an in-process serial-compatible endpoint; it does not open or require a physical COM port.

The simulator uses the same \`Device\`, reader thread, command queue, and weight poller as a physical serial connection. It implements:

- Unit selection (\`Sxx\`) and address discovery; default address is 1.
- Identity, address, status, value, parameter and indexed-parameter queries.
- Indexed setters and the observed reply differences between IAD/LIV and payload-only parameter families.
- NET-mode \`MSV?\` polling with a smoothly varying weight around 48.7 kg.
- Tare, zero, and LDW zero-calibration behaviour; clock, serial configuration, printer strings, I/O flags, and backup/restore parameter paths. LWT is acknowledged and increments TDD, but does not attempt to model span-factor physics.
- Trade-counter increments and the lock threshold at 60000. The simulator uses synthetic rejection code \`3\`; this numeric code is not asserted to be identical to every physical firmware revision.

### 2. Serial configuration

The UI exposes parity, data-bit and stop-bit selectors, and the selected values are passed through to pyserial. Supported parity values are none/even/odd, data bits are 7/8, and stop bits are 1/2. All selected values are persisted. The virtual endpoint intentionally ignores physical UART framing settings.

The selected serial settings are persisted and restored. The virtual endpoint intentionally ignores physical UART framing settings.

### 3. Threading and input robustness

- Renamed the Poller stop event to avoid shadowing \`threading.Thread._stop\`.
- Reader failures now stop the reader state and are surfaced by the GUI timer.
- Response-line access is synchronized so the reader cannot overwrite a pending reply while the command thread consumes it.
- Frame callbacks are isolated so a UI callback exception does not kill the serial reader.
- Added upper bounds for incomplete frame and protocol buffers to prevent unbounded growth from malformed input.
- The virtual serial endpoint implements the byte-stream methods used by the real transport.

### 4. Backup and calibration paths

- Backup restore commands are now checked against the known parameter map. The setter is derived from the supported parameter definition rather than trusted from JSON/TXT input.
- Invalid indices, unknown/read-only parameters, command separators, control characters, and oversized values are rejected before restore.
- Original \`.par\` import validates command text before sending it.
- MDD calibration data is now included in original \`.par\` export/import.
- PST printer headers preserve positional leading/trailing spaces.
- LIC parsing no longer mistakes a payload value equal to the index for an echoed index. Only IAD/LIV use the index-echo reconstruction rule.
- LIC activation/deletion now asks for confirmation because it increments TDD.
- The calibration Write Settings action now includes CWT; the general-parameter read action includes QAF.
- Restore confirmation reports trade-guarded writes from the actual generated command, including field-sensitive ZST handling.

### 5. Third-party reference materials

Added \`THIRD_PARTY_NOTICES.md\` to clarify that the root MIT license covers project-authored source and documentation, not the original HBM reference software, documentation, or screenshots.

## Automated validation

The branch includes:

- Python syntax compilation for the application modules.
- Unit tests for simulator address selection, identity, weight polling, indexed reply rules, setters, trade counter, lock threshold, clock, backup/restore, serial framing configuration, and virtual-port discovery.
- Offscreen Qt smoke test that creates the main window, verifies the virtual port is present, connects to the simulator, reads LIC data, and exercises LIC activation/readback.
- GitHub Actions workflow with separate protocol/unit-test and Qt GUI smoke-test jobs.

**Latest verified run:** [GitHub Actions run #52](https://github.com/morteza-taheri/HBM_WE2110_Panel/actions/runs/49111562816) completed successfully:
- 16 protocol/serial unit tests passed.
- Offscreen Qt smoke test passed, including virtual-port connection and LIC activation/readback.
- Standalone Windows executable build passed.
- Artifact `WE2110-Panel-3.1.0-Windows-x64` was uploaded (about 49.5 MB compressed; retained for 14 days from 2026-12-13).

Earlier runs exposed a missing Linux Qt system library and an indexed LIC reconstruction edge case; the workflow and implementation were updated in response.

## Known limitations / pending physical tests

The simulator is a protocol-level test double, not a full firmware or electrical emulator. It does not reproduce:

- RS-232/RS-485 electrical levels, wiring, termination physics, baud/parity errors, noise, cable faults, or hardware timing.
- Every undocumented HBM firmware response or device-specific option.
- Real calibration accuracy, load-cell behaviour, printer hardware, or actual relay/input states.

Before merging or distributing a release, test against a physical WE2110:

1. Connect with the actual COM adapter and verify baud/parity/data-bit settings.
2. Confirm address scan and identity at the configured address.
3. Read all parameters and save JSON, TXT, and \`.par\` backups.
4. Restore a test configuration to a non-production indicator and compare readback.
5. Test I/O and printer strings with safe, disconnected loads.
6. Verify LIC, IAD, CWT, MDD, LDW and LWT only after reviewing the TDD counter and with the appropriate calibration procedure.
7. Confirm behaviour at the actual firmware's TDD limit.

No physical hardware test was possible during this repository-only audit. No changes were made to \`main\`, and no merge was performed.


## Follow-up audit — simulator transport fidelity

A second pass identified two gaps in the initial simulator implementation:

1. **Partial-read FIFO ordering:** the original `read(size)` re-enqueued an
   unread response suffix at the back of the response queue. If another reply
   arrived between the dequeue and re-enqueue operations, bytes from the later
   reply could overtake the earlier reply's suffix. The reader now retains
   partial data in a private, locked buffer and follows pyserial-style
   read-up-to-size/timeout behaviour.
2. **No-reply command fidelity:** the protocol reference says both `Sxx` and
   `RES` do not answer. The simulator previously acknowledged `RES` with
   `0`; it now resets its parameter/calibration state silently. Unknown
   ordinary setters are also rejected rather than being stored as arbitrary
   parameters.

Regression coverage was added for multi-reply reads, byte-at-a-time partial
reads, silent `RES` reset behaviour, and unknown setters. These changes are
isolated to the simulator/test/documentation layer; the physical serial path
and `main` branch are unchanged. The follow-up CI run is required before
marking these changes validated.

3. **I/O test coverage:** the UI sends the four-output `PORd,d,d,d` values.
   The simulator now accepts that command (and the compact `PORdddd` form) and reflects the four output bits in
   `POR?`, while keeping the four simulated remote inputs low by default.
   This makes the software I/O test page useful without claiming to emulate
   physical relay or input circuitry.


## Follow-up — physical weight display robustness (2026-12-13)

A physical-device test confirmed that the serial connection can open and the
indicator can answer, but the live green weight display did not refresh.
Reviewing the stream/poller selection logic found that the application treated
any completed serial frame as proof that valid continuous weight data was
arriving. This could suppress the NET-mode `MSV?` poller even when a frame
contained no parseable weight.

The UI now increments its valid-stream counter only when `parse_frame()`
extracts a numeric weight. Non-weight or unrecognized frames no longer prevent
the `MSV?` poller from starting. The formatted `MSV?` parser also accepts
numeric values accompanied by common unit/status suffixes and reports
unparseable replies in the diagnostic log.

The About dialog now documents the application purpose, capabilities,
technology stack, protocol mode caveat, trade-counter/calibration warning,
source repository, and audit report. The repository URL is also recorded in
the README.

Validation after these changes: protocol/simulator tests, offscreen GUI smoke
test, and standalone Windows build all passed in GitHub Actions run
[49124212382](https://github.com/morteza-taheri/HBM_WE2110_Panel/actions/runs/49124212382).
The new executable artifact was downloaded and its ZIP SHA-256 verified.
A further physical-device test is still required to confirm live weight
refresh on the user's particular WE2110 firmware and COF configuration.


## Follow-up — backup/restore compatibility and diagnostics (2026-12-13)

A restore-path review found that the UI trusted the serialized `writable`
metadata and the backup's `setter` field before consulting the protocol
parameter map. That made older or externally produced backup records
unnecessarily fragile. Restore eligibility is now derived from the trusted
`PARAMS` / `READ_ONLY` definitions; a missing setter field is accepted, but
a conflicting supplied setter is still rejected. The command itself is always
constructed from the trusted map, never from backup-provided command text.

The restore UI now reports how many records have values and how many can
actually be restored. If no valid writable values exist, it distinguishes
empty records from read-only/unknown/incompatible records and advises the
operator to check the live read response before saving a backup.

The physical WE2110 trade counter remains a critical constraint. P54 trade-counter writes include IAD, ICR, LIC, MDD, MTD, WMD and ENU, plus LDW/LWT calibration actions; ZST fields 2–4 are trade-counted while field 1 is not. CWT does not increment TDD, although it remains a calibration parameter and may require TDD1 persistence. Backup reading/saving is read-only; restore is not. The application does not reset or roll back TDD.

Validation for the compatibility change: simulator/unit tests and GUI smoke
test passed in GitHub Actions run
[49125848368](https://github.com/morteza-taheri/HBM_WE2110_Panel/actions/runs/49125848368).
A subsequent run for the improved no-restorable-values diagnostic is pending.
Physical backup/restore validation is still required.


## Follow-up — guarded differential restore (2026-12-13)

The generic JSON restore path now performs a read-only planning pass before
showing the final write confirmation:

- Each candidate parameter is queried from the connected indicator. Values
  that already match the backup are omitted from the write list.
- If a current value cannot be read, that item is blocked rather than blindly
  overwritten.
- Changed ADR and BDR values are deferred. They require a dedicated
  communication-reconfiguration/reconnect workflow and are not sent as part
  of a generic restore.
- Changed MDD calibration payloads are blocked from generic restore. They need
  a separately designed and explicitly authorized calibration-transfer flow.
- When changed trade-guarded settings remain, the live TDD value is queried
  before any write. If TDD cannot be read, or the planned count would exceed
  60000, the entire write phase is cancelled.
- The confirmation dialog reports changed writes, unchanged values, blocked
  items, trade-guarded write count, and the estimated TDD transition. After
  execution, the app reads TDD again and reports the observed value.

Simulator regression tests cover unchanged-value skipping, the ADR/BDR/MDD
safeguards, the projected TDD count, and refusal at the TDD limit.

Important limitations: the TDD projection assumes one increment per accepted
trade-guarded setter, as implemented by the simulator and described by the
current protocol notes. It is not a substitute for confirming the exact
counter semantics on the user's physical firmware. A communication failure
during the write phase can still leave a partially restored configuration;
the application reports individual outcomes but cannot provide transactional
rollback. Physical-device validation remains mandatory before production use.


The planning pass also verifies the backup's IDN against the live device IDN.
A mismatch or unreadable destination identity cancels the entire restore before
any setter is sent. Duplicate parameter keys are rejected from the plan to
prevent accidental repeated writes and inflated TDD projections.


Restore identity is now mandatory: a backup without an IDN record is refused.
For JSON backups, the loader can recover the identity from the top-level `idn`
metadata when the parameter array omits it; if the top-level and parameter
identities conflict, the file is rejected. Legacy TXT/PAR backups without an
identity cannot use generic restore until they are supplemented with a verified
device identity.


## Final safety-path audit corrections (2026-12-13)

The final pass found that the legacy File > Write PAR command path executed
commands directly and therefore bypassed the newer guarded JSON/TXT restore
planner. It also showed only the first 14 commands in its confirmation prompt
and could send changed ADR/BDR and MDD values through the generic restore path.
The PAR menu now converts the file to backup records and invokes the same
read-before-write planner as JSON/TXT. Thus all generic restore formats share
identity compatibility checks, duplicate rejection, unchanged-value skipping,
ADR/BDR and MDD exclusions, TDD preflight, and a complete write-list preview.
PAR files without an IDN are rejected by the shared planner rather than being
written without device compatibility checks.

IDN contains a serial number, so exact-string matching made the intended
cross-indicator configuration transfer impossible. Compatibility now requires
matching model and firmware/software status while allowing the serial number to
differ. Unknown IDN formats remain strict and require an exact match. IAD/LIV
readback comparison also normalizes the protocol's echoed index so PAR values
without the echoed index are correctly recognized as unchanged.

The new checks are covered by simulator regression tests. This does not
validate calibration transfer or physical WE2110 firmware behaviour; MDD
remains excluded from generic restore and requires a dedicated procedure.


## Trade-counter preflight for direct UI writes

The audit found that the generic restore planner checked TDD, but direct
parameter-page writes and individual LIC/LDW/LWT actions only displayed a
confirmation. They could consume the final available trade count and bring
the indicator to its lock threshold. A shared TDD preflight now reads the live
counter and refuses any planned operation whose projected counter would reach
60000. Multi-parameter writes are checked as a batch and rechecked immediately
before sending. LIC activation/deletion and LDW/LWT calibration are also
preflighted. Exact physical firmware threshold semantics still require
confirmation on a test indicator.


## Manual command console and loopback safety

The raw command console was another path around the parameter-page safeguards.
It now accepts exactly one command per submission, rejects embedded command
separators/control characters, blocks generic writes to ADR/BDR/TDD/MDD/LDW/LWT
and IDN, and requires TDD preflight plus explicit confirmation for other
trade-guarded setters. The command is passed without a pre-added terminator so
the serial layer emits exactly one protocol terminator.

The former Loopback action only displayed a hint; it did not perform an
automated electrical test. Its wording now makes that limitation explicit and
warns that the WE2110 must be disconnected before shorting TXD/RXD on the
adapter side. Do not short the WE2110 connector pins while the device is
connected. Use an external serial terminal for an actual adapter loopback test.

The address-change action now reselects the device at its new address and
checks ADR? before reporting the operation as verified.


## Physical connector and option-card wiring cross-check

The serial wiring section was cross-checked against HBM operating manual
A2181-1.0, page 11. It now explicitly documents the RS-232 TX/RX crossover
(PC DB9 pin 3 to WE2110 pin 2, PC pin 2 to WE2110 pin 3, ground pin 5 to pin 5),
the RS-422/485 full-duplex four-wire pairs on pins 6–9, the solder-side pin-view
warning, and the fact that Serial 2 is disabled in RS-422/485 mode. The raw
command console and loopback guidance were adjusted to avoid accidental
shorting while connected to the indicator.

The optional ZS digital I/O card pinout was also checked against HBM manual
A2181-1.0, page 13. The documentation records the DB15 signal pins, external
12–28 V DC input/output circuits, and 0.3 A output limit. The GUI now states
that the digital I/O test requires the ZS option card and warns about its
external supply/current limits. The application does not support the different
ZCC DB15 pinout as a substitute for ZS.

These are document-level checks against the manufacturer diagrams. Physical
cable continuity, connector orientation on the actual unit, option-card
presence, load wiring, and real I/O behaviour still require on-site inspection
and measurement.


## TXT multiline preservation and restore diagnostics

TXT backup import now accumulates all lines belonging to a parameter until the
next parameter header, preserving multiline PFT/AFT/PST/MDD values instead of
silently truncating them to the first line. Duplicate parameter headers are
rejected. The restore planner now reports read-only, unknown, out-of-range,
and unsafe-value records in its blocked list instead of silently dropping
them. This is especially important for legacy TXT/PAR files and values that
cannot safely be sent as a single serial command.


## Legacy PAR round-trip field preservation

The audit initially interpreted the leading IAD range index as a fifth
setting. The HBM command reference and original executable confirm that each
IAD range has four settings after the echoed index: nominal load, decimal point,
resolution and x10. The GUI and PAR exporter now strip the index and retain
exactly those four values. LIC active flags remain preserved through the
`LICn_Active` extension key. Calibration MDD remains excluded from generic
restore.


## Additional restore exclusions for credentials and live state

Generic restore now excludes DPF/DPS password fields, CLK device time, and TAV
current tare value. Password changes require a dedicated explicit workflow to
avoid locking operators out; device clock and active tare are live state and
should not be rolled back from an old backup. The legacy PAR exporter now also
queries DPS, which was previously omitted even though PAR import supported it.


## Safe shutdown of physical I/O test outputs

The ZS output test page can energize real relays or actuators. Enabling a test
channel now requires explicit confirmation, and the page warns that the
outputs are physical. When disconnecting or closing the application while
output-test mode is enabled, the application attempts to send POR 0000 and
verifies the command response before closing. If that cannot be confirmed,
disconnect is held while the link is still open; application exit asks for
explicit acknowledgement and warns that external loads must be checked. The
simulator GUI smoke test verifies the safe-off command is issued on disconnect.
This is a software safeguard, not a substitute for external interlocks or
physical verification after a communication failure.


## TDD recheck at the actual write boundary

The restore planner's preflight happens before the user reviews the complete
write list. The audit added a second safeguard in the low-level write helper:
it recalculates the complete trade-write budget immediately before any batch
write and rechecks the remaining budget before each individual trade setter.
This prevents a stale confirmation plan or an unexpected TDD change during
the confirmation pause from bypassing the 60000 lock threshold.


## Low-level writer cannot bypass restore exclusions

The low-level write helper now enforces the same generic-restore exclusion list
as the GUI planner (ADR, BDR, DPF, DPS, CLK, TAV and MDD). This prevents an
alternate caller from bypassing the planner and sending credentials,
communication settings, dynamic clock/tare state, or calibration blobs. The
round-trip test now writes only the planner-approved changes.


## Backup creation and malformed JSON validation

JSON/TXT backup creation now requires a real IDN and at least one trusted
writable parameter, matching the warnings shown after a failed full read.
PAR export similarly refuses to create a file without IDN or any actual
parameter data. File-system write errors are reported to the operator.
JSON import rejects malformed parameter records before populating the table,
rather than allowing a malformed record to crash the GUI or reach the planner.


## Protocol-level unsupported reply normalization

Programmatic reads now normalize the WE2110 not-understood reply (?) to
None, so it cannot be mistaken for a real parameter value and saved as a
writable setting. The raw command console still displays the literal ? response
for diagnostics. This normalization also improves full-read, PAR-export, and
read-before-write behaviour for optional/unsupported queries.


## BusScan selection-state correction

BusScan probes all 32 addresses and therefore leaves the serial selection on
the final probed address. The GUI previously displayed the first found address
without reselecting it, so the next parameter query could target the wrong
indicator on a multidrop bus. BusScan now explicitly reselects the chosen
lowest address in its worker before updating the active-device UI, and warns
if that reselection fails. A GUI smoke test verifies the selected address and
subsequent ADR? query.


BusScan also stops the previous NET polling thread before probing and starts
a new poller for the selected address afterward. This avoids the old poller
continuing to query a stale address on a multidrop connection.


## Address selection and poller synchronization

Selecting a different address from the scan buttons, pressing Init COM, or
changing the device address now stops the previous weight poller and starts
a new one only after the selected address has been confirmed. This keeps the
poller, active-address display, and serial selection synchronized when more
than one WE2110 is present on a multidrop bus.


## PFT editor follows the manufacturer format limit

The original HBM help defines AFT as a single-line format string with a maximum of 50 characters and PFT as a single-line custom print format with a maximum of 250 characters. The GUI now enforces those separate limits and rejects embedded line breaks before sending serial commands. The TXT parser still preserves multiline values in unknown/future fields.


The direct TAV editor remains available for deliberate operator action, but
writes now require a separate confirmation because TAV changes the active tare
and therefore changes the displayed net weight. Generic backup restore still
excludes stale TAV values.


## Serial stop-bit support

The audit found that the serial layer always opened the PC COM port with one
stop bit, while WE2110 BDR supports both one and two stop bits. The connection
settings now expose 1/2 stop bits, persist the choice, pass it to pyserial,
and warn when the device's BDR readback disagrees with the PC setting. The
default remains one stop bit. Unit and GUI smoke tests cover the selection and
pyserial mapping.


## Non-volatile save and Full-access authentication

The WE2110 P54 command reference specifies TDD1 to save current parameters
to non-volatile memory, TDD2 to reload the previous saved parameters, and
TDD0 to load factory defaults (and increment the trade counter). The GUI
previously wrote parameters but did not expose the required TDD1 save step.
A dedicated confirmation-protected TDD1 button is now available while
connected; TDD0 remains blocked from the raw console and is never issued by
the application. Successful parameter writes explicitly tell the operator
that values are in RAM until TDD1 is run.

The P54 reference also documents DPF as the Full-setup/interface password:
DPF? reports whether the device is locked, and DPF plus the six-digit password
opens access. The connection page now has a masked six-digit password field
and a dedicated unlock action. The password is sent only to the device and is
not persisted or written to application logs. The simulator models the lock,
unlock, TDD1 save and TDD2 reload lifecycle.


The TDD1 save action refuses to run while output-test mode is enabled. It now requires a valid POR? response with exactly eight binary flags (four outputs followed by four inputs) and refuses to save unless all four physical outputs are OFF. A missing, malformed or timed-out POR? response blocks TDD1; an unknown output state is never treated as OFF. The confirmation also warns that the current tare value may be stored.


## BDR-to-PC serial framing verification

The P54 command reference defines BDR as five fields: baud-rate code, parity,
data bits, stop bits and termination. The application now decodes all five,
compares the first four with the actual open COM-port settings, warns on any
mismatch, and refuses to write Serial-page settings when framing does not
match. Bus termination remains the only BDR field changed by this GUI.


## P54 trade-counter table correction

Cross-checking the P54 command reference found that the previous trade guard
was wrong in three places: CWT does not increment the trade counter; ICR and
MTD do. ZST is conditional: parameter 1 does not increment it, while
parameters 2–4 do. The core planner, live write guard, GUI metadata and
simulator now reflect these rules. CWT remains eligible for TDD1 persistence
even though it is not trade-counter guarded.


## Raw console allowlist

The raw console previously accepted arbitrary three-letter setter commands that
were not implemented or classified by the application (for example, ACL).
This could bypass the trade-counter and DPF safeguards. Non-query commands are
now limited to known, writable parameter definitions after the dedicated
high-risk commands are excluded. Unknown/unimplemented setters are refused;
queries remain available for diagnostics. The simulator also enforces DPF
locking for LDW/LWT calibration actions.


## POR I/O status polling

The I/O page stated that POR? status was refreshed every second, but the
read_por method was not connected to a timer. The application now performs
one-second POR? polling while connected, parses exactly eight status flags,
updates four output and four input indicators, and disables new output tests
when POR? is unavailable or malformed. A zero-output POR command remains
permitted as a safe-off action. Enabling an output test now also requires a
valid POR? response and explicit confirmation of the ZS card and wiring.


## Follow-up — original HBM reference and English localization

The original HBM bundle under `HBM/` was reviewed as a compatibility reference:
the 2002 executable, English help pages `BaWeIntro.txt` and `BaWe0.txt` …
`BaWe9.txt`, original `WE2110.par`, `we2110p.ini`, command summary and all
13 screenshots. The original sample PAR file is now exercised by the GUI smoke
test, including IDN, IAD, LIV, LIC, PST and MDD entries.

The HBM reference exposed a documentation mismatch in the PFT editor: PFT
supports 250 characters while AFT supports 50. The form limits and regression
test have been corrected. The original application's BusScan also tried
multiple serial framing combinations and changed responding devices to a
nominal baud rate; this application deliberately scans addresses at the
selected framing without silently rewriting BDR. The original application also
temporarily changed COF for its own display; the current application parses
the active format instead of silently changing the device configuration.

A persistent Persian / English language selector has been added. It translates
navigation, controls, tooltips, status messages, dialogs, file pickers, the
About dialog, parameter-table descriptions and the command reference. It
switches the main window between RTL and LTR. Protocol command tokens,
parameter keys, raw device replies and numeric values remain unchanged.
English localization tests cover the command help, compliance warning,
loopback guidance, backup/restore dialogs and parameter-table values.


## Follow-up — text encoding and PAR compatibility

The serial transport previously used Latin-1 with replacement, which could
silently turn Persian or other unsupported text into question marks. It now
uses strict Latin-1 encoding and refuses to write unrepresentable text.
Parameter writes, manual console commands, and backup restore planning all
reject such values before transmission. The UI error is localized in English.

Legacy PAR import detects UTF-8 (including BOM) and otherwise falls back to
byte-preserving Latin-1. PAR export uses strict Latin-1 rather than lossy
replacement. Regression tests cover the original HBM sample PAR, UTF-8 PAR
containing Persian text, and the no-write behavior for unsupported characters.
The indicator's actual extended-character code page is not documented in the
bundled HBM reference, so support beyond Latin-1 remains disabled until tested
on a real device.


## Follow-up — printer parameter indexing

The original HBM help names PRS1, PRS2, PRS4, PRS5 and PRS6 as the
user-configurable serial-2/printer parameters. PRS3 is present in the original
PAR backup but is not exposed for editing by the original UI. The current
application's PRS row previously treated PRS3 as the column offset and shifted
the remaining fields by one. This has been corrected: PRS3 is now retained in
a read-only field, PRS4 is offset columns, PRS5 is offset rows and PRS6 is print
source. The GUI regression test uses the actual original PAR sample to verify
all six positions and the generated PRS command.


The corrected PRS form also enforces the HBM help limits for the offset fields:
PRS4 (blank columns) is 0–20 and PRS5 (blank rows) is 0–10. Invalid values
cannot be sent from the form.


## Follow-up — linearisation active-point controls

The original HBM linearisation help specifies that an active LIC point disables
both its value editor and its Write button. The application now mirrors that
state after reading or activating a point and re-enables both controls only
after a successful point deletion. GUI smoke tests cover activation and deletion
against the simulator.


## Follow-up — indexed IAD/LIV query alignment

The HBM command reference shows that `IAD?i` and `LIV?i` replies begin with
the range/channel index, followed by the actual settings. The GUI previously
fed that index into the first editor, shifting every field. The read path now
strips the leading index only when it matches the requested index. The
simulator-backed GUI regression test verifies all four IAD editors and all nine
LIV editors against the actual reply shape.


## Follow-up — PRS query and setter wire format

The HBM P54 command reference's PRS example returns five values, corresponding
to the user-facing PRS1, PRS2, PRS4, PRS5 and PRS6 settings. PRS3 is omitted from
the query reply, although the legacy PAR file can contain it. The GUI maps five-value replies to PRS1, PRS2, PRS4, PRS5 and PRS6, inserting an
empty PRS3 position when it is omitted. The original executable identifies PRS3
as Auto Transmit Format with choices A–D and Customer Format; that field is now
editable. A six-field PAR restore can restore PRS3, while a five-field export
does not invent it. The setter uses the documented `PRS,` syntax. The simulator
mirrors the query omission and preserves PRS3 when its setter position is blank.


## Follow-up — COF format detection

The P54 command reference identifies COF0/2/4/6/8 as binary formats and
COF1/3/5/7/9/10/11 as ASCII formats. The serial settings page now provides a
translated selector for all documented modes. The application reads COF? on
connect and whenever COF is changed; it starts the MSV? weight poller only for
a recognized ASCII format. Binary or unknown modes stop polling and display a
clear warning. COF9 also produces a bus-mode caution. Binary weight decoding
is not claimed yet because the exact signedness/scaling needs confirmation.


The bundled HBM executable's string resources also confirmed the PRS3 label
and its five choices (Automatic Formats A–D and Customer Format). This corrected
the earlier read-only treatment: PRS3 is now editable when its value is known
or restored from a PAR file.
