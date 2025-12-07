"""UI样式定义"""

LIGHT_STYLE = """
QMainWindow {
    background-color: #f5f5f5;
}

QWidget {
    font-family: "Microsoft YaHei", "SimHei", Arial;
    font-size: 10pt;
}

QPushButton {
    background-color: #0078d4;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    min-width: 80px;
}

QTableWidget QPushButton {
    min-width: 0px;
    height: 100%;
    text-align: center;
}

QPushButton:hover {
    background-color: #106ebe;
}

QPushButton:pressed {
    background-color: #005a9e;
}

QPushButton:disabled {
    background-color: #cccccc;
    color: #666666;
}

QLineEdit, QTextEdit {
    border: 1px solid #cccccc;
    border-radius: 4px;
    padding: 6px;
    background-color: white;
}

QLineEdit:focus, QTextEdit:focus {
    border: 2px solid #0078d4;
}

QListWidget {
    border: 1px solid #cccccc;
    border-radius: 4px;
    background-color: white;
}

QListWidget::item {
    padding: 8px;
    border-bottom: 1px solid #eeeeee;
}

QListWidget::item:selected {
    background-color: #e3f2fd;
    color: #1976d2;
}

QLabel {
    color: #333333;
}

QGroupBox {
    border: 1px solid #cccccc;
    border-radius: 4px;
    margin-top: 10px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
}

QTabWidget::pane {
    border: 1px solid #cccccc;
    background-color: white;
}

QTabBar::tab {
    background-color: #f0f0f0;
    color: #333333;
    padding: 8px 16px;
    border: 1px solid #cccccc;
    border-bottom: none;
}

QTabBar::tab:selected {
    background-color: white;
    color: #0078d4;
}

QSplitter::handle {
    background-color: #e0e0e0;
}

QSplitter::handle:horizontal {
    width: 3px;
}

QSplitter::handle:vertical {
    height: 3px;
}

QCheckBox {
    color: #333333;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid #cccccc;
    border-radius: 3px;
    background-color: white;
}

QCheckBox::indicator:checked {
    background-color: #0078d4;
    border-color: #0078d4;
}

QTableWidget {
    border: 1px solid #cccccc;
    border-radius: 4px;
    background-color: white;
    gridline-color: #e0e0e0;
}

QTableWidget::item {
    padding: 4px;
}

QTableWidget::item:selected {
    background-color: #e3f2fd;
    color: #1976d2;
}

QHeaderView::section {
    background-color: #f5f5f5;
    padding: 6px;
    border: 1px solid #cccccc;
    font-weight: bold;
}

QHeaderView::section:vertical {
    background-color: #f5f5f5;
    border: 1px solid #cccccc;
}

QDialog {
    background-color: #f5f5f5;
}

QComboBox {
    border: 1px solid #cccccc;
    border-radius: 4px;
    padding: 6px;
    background-color: white;
    min-width: 120px;
}

QComboBox:hover {
    border: 1px solid #0078d4;
}

QComboBox QAbstractItemView {
    border: 1px solid #cccccc;
    background-color: white;
    selection-background-color: #e3f2fd;
    selection-color: #1976d2;
}

QScrollBar:vertical {
    border: none;
    background-color: #f0f0f0;
    width: 12px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #c0c0c0;
    min-height: 20px;
    border-radius: 6px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #a0a0a0;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background-color: #f0f0f0;
    height: 12px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background-color: #c0c0c0;
    min-width: 20px;
    border-radius: 6px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #a0a0a0;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
"""

DARK_STYLE = """
QMainWindow {
    background-color: #1e1e1e;
}

QWidget {
    font-family: "Microsoft YaHei", "SimHei", Arial;
    font-size: 10pt;
    color: #d4d4d4;
}

QPushButton {
    background-color: #0e639c;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #1177bb;
}

QPushButton:pressed {
    background-color: #0a4f7a;
}

QPushButton:disabled {
    background-color: #3f3f3f;
    color: #666666;
}

QTableWidget QPushButton {
    min-width: 0px;
    height: 100%;
    text-align: center;
}

QLineEdit, QTextEdit {
    border: 1px solid #3f3f3f;
    border-radius: 4px;
    padding: 6px;
    background-color: #252526;
    color: #d4d4d4;
}

QLineEdit:focus, QTextEdit:focus {
    border: 2px solid #0e639c;
}

QListWidget {
    border: 1px solid #3f3f3f;
    border-radius: 4px;
    background-color: #252526;
    color: #d4d4d4;
}

QListWidget::item {
    padding: 8px;
    border-bottom: 1px solid #3f3f3f;
}

QListWidget::item:selected {
    background-color: #094771;
    color: white;
}

QLabel {
    color: #d4d4d4;
}

QGroupBox {
    border: 1px solid #3f3f3f;
    border-radius: 4px;
    margin-top: 10px;
    font-weight: bold;
    color: #d4d4d4;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
}

QTabWidget::pane {
    border: 1px solid #3f3f3f;
    background-color: #252526;
}

QTabBar::tab {
    background-color: #2d2d30;
    color: #d4d4d4;
    padding: 8px 16px;
    border: 1px solid #3f3f3f;
    border-bottom: none;
}

QTabBar::tab:selected {
    background-color: #252526;
    color: #0e639c;
}

QSplitter::handle {
    background-color: #3f3f3f;
}

QSplitter::handle:horizontal {
    width: 3px;
}

QSplitter::handle:vertical {
    height: 3px;
}

QCheckBox {
    color: #d4d4d4;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid #3f3f3f;
    border-radius: 3px;
    background-color: #252526;
}

QCheckBox::indicator:checked {
    background-color: #0e639c;
    border-color: #0e639c;
}

QTableWidget {
    border: 1px solid #3f3f3f;
    border-radius: 4px;
    background-color: #252526;
    color: #d4d4d4;
    gridline-color: #3f3f3f;
}

QTableWidget::item {
    padding: 4px;
    color: #d4d4d4;
}

QTableWidget::item:selected {
    background-color: #094771;
    color: white;
}

QHeaderView::section {
    background-color: #2d2d30;
    padding: 6px;
    border: 1px solid #3f3f3f;
    font-weight: bold;
    color: #d4d4d4;
}

QHeaderView::section:vertical {
    background-color: #2d2d30;
    border: 1px solid #3f3f3f;
    color: #d4d4d4;
}

QDialog {
    background-color: #1e1e1e;
    color: #d4d4d4;
}

QComboBox {
    border: 1px solid #3f3f3f;
    border-radius: 4px;
    padding: 6px;
    background-color: #252526;
    color: #d4d4d4;
    min-width: 120px;
}

QComboBox:hover {
    border: 1px solid #0e639c;
}

QComboBox QAbstractItemView {
    border: 1px solid #3f3f3f;
    background-color: #252526;
    color: #d4d4d4;
    selection-background-color: #094771;
    selection-color: white;
}

QScrollBar:vertical {
    border: none;
    background-color: #2d2d30;
    width: 12px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #424242;
    min-height: 20px;
    border-radius: 6px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #505050;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background-color: #2d2d30;
    height: 12px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background-color: #424242;
    min-width: 20px;
    border-radius: 6px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #505050;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
"""

