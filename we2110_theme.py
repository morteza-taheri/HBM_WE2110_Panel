"""Light / dark theme for WE2110 Panel, with Windows auto-detection.

The application must not rely on the system palette: on a dark Windows theme
that palette supplies white window text, which makes light backgrounds (the tab
bar in particular) unreadable. So both themes are defined explicitly here and
applied through a Fusion style + an explicit QPalette + a stylesheet.
"""

import sys

# ------------------------------------------------------------------ palettes
LIGHT = dict(
    window="#f4f5f7", page="#f4f5f7",
    header="#20242c", header_text="#ffffff", header_label="#c8cedb",
    text="#1f2530", dim="#6b7280",
    input_bg="#ffffff", input_border="#cfd5e0",
    button_bg="#e7eaf0", button_hover="#dbe0e9", button_text="#1f2530",
    primary="#0a6cf1", primary_hover="#0b57c2", on_primary="#ffffff",
    danger="#b42318", danger_hover="#921d13",
    tab_bg="#e9ecf2", tab_text="#333a45", tab_hover="#dde3ec",
    tab_sel_bg="#ffffff", tab_sel_text="#0a6cf1",
    pane="#ffffff", border="#dfe3ea",
    table_bg="#ffffff", grid="#eef0f4", th_bg="#eef1f6", th_text="#333a45",
    sel_bg="#dbe9ff", sel_text="#1f2530",
    status_bg="#e9ecf2", status_text="#333a45",
    weightbox="#1b1e24", weight_text="#35e06a",
    box_text="#c8cedb", box_hint="#8b93a1", raw_text="#7a828f",
    warn="#b42318", ok="#0a7a3d", trade="#b45309",
)

DARK = dict(
    window="#1e2027", page="#1e2027",
    header="#14161b", header_text="#ffffff", header_label="#aab2c0",
    text="#e6e9ef", dim="#9aa2ae",
    input_bg="#262a33", input_border="#3a404d",
    button_bg="#2d323c", button_hover="#373d49", button_text="#e6e9ef",
    primary="#2f7ff5", primary_hover="#4a91f7", on_primary="#ffffff",
    danger="#c9382c", danger_hover="#a92c22",
    tab_bg="#262a33", tab_text="#c3c9d4", tab_hover="#31353f",
    tab_sel_bg="#1e2027", tab_sel_text="#6aa8ff",
    pane="#1e2027", border="#31353f",
    table_bg="#23262e", grid="#31353f", th_bg="#2b2f38", th_text="#cfd5e0",
    sel_bg="#2a3b55", sel_text="#e6e9ef",
    status_bg="#262a33", status_text="#c3c9d4",
    weightbox="#101216", weight_text="#35e06a",
    box_text="#c8cedb", box_hint="#8b93a1", raw_text="#8b93a1",
    warn="#ff6b5e", ok="#4ade80", trade="#f0b429",
)

