import sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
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
QTimer.singleShot(600, app.quit)
app.exec()
assert window.lic_raw[1].text() == "(0)", window.lic_raw[1].text()
window.close()
