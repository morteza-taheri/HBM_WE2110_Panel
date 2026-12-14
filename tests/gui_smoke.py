import os
import re
import sys
import time
from unittest.mock import patch
from PySide6.QtWidgets import (
    QAbstractButton, QApplication, QComboBox, QGroupBox, QLabel, QLineEdit,
    QMessageBox, QTableWidget, QTabWidget, QWidget,
)
import we2110_core as core
from we2110_panel_qt import Main, APP_VER

app = QApplication(sys.argv)


def wait_until(predicate, timeout=12.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.processEvents()
        if predicate():
            return
        time.sleep(0.01)
    app.processEvents()
    raise AssertionError("GUI operation did not finish before timeout")


window = Main()
assert not window.windowIcon().isNull()
# A non-null QIcon alone can still be an empty/corrupt image. Verify that the
# bundled ICO can actually render the sizes used by window and taskbar shells.
for icon_size in (16, 24, 32, 48, 256):
    assert not window.windowIcon().pixmap(icon_size, icon_size).isNull(), icon_size
from we2110_i18n import about_html
for language in ("fa", "en"):
    about = about_html(language, "Morteza Taheri", APP_VER)
    assert "github.com/morteza-taheri/HBM_WE2110_Panel" in about
    assert "docs/PROTOCOL.md" in about
    assert "WE2110-User-Manual.pdf" in about
    assert "/issues" in about
    assert "/blob/main/LICENSE" in about
    # The About window must show exactly the version the binary was built from.
    assert about.count(APP_VER) >= 2, language
assert window.rows["PFT"].editors[0].maxLength() == 250
assert window.rows["AFT"].editors[0].maxLength() == 50
assert window.sel_stopbits.currentText() == "1"
assert [window.sel_stopbits.itemText(i) for i in range(window.sel_stopbits.count())] == ["1", "2"]

# Language changes must translate the UI, preserve protocol values and restore RTL.
from PySide6.QtCore import Qt
window.cb_language.setCurrentIndex(1)
assert window.language == "en"
assert window.tabs.tabText(0).strip() == "Select"
assert window.btn_save_device.text() == "Save TDD1"
window.show_help()
assert "Command Reference" in window.viewer.toPlainText()
window.cb_language.setCurrentIndex(0)
assert "خلاصهٔ دستورهای WE2110" in window.viewer.toPlainText()
window.cb_language.setCurrentIndex(1)
assert "Command Reference" in window.viewer.toPlainText()
print_menu = window.menuBar().actions()[1].menu()
assert any(action.text() == "Setup Printer" for action in print_menu.actions())
# Qt printing needs the native Windows spooler, which the offscreen platform
# does not provide; the dialog itself is still exercised where it is available.
if sys.platform == "win32" and os.environ.get("QT_QPA_PLATFORM") == "offscreen":
    print("skip: QPrinter assertions (Windows offscreen has no print subsystem)")
else:
    with patch("PySide6.QtPrintSupport.QPageSetupDialog") as page_setup:
        window.setup_printer()
    assert page_setup.call_count == 1
    assert window.printer is not None
assert window.layoutDirection() == Qt.LeftToRight
assert window.sel_stopbits.currentText() == "1"
window.cb_language.setCurrentIndex(0)
assert window.language == "fa"
assert window.tabs.tabText(0).strip() == "انتخاب"
assert window.layoutDirection() == Qt.RightToLeft

# Table headers and dynamic parameter descriptions must follow the language;
# raw protocol values remain byte-for-byte text.
window._fill_table([
    {"key": "ASF", "query": "ASF?", "value": "8,1",
     "writable": True, "trade": False, "desc": "قفل کلیدها"},
    {"key": "PST1", "query": "PST?1", "value": "عنوان فارسی",
     "writable": True, "trade": False, "desc": "قفل کلیدها"}
])
window.cb_language.setCurrentIndex(1)
assert window.tbl.horizontalHeaderItem(0).text() == "Key"
assert window.tbl.item(0, 4).text() == "Button locks"
assert window.tbl.item(0, 2).text() == "8,1"
assert window.tbl.item(1, 2).text() == "عنوان فارسی"
window.cb_language.setCurrentIndex(0)
assert window.tbl.item(0, 4).text() == "قفل کلیدها"
assert window.cb_port.findData(core.VIRTUAL_PORT) >= 0
assert window.sel_port.findData(core.VIRTUAL_PORT) >= 0
window.cb_port.setCurrentIndex(window.cb_port.findData(core.VIRTUAL_PORT))
window.toggle_connect()
assert window.dev is not None and window.dev.is_simulated
assert window.btn_save_device.isEnabled()
window.cb_language.setCurrentIndex(1)
assert window.btn_conn.text() == "Disconnect"
assert window.lbl_scan_info.text().startswith("Simulation mode:")
window.cb_language.setCurrentIndex(0)
assert window.btn_conn.text() == "قطع"
assert window.lbl_scan_info.text().startswith("حالت آزمایشی:")
# Indexed IAD/LIV query replies contain the range/channel index before settings.
# The connection path starts an initial parameter read in the background.
# Wait for that transaction to finish before testing a second, independent read.
wait_until(lambda: not window.jobs)
window.read_rows(["IAD1", "LIV1", "PRS"])
# Wait for the new asynchronous batch and its GUI callback, not merely for
# values that may already have been populated by the initial connection read.
wait_until(lambda: not window.jobs)
wait_until(lambda: [
    (editor.currentData() if hasattr(editor, "currentData") else editor.text())
    for editor in window.rows["IAD1"].editors
] == ["60000", "3", "5", "0"])
assert window.rows["LIV1"].editors[0].currentData() == "0"
assert window.rows["LIV1"].editors[1].currentData() == "1"
assert window.rows["LIV1"].editors[8].currentData() == "0"
# PRS? returns only 1,2,4,5,6; the hidden PRS3 slot stays blank.
prs_row_live = window.rows["PRS"]
wait_until(lambda: [
    prs_row_live.editors[0].currentData(),
    prs_row_live.editors[1].currentData(),
    prs_row_live.editors[2].currentData() or "",
    prs_row_live.editors[3].text(),
    prs_row_live.editors[4].text(),
    prs_row_live.editors[5].currentData(),
] == ["1", "1", "", "0", "0", "1"])
assert prs_row_live.command() == "PRS,1,1,,0,0,1"
hidden_prs3 = window.dev.ser._params["PRS"].split(",")[2]
prs_write_code, _ = window.dev.execute(prs_row_live.command())
assert prs_write_code == "0"
assert window.dev.ser._params["PRS"].split(",")[2] == hidden_prs3

# Live polling is allowed only for ASCII COF formats; binary formats must stop it.
wait_until(lambda: window._cof_ready and window._cof_format == 3 and window.poller is not None)
# A recent valid stream frame suppresses polling, but a stale frame must
# trigger MSV? polling even if many frames were seen earlier in the session.
window._stop_poller()
window._last_valid_frame_at = time.monotonic()
window._maybe_start_poller()
assert window.poller is None
window._last_valid_frame_at = time.monotonic() - 2.0
window._maybe_start_poller()
assert window.poller is not None
window._stop_poller()
cof_code, _ = window.dev.execute("COF8")
assert cof_code == "0"
window.read_rows(["COF"])
wait_until(lambda: window._cof_format == 8 and window.poller is None)
window.cmd_in.setText("MSV?")
with patch("we2110_panel_qt.QMessageBox.warning") as cof_warning:
    window.send_command()
    cof_warning.assert_called_once()
assert window.cmd_in.text() == "MSV?"
window.cmd_in.clear()
cof_code, _ = window.dev.execute("COF3")
assert cof_code == "0"
window.read_rows(["COF"])
wait_until(lambda: window._cof_format == 3 and window.poller is not None)

wait_until(lambda: window._zs_io_available is True)
window.read_lin()
wait_until(lambda: window.lic_raw[1].text() == "(0)")
window.dev.execute("LIC1,1,0")
window.read_lin()
wait_until(lambda: window.lic_raw[1].text() == "(1)")
assert not window.lic_chk[1].isChecked()
window.lic_edit[1].setText("123.4")
# toggle_lic is normally invoked by the checkbox's clicked signal, which has
# already changed its checked state before the slot runs.
window.lic_chk[1].setChecked(True)
with patch("we2110_panel_qt.QMessageBox.question", return_value=QMessageBox.Yes):
    window.toggle_lic(1, True)
window.read_lin()
wait_until(lambda: window.lic_raw[1].text() == "(123.4)")
assert window.lic_chk[1].isChecked()
assert window.lic_raw[1].text() == "(123.4)", window.lic_raw[1].text()
assert not window.lic_edit[1].isEnabled()
assert not window.lic_write_btn[1].isEnabled()

# Deleting an active point re-enables its editor and Write button.
window.lic_chk[1].setChecked(False)
with patch("we2110_panel_qt.QMessageBox.question", return_value=QMessageBox.Yes):
    window.toggle_lic(1, False)
window.read_lin()
wait_until(lambda: window.lic_raw[1].text() == "(0)")
assert window.lic_edit[1].isEnabled()
assert window.lic_write_btn[1].isEnabled()

# Exercise the I/O test page against the simulator's POR output state.
with patch("we2110_panel_qt.QMessageBox.question", return_value=QMessageBox.Yes):
    window.toggle_out_test(1)
    window.toggle_out_test(3)
window.io_chk_out[1].setChecked(True)
window.io_chk_out[3].setChecked(True)
window.send_por()
wait_until(lambda: window.dev.query_quiet("POR?") == "1,0,1,0,0,0,0,0")
# BusScan must reselect the chosen first address after scanning.
window.dev.address = 31
window.dev.scan = lambda addresses, timeout=0.25: {1: "1", 4: "4"}
window.bus_scan()
wait_until(lambda: window.dev.address == 1 and window.sp_addr.value() == 1)
assert window.dev.query_quiet("ADR?") == "1"
assert window.poller is None or window.poller.addr == 1

simulator = window.dev.ser
# TDD1 also stores physical output state, so clear the active test outputs first.
assert window._clear_test_outputs()
simulator._full_password = "123456"
simulator._full_password_set = True
simulator._full_locked = True
window.in_full_password.setText("123456")
window.unlock_full_access()
wait_until(lambda: not simulator._full_locked)
trade_before_save = simulator._trade_count
assert window.dev.execute("ASF8,1")[0] == "0"

# TDD1 must fail closed if POR? cannot prove that all physical outputs are OFF.
original_query_quiet = window.dev.query_quiet
window.dev.query_quiet = lambda command, timeout=0.7: (
    None if command == "POR?" else original_query_quiet(command, timeout))
with patch("we2110_panel_qt.QMessageBox.question", return_value=QMessageBox.Yes), \
     patch("we2110_panel_qt.QMessageBox.warning", return_value=QMessageBox.Ok):
    window.save_device_settings()
    wait_until(lambda: not window.jobs)
assert simulator._saved_params["ASF"] != "8,1"
window.dev.query_quiet = original_query_quiet

with patch("we2110_panel_qt.QMessageBox.question", return_value=QMessageBox.Yes):
    window.save_device_settings()
wait_until(lambda: simulator._saved_params["ASF"] == "8,1" and simulator._full_locked)
assert simulator._trade_count == trade_before_save
# Re-energize test outputs once more; disconnect must send POR 0000.
with patch("we2110_panel_qt.QMessageBox.question", return_value=QMessageBox.Yes):
    window.toggle_out_test(1)
window.io_chk_out[1].setChecked(True)
window.send_por()
wait_until(lambda: window.dev.query_quiet("POR?").startswith("1,"))

window.disconnect_device()
assert simulator._params["POR"].split(",")[:4] == ["0", "0", "0", "0"]
window.close()


# TXT backups must preserve multi-line values instead of truncating after line 1.
import os
import tempfile
with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as fh:
    fh.write("WE2110 Panel backup\n[ZZZ]\nLINE ONE\nLINE TWO\n[IDN]\nWE\"WE2110\",\"SIM-0001\",P54i\n")
    txt_path = fh.name
try:
    txt_items = window._items_from_txt(txt_path)
    txt_map = {item["key"]: item["value"] for item in txt_items}
    assert txt_map["ZZZ"] == "LINE ONE\nLINE TWO"
    assert txt_map["IDN"] == 'WE"WE2110","SIM-0001",P54i'
finally:
    os.unlink(txt_path)


# PAR export/import mapping must preserve four IAD settings and LIC active state.
with tempfile.NamedTemporaryFile("w", encoding="latin-1", delete=False) as fh:
    fh.write(
        "[IDN]\nWE\"WE2110\",\"SIM-0001\",P54i\n"
        "[IAD1_Load]\n60000\n[IAD1_Point]\n3\n[IAD1_Ziffs]\n5\n"
        "[IAD1_Res]\n0\n"
        "[LIC1]\n123.4\n[LIC1_Active]\n1\n[end]\n"
    )
    par_path = fh.name
try:
    par_items = window._items_from_par(par_path)
    par_map = {item["key"]: item["value"] for item in par_items}
    assert par_map["IAD1"] == "60000,3,5,0"
    assert par_map["LIC1"] == "123.4,1"
finally:
    os.unlink(par_path)


# Exercise the parser against the actual 2002 HBM reference backup in the repo.
reference_par = os.path.join(os.path.dirname(__file__), "..", "HBM", "WE2110", "WE2110.par")
reference_items = window._items_from_par(reference_par)
reference_map = {item["key"]: item["value"] for item in reference_items}
for required_key in ("IDN", "IAD1", "IAD2", "LIV1", "LIV4", "LIC5", "PST1", "MDD1"):
    assert required_key in reference_map, required_key
assert reference_map["IDN"] == 'WE"WE2110","1370218",P54E1'
assert reference_map["IAD1"] == "9000,0,1,0"
assert reference_map["LIV1"] == "0,1,1,0,0,0,1,0,1"

# PRS3 is the original Auto Transmit Format selector; PRS4/5/6 keep their HBM-defined positions.
reference_par_data = window.parse_par(reference_par)
for key in ("PRS1", "PRS2", "PRS3", "PRS4", "PRS5", "PRS6"):
    assert key in reference_par_data, key
full_prs_command = next(cmd for key, cmd in window.par_to_commands(reference_par_data)
                        if key == "PRS")
assert full_prs_command == "PRS,2,3,5,1,1,1"
visible_prs = {"PRS1": "2", "PRS2": "3", "PRS4": "1", "PRS5": "1", "PRS6": "1"}
visible_prs_command = next(cmd for key, cmd in window.par_to_commands(visible_prs)
                           if key == "PRS")
assert visible_prs_command == "PRS,2,3,,1,1,1"
prs_row = window.rows["PRS"]
assert len(prs_row.editors) == 6
# PRS3 is an editable selector, but PRS? omits it; the blank query slot
# must remain blank until the operator or a PAR restore supplies a value.
prs_row.set_raw(",".join(reference_par_data["PRS%d" % n] for n in range(1, 7)))
assert prs_row.editors[2].currentData() == "5"
assert prs_row.editors[3].text() == "1"  # PRS4: offset columns
assert prs_row.editors[4].text() == "1"  # PRS5: offset rows
assert prs_row.editors[5].currentData() == "1"  # PRS6: source
assert prs_row.command() == "PRS,2,3,5,1,1,1"

# IAD?1 includes the range index on the wire; the four editors show only settings.
iad_row = window.rows["IAD1"]
assert len(iad_row.editors) == 4
iad_row.set_raw("9000,0,1,0")
assert iad_row.command() == "IAD1,9000,0,1,0"
prs_row.set_raw("2,3,5,21,1,1")
assert prs_row.command() is None  # PRS4 is limited to 0..20
prs_row.set_raw("2,3,5,1,11,1")
assert prs_row.command() is None  # PRS5 is limited to 0..10
prs_row.set_raw("2,3,5,1,1,1")
assert prs_row.command() == "PRS,2,3,5,1,1,1"

# UTF-8 PAR files are decoded correctly, then non-Latin-1 device text is blocked.
with tempfile.NamedTemporaryFile("wb", suffix=".par", delete=False) as fh:
    fh.write('[PST1]\n"عنوان فارسی"\n[end]\n'.encode("utf-8"))
    utf8_par_path = fh.name
try:
    utf8_par = window.parse_par(utf8_par_path)
    assert utf8_par["PST1"] == '"عنوان فارسی"'
    utf8_items = window._items_from_par(utf8_par_path)
    pst_item = next(item for item in utf8_items if item["key"] == "PST1")
    assert core.build_command(pst_item) is None
finally:
    os.unlink(utf8_par_path)


# Full English coverage: no Persian UI caption may remain on any page.
# Raw device values, PAR text fields and table cells are data, not captions,
# so they are intentionally excluded from this scan.
PERSIAN = re.compile(r"[\u0600-\u06FF]")
window.cb_language.setCurrentIndex(1)
assert window.language == "en"
for _ in range(30):
    app.processEvents()
    time.sleep(0.01)

leaks = {}
for index in range(window.tabs.count()):
    window.tabs.setCurrentIndex(index)
    for _ in range(15):
        app.processEvents()
        time.sleep(0.01)
    tab_name = window.tabs.tabText(index).strip()
    found = set()

    def note(text):
        text = str(text or "").strip()
        if text and PERSIAN.search(text):
            found.add(text.splitlines()[0])

    for widget in window.findChildren(QWidget):
        if isinstance(widget, QGroupBox):
            note(widget.title())
        elif isinstance(widget, QLabel):
            note(widget.text())
        elif isinstance(widget, QAbstractButton):
            note(widget.text())
        elif isinstance(widget, QLineEdit):
            note(widget.placeholderText())
        if isinstance(widget, QComboBox):
            for i in range(widget.count()):
                note(widget.itemText(i))
        note(widget.toolTip())
    for action in window.menuBar().actions():
        note(action.text())
        if action.menu():
            for sub in action.menu().actions():
                note(sub.text())
    for tab_widget in window.findChildren(QTabWidget):
        for i in range(tab_widget.count()):
            note(tab_widget.tabText(i))
    if found:
        leaks[tab_name] = sorted(found)

assert not leaks, "Persian UI text remains in English mode: %r" % leaks
print("English coverage: %d tabs scanned, no Persian UI text" % window.tabs.count())
window.cb_language.setCurrentIndex(0)
