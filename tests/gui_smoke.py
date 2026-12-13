import sys
from PySide6.QtWidgets import QApplication
import we2110_core as core
from we2110_panel_qt import Main

app = QApplication(sys.argv)
window = Main()
assert window.cb_port.findData(core.VIRTUAL_PORT) >= 0
assert window.sel_port.findData(core.VIRTUAL_PORT) >= 0
window.close()
