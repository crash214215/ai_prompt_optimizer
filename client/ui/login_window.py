from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QCheckBox)
from PyQt5.QtCore import Qt, pyqtSignal
from .styles import LIGHT_STYLE

class LoginWindow(QWidget):
    """登录窗口"""
    login_success = pyqtSignal(str)  # 登录成功信号，传递token
    
    def __init__(self, api_client):
        super().__init__()
        self.api_client = api_client
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("AI提示词优化工具 - 登录")
        self.setMinimumSize(400, 350)  # 增加高度，使用最小尺寸而不是固定尺寸
        self.resize(450, 380)  # 设置初始大小
        self.setStyleSheet(LIGHT_STYLE)
        
        layout = QVBoxLayout()
        layout.setSpacing(12)  # 减少间距
        layout.setContentsMargins(40, 40, 40, 40)  # 调整边距
        
        # 标题
        title = QLabel("AI提示词优化工具")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18pt; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)
        
        # 用户名
        username_layout = QVBoxLayout()
        username_layout.setSpacing(5)
        username_label = QLabel("用户名:")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        self.username_input.setMinimumHeight(30)  # 设置最小高度
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        layout.addLayout(username_layout)
        
        # 密码
        password_layout = QVBoxLayout()
        password_layout.setSpacing(5)
        password_label = QLabel("密码:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(30)  # 设置最小高度
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        layout.addLayout(password_layout)
        
        # 记住密码（暂未实现）
        self.remember_check = QCheckBox("记住密码")
        layout.addWidget(self.remember_check)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.login_btn = QPushButton("登录")
        self.login_btn.clicked.connect(self.handle_login)
        self.register_btn = QPushButton("注册")
        self.register_btn.clicked.connect(self.show_register_dialog)
        button_layout.addWidget(self.register_btn)
        button_layout.addWidget(self.login_btn)
        layout.addLayout(button_layout)
        
        # 回车键登录
        self.password_input.returnPressed.connect(self.handle_login)
        
        self.setLayout(layout)
    
    def handle_login(self):
        """处理登录"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "警告", "请输入用户名和密码")
            return
        
        # 禁用按钮，防止重复点击
        self.login_btn.setEnabled(False)
        self.register_btn.setEnabled(False)
        self.login_btn.setText("登录中...")
        
        # 使用 QApplication.processEvents() 确保UI更新
        from PyQt5.QtWidgets import QApplication
        QApplication.processEvents()
        
        try:
            token = self.api_client.login(username, password)
            # 登录成功，发送信号
            self.login_success.emit(token)
        except KeyboardInterrupt:
            # 用户中断
            self.login_btn.setEnabled(True)
            self.register_btn.setEnabled(True)
            self.login_btn.setText("登录")
        except Exception as e:
            # 显示详细错误信息
            error_msg = str(e)
            if not error_msg:
                error_msg = "未知错误，请检查网络连接和服务器状态"
            QMessageBox.critical(
                self, 
                "登录失败", 
                f"登录失败：{error_msg}\n\n请检查：\n1. 后端服务是否运行\n2. 服务器地址是否正确\n3. 用户名和密码是否正确"
            )
            self.login_btn.setEnabled(True)
            self.register_btn.setEnabled(True)
            self.login_btn.setText("登录")
    
    def show_register_dialog(self):
        """显示注册对话框"""
        from PyQt5.QtWidgets import QDialog, QFormLayout, QDialogButtonBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle("用户注册")
        dialog.setFixedSize(350, 200)
        
        layout = QFormLayout()
        
        username_edit = QLineEdit()
        email_edit = QLineEdit()
        password_edit = QLineEdit()
        password_edit.setEchoMode(QLineEdit.Password)
        confirm_edit = QLineEdit()
        confirm_edit.setEchoMode(QLineEdit.Password)
        
        layout.addRow("用户名:", username_edit)
        layout.addRow("邮箱:", email_edit)
        layout.addRow("密码:", password_edit)
        layout.addRow("确认密码:", confirm_edit)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.handle_register(
            dialog, username_edit.text(), email_edit.text(), 
            password_edit.text(), confirm_edit.text()
        ))
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def handle_register(self, dialog, username, email, password, confirm_password):
        """处理注册"""
        if not all([username, email, password, confirm_password]):
            QMessageBox.warning(dialog, "警告", "请填写所有字段")
            return
        
        if password != confirm_password:
            QMessageBox.warning(dialog, "警告", "两次输入的密码不一致")
            return
        
        try:
            self.api_client.register(username, email, password)
            QMessageBox.information(dialog, "成功", "注册成功，请登录")
            dialog.accept()
        except Exception as e:
            QMessageBox.critical(dialog, "注册失败", str(e))