STYLE = """
    QMainWindow { background: %(window)s; }
    QWidget#page { background: %(page)s; }
    QDialog, QMessageBox { background: %(window)s; }

    QLabel#hint { color: %(dim)s; }
    QLabel#dark { color: %(header_label)s; }
    QLabel#warn { color: %(warn)s; }
    QLabel#ok { color: %(ok)s; }
    QLabel#off { color: %(dim)s; }
    QLabel#apptitle { color: %(header_text)s; font-size: 16px; font-weight: 700; }
    QLabel#weight { color: %(weight_text)s; }
    QLabel#boxtext { color: %(box_text)s; }
    QLabel#boxhint { color: %(box_hint)s; }
    QLabel#rawtext { color: %(raw_text)s; }
    QLabel#rowtitle { color: %(text)s; font-weight: 600; }
    QLabel#fieldcap { color: %(dim)s; font-size: 11px; }
    QLabel#arrow { color: %(dim)s; font-size: 18px; font-weight: 700; }
    QLabel#block { color: %(text)s; background: %(tab_bg)s;
                   border: 1px solid %(border)s; border-radius: 4px; padding: 8px 10px; }
    QLabel#blockval { color: %(weight_text)s; background: %(weightbox)s;
                      border-radius: 4px; padding: 10px 14px; font-size: 20px;
                      font-family: Consolas, monospace; }
    QLabel#big { color: %(text)s; font-size: 15px; font-weight: 600; }

    QFrame#sliceRow { background: transparent; border: none; }
    QFrame#card { background: %(pane)s; border: 1px solid %(border)s; border-radius: 6px; }

    QGroupBox {
        border: 1px solid %(border)s; border-radius: 6px;
        margin-top: 14px; padding-top: 8px; color: %(text)s;
    }
    QGroupBox::title {
        subcontrol-origin: margin; left: 10px; padding: 0 4px;
        color: %(text)s; font-weight: 600;
    }

    QMenuBar { background: %(status_bg)s; color: %(text)s; }
    QMenuBar::item { padding: 5px 10px; background: transparent; }
    QMenuBar::item:selected { background: %(primary)s; color: %(on_primary)s; }
    QMenu { background: %(input_bg)s; color: %(text)s; border: 1px solid %(border)s; }
    QMenu::item { padding: 6px 22px; }
    QMenu::item:selected { background: %(primary)s; color: %(on_primary)s; }
    QMenu::separator { height: 1px; background: %(border)s; margin: 4px 8px; }

    QProgressBar {
        border: 1px solid %(border)s; border-radius: 4px;
        background: %(input_bg)s; text-align: center; color: %(text)s;
    }
    QProgressBar::chunk { background: %(primary)s; border-radius: 3px; }

    QFrame#header { background: %(header)s; }
    QFrame#weightbox { background: %(weightbox)s; border-radius: 6px; }

    QPushButton {
        background: %(button_bg)s; border: none; border-radius: 4px;
        padding: 7px 14px; color: %(button_text)s;
    }
    QPushButton:hover { background: %(button_hover)s; }
    QPushButton:disabled { color: %(dim)s; }
    QPushButton#primary { background: %(primary)s; color: %(on_primary)s; font-weight: 600; }
    QPushButton#primary:hover { background: %(primary_hover)s; }
    QPushButton#danger { background: %(danger)s; color: %(on_primary)s; font-weight: 600; }
    QPushButton#danger:hover { background: %(danger_hover)s; }

    QTabWidget::pane { border: 1px solid %(border)s; background: %(pane)s; }
    QTabWidget > QWidget { background: %(pane)s; }
    QTabBar::tab {
        color: %(tab_text)s; padding: 9px 20px; background: %(tab_bg)s;
        margin-left: 2px;
        border-top-left-radius: 4px; border-top-right-radius: 4px;
    }
    QTabBar::tab:selected {
        color: %(tab_sel_text)s; background: %(tab_sel_bg)s; font-weight: 700;
    }
    QTabBar::tab:hover:!selected { background: %(tab_hover)s; }

    QTextEdit, QPlainTextEdit {
        background: %(input_bg)s; color: %(text)s;
        border: 1px solid %(border)s;
        selection-background-color: %(primary)s; selection-color: %(on_primary)s;
    }
    QLineEdit {
        padding: 6px 8px; border: 1px solid %(input_border)s; border-radius: 4px;
        background: %(input_bg)s; color: %(text)s;
        font-family: Consolas, monospace;
        selection-background-color: %(primary)s; selection-color: %(on_primary)s;
    }
    QComboBox {
        padding: 5px 8px; border: 1px solid %(input_border)s; border-radius: 4px;
        background: %(input_bg)s; color: %(text)s;
    }
    QComboBox QAbstractItemView {
        background: %(input_bg)s; color: %(text)s;
        selection-background-color: %(primary)s; selection-color: %(on_primary)s;
    }
    QSpinBox {
        padding: 5px 6px; border: 1px solid %(input_border)s; border-radius: 4px;
        background: %(input_bg)s; color: %(text)s;
    }
    QCheckBox { spacing: 7px; color: %(text)s; }

    QTableWidget {
        background: %(table_bg)s; color: %(text)s;
        border: 1px solid %(border)s; gridline-color: %(grid)s;
        selection-background-color: %(sel_bg)s; selection-color: %(sel_text)s;
    }
    QHeaderView::section {
        background: %(th_bg)s; border: none; padding: 6px;
        font-weight: 600; color: %(th_text)s;
    }
    QTableCornerButton::section { background: %(th_bg)s; border: none; }

    QStatusBar { background: %(status_bg)s; color: %(status_text)s; }
    QStatusBar::item { border: none; }

    QScrollBar:vertical {
        background: %(window)s; width: 12px; margin: 0;
    }
    QScrollBar::handle:vertical {
        background: %(input_border)s; border-radius: 6px; min-height: 24px;
    }
    QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
"""


# --------------------------------------------------------------- detection
def windows_is_dark():
    """True when Windows is set to the dark app theme."""
    if not sys.platform.startswith("win"):
        return False
    try:
        import winreg
        path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path)
        try:
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        finally:
            winreg.CloseKey(key)
        return int(value) == 0
    except Exception:
        return False


def resolve(mode):
    """Turn 'auto' into 'light' or 'dark'."""
    if mode == "dark":
        return "dark"
    if mode == "light":
        return "light"
    return "dark" if windows_is_dark() else "light"


def colors(mode):
    return DARK if resolve(mode) == "dark" else LIGHT


def stylesheet(c):
    return STYLE % c


def make_palette(c):
    from PySide6.QtGui import QColor, QPalette

    pal = QPalette()
    pal.setColor(QPalette.Window, QColor(c["window"]))
    pal.setColor(QPalette.WindowText, QColor(c["text"]))
    pal.setColor(QPalette.Base, QColor(c["input_bg"]))
    pal.setColor(QPalette.AlternateBase, QColor(c["table_bg"]))
    pal.setColor(QPalette.Text, QColor(c["text"]))
    pal.setColor(QPalette.Button, QColor(c["button_bg"]))
    pal.setColor(QPalette.ButtonText, QColor(c["button_text"]))
    pal.setColor(QPalette.Highlight, QColor(c["primary"]))
    pal.setColor(QPalette.HighlightedText, QColor(c["on_primary"]))
    pal.setColor(QPalette.ToolTipBase, QColor(c["input_bg"]))
    pal.setColor(QPalette.ToolTipText, QColor(c["text"]))
    pal.setColor(QPalette.PlaceholderText, QColor(c["dim"]))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        pal.setColor(QPalette.Disabled, role, QColor(c["dim"]))
    return pal


def apply(app, mode="auto"):
    """Apply the theme. Returns (effective_mode, colour_dict)."""
    c = colors(mode)
    app.setStyle("Fusion")
    app.setPalette(make_palette(c))
    app.setStyleSheet(stylesheet(c))
    return resolve(mode), c


def restyle(widget):
    """Re-run the stylesheet on one widget after its objectName changed."""
    try:
        widget.style().unpolish(widget)
        widget.style().polish(widget)
        widget.update()
    except Exception:
        pass
