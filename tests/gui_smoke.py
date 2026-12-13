import sys
from PySide6.QtCore import QTimer
from unittest.mock import patch
from PySide6.QtWidgets import QApplication, QMessageBox
import we2110_core as core
from we2110_panel_qt import Main

app = QApplication(sys.argv)
window = Main()
assert window.cb_port.findData(core.VIRTUAL_PORT) >= 0
assert window.sel_port.findData(core.VIRTUAL_PORT) >= 0
window.cb_port.setCurrentIndex(window.cb_port.findData(core.VIRTUAL_PORT))
window.toggle_connect()
assert window.dev is not None and window.dev.is_simulated
window.read_lin()
QTimer.singleShot(250, app.quit)
app.exec()
assert window.lic_raw[1].text() == "(0)", window.lic_raw[1].text()
window.dev.execute("LIC1,1,0")
window.read_lin()
QTimer.singleShot(250, app.quit)
app.exec()
assert window.lic_raw[1].text() == "(1)", window.lic_raw[1].text()
assert not window.lic_chk[1].isChecked()
window.lic_edit[1].setText("123.4")
with patch("we2110_panel_qt.QMessageBox.question", return_value=QMessageBox.Yes):
    window.toggle_lic(1, True)
window.read_lin()
QTimer.singleShot(250, app.quit)
app.exec()
assert window.lic_chk[1].isChecked()
assert window.lic_raw[1].text() == "(123.4)", window.lic_raw[1].text()
window.close()
