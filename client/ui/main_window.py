from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QTextEdit, QPushButton, QListWidget,
                             QListWidgetItem, QMessageBox, QComboBox, QGroupBox,
                             QSplitter, QTabWidget, QTableWidget, QTableWidgetItem,
                             QHeaderView, QDialog, QFormLayout, QLineEdit, QDialogButtonBox,
                             QCheckBox, QApplication)

from .styles import LIGHT_STYLE, DARK_STYLE


class OptimizeThread(QThread):
    """优化线程"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, api_client, input_text, template_id, model_config_id):
        super().__init__()
        self.api_client = api_client
        self.input_text = input_text
        self.template_id = template_id
        self.model_config_id = model_config_id
    
    def run(self):
        try:
            result = self.api_client.optimize(
                self.input_text,
                self.template_id,
                self.model_config_id
            )
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

class MainWindow(QMainWindow):
    """主窗口"""
    logout_requested = pyqtSignal()  # 退出登录信号
    
    def __init__(self, api_client):
        super().__init__()
        self.api_client = api_client
        self.templates = []
        self.model_configs = []
        self.current_user = None
        self.current_theme = "light"
        self.is_admin = False  # 是否是管理员
        self._threads = []  # 保存后台线程引用，避免被提前销毁
        self.init_ui()
        # 延迟加载数据，确保窗口完全初始化后再加载
        QTimer.singleShot(100, self._delayed_init)
    
    def _delayed_init(self):
        """延迟初始化，在窗口显示后执行"""
        try:
            self.check_admin_status()
            self.load_data()
        except Exception as e:
            import traceback
            QMessageBox.critical(
                self,
                "初始化失败",
                f"初始化主窗口失败: {str(e)}\n\n{traceback.format_exc()}"
            )
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("AI提示词优化工具")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet(LIGHT_STYLE)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 顶部工具栏
        toolbar = QHBoxLayout()
        self.config_btn = QPushButton("模型配置管理")
        self.config_btn.clicked.connect(self.show_config_dialog)
        self.config_btn.setVisible(False)  # 默认隐藏，只有管理员可见
        self.theme_btn = QPushButton("切换主题")
        self.theme_btn.clicked.connect(self.toggle_theme)
        self.logout_btn = QPushButton("退出登录")
        self.logout_btn.clicked.connect(self.handle_logout)
        toolbar.addWidget(self.config_btn)
        toolbar.addStretch()
        toolbar.addWidget(self.theme_btn)
        toolbar.addWidget(self.logout_btn)
        main_layout.addLayout(toolbar)
        
        # 主内容区域
        splitter = QSplitter(Qt.Horizontal)
        
        # 左侧：输入区域
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        
        # 模板选择
        template_group = QGroupBox("选择模板")
        template_layout = QVBoxLayout()
        self.template_combo = QComboBox()
        self.template_combo.currentIndexChanged.connect(self.on_template_changed)
        template_layout.addWidget(self.template_combo)
        manage_template_btn = QPushButton("管理模板")
        manage_template_btn.clicked.connect(self.show_template_dialog)
        template_layout.addWidget(manage_template_btn)
        template_group.setLayout(template_layout)
        left_layout.addWidget(template_group)
        
        # 输入区域
        input_group = QGroupBox("输入需求")
        input_layout = QVBoxLayout()
        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("请输入您的需求，例如：创建一个前端登录组件")
        self.input_text.setMinimumHeight(200)
        input_layout.addWidget(self.input_text)
        input_group.setLayout(input_layout)
        left_layout.addWidget(input_group)
        
        # 模型选择
        model_group = QGroupBox("选择模型")
        model_layout = QVBoxLayout()
        self.model_combo = QComboBox()
        model_layout.addWidget(self.model_combo)
        model_group.setLayout(model_layout)
        left_layout.addWidget(model_group)
        
        # 优化按钮
        self.optimize_btn = QPushButton("优化提示词")
        self.optimize_btn.clicked.connect(self.handle_optimize)
        self.optimize_btn.setStyleSheet("font-size: 12pt; padding: 10px;")
        left_layout.addWidget(self.optimize_btn)
        
        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)
        
        # 右侧：输出区域
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        
        # 输出区域
        output_group = QGroupBox("优化结果")
        output_layout = QVBoxLayout()
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setPlaceholderText("优化后的提示词将显示在这里")
        output_layout.addWidget(self.output_text)
        output_group.setLayout(output_layout)
        right_layout.addWidget(output_group)
        
        # 复制按钮
        copy_btn = QPushButton("复制结果")
        copy_btn.clicked.connect(self.copy_result)
        right_layout.addWidget(copy_btn)
        
        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
        
        # 底部：历史记录标签页
        tabs = QTabWidget()
        
        # 历史记录
        history_widget = QWidget()
        history_layout = QVBoxLayout()
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["时间", "输入", "输出", "操作"])
        # 设置列宽模式
        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # 时间列自适应
        header.setSectionResizeMode(1, QHeaderView.Stretch)  # 输入列拉伸
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # 输出列拉伸
        header.setSectionResizeMode(3, QHeaderView.Fixed)  # 操作列固定宽度
        # 设置最小列宽
        self.history_table.setColumnWidth(0, 150)  # 时间列最小宽度
        self.history_table.setColumnWidth(3, 120)   # 操作列宽度（确保按钮文字完整显示）
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        # 隐藏垂直表头（行号列）
        self.history_table.verticalHeader().setVisible(False)
        # 设置行高，确保按钮有足够空间显示文字
        self.history_table.verticalHeader().setDefaultSectionSize(55)
        self.history_table.cellDoubleClicked.connect(self.load_history_item)
        history_layout.addWidget(self.history_table)
        refresh_history_btn = QPushButton("刷新历史")
        refresh_history_btn.clicked.connect(self.load_history)
        history_layout.addWidget(refresh_history_btn)
        history_widget.setLayout(history_layout)
        tabs.addTab(history_widget, "历史记录")
        
        main_layout.addWidget(tabs)
    
    def check_admin_status(self):
        """检查用户是否是管理员"""
        try:
            user = self.api_client.get_current_user()
            self.current_user = user
            self.is_admin = user.get("role") == "admin"
            # 显示/隐藏管理员按钮
            self.config_btn.setVisible(self.is_admin)
        except Exception as e:
            print(f"检查管理员状态失败: {e}")
            self.is_admin = False
    
    def load_data(self):
        """加载数据"""
        try:
            # 加载模板
            self.refresh_templates_only()
            
            # 加载模型配置（普通用户只能看到激活的）
            self.model_configs = self.api_client.get_model_configs()
            self.model_combo.clear()
            if not self.model_configs:
                self.model_combo.addItem("暂无可用模型", None)
            else:
                for config in self.model_configs:
                    if config.get('is_active'):
                        self.model_combo.addItem(f"{config['name']} ({config['provider']})", config['id'])
            
            # 加载历史记录
            self.load_history()
        except Exception as e:
            QMessageBox.warning(self, "警告", f"加载数据失败: {str(e)}")
    
    def on_template_changed(self):
        """模板选择改变"""
        pass

    def refresh_templates_only(self):
        """仅刷新模板列表与下拉框"""
        try:
            QApplication.processEvents()
            templates = self.api_client.get_templates()
            QApplication.processEvents()
            self.templates = templates
            self.template_combo.clear()
            self.template_combo.addItem("无模板", None)
            for template in templates:
                category = template.get('category') or "未分类"
                self.template_combo.addItem(f"{template['name']} ({category})", template['id'])
        except Exception as e:
            QMessageBox.warning(self, "警告", f"刷新模板失败: {e}")
    
    def handle_optimize(self):
        """处理优化请求"""
        input_text = self.input_text.toPlainText().strip()
        if not input_text:
            QMessageBox.warning(self, "警告", "请输入需求")
            return
        
        template_id = self.template_combo.currentData()
        model_config_id = self.model_combo.currentData()
        
        if not model_config_id:
            QMessageBox.warning(self, "警告", "请先配置模型")
            return
        
        self.optimize_btn.setEnabled(False)
        self.optimize_btn.setText("优化中...")
        self.output_text.setPlainText("正在优化，请稍候...")
        
        # 在后台线程中执行优化
        self.optimize_thread = OptimizeThread(
            self.api_client, input_text, template_id, model_config_id
        )
        self.optimize_thread.finished.connect(self.on_optimize_finished)
        self.optimize_thread.error.connect(self.on_optimize_error)
        self.optimize_thread.start()
    
    def on_optimize_finished(self, result):
        """优化完成"""
        self.output_text.setPlainText(result['optimized_prompt'])
        self.optimize_btn.setEnabled(True)
        self.optimize_btn.setText("优化提示词")
        self.load_history()  # 刷新历史记录
    
    def on_optimize_error(self, error_msg):
        """优化失败"""
        QMessageBox.critical(self, "优化失败", error_msg)
        self.optimize_btn.setEnabled(True)
        self.optimize_btn.setText("优化提示词")
        self.output_text.setPlainText("")
    
    def copy_result(self):
        """复制结果"""
        text = self.output_text.toPlainText()
        if text:
            from PyQt5.QtWidgets import QApplication
            QApplication.clipboard().setText(text)
            QMessageBox.information(self, "成功", "已复制到剪贴板")
        else:
            QMessageBox.warning(self, "警告", "没有可复制的内容")
    
    def load_history(self):
        """加载历史记录"""
        try:
            result = self.api_client.get_histories(page=1, page_size=50)
            histories = result.get('items', [])
            
            self.history_table.setRowCount(len(histories))
            for i, history in enumerate(histories):
                from datetime import datetime
                created_at = datetime.fromisoformat(history['created_at'].replace('Z', '+00:00'))
                time_str = created_at.strftime('%Y-%m-%d %H:%M:%S')
                
                self.history_table.setItem(i, 0, QTableWidgetItem(time_str))
                # 输入和输出列显示完整内容，让列宽自适应
                input_text = history['input_text']
                output_text = history['optimized_prompt']
                self.history_table.setItem(i, 1, QTableWidgetItem(input_text))
                self.history_table.setItem(i, 2, QTableWidgetItem(output_text))
                
                # 操作按钮 - 自适应填满单元格
                btn_widget = QWidget()
                btn_layout = QHBoxLayout()
                btn_layout.setContentsMargins(3, 3, 3, 3)
                btn_layout.setSpacing(0)
                view_btn = QPushButton("查看")
                # 按钮自适应宽度，填满可用空间
                btn_layout.addWidget(view_btn, 1)  # 拉伸因子为1，填满可用空间
                btn_widget.setLayout(btn_layout)
                view_btn.clicked.connect(lambda checked, h=history: self.view_history(h))
                self.history_table.setCellWidget(i, 3, btn_widget)
            
            # 确保时间列和操作列有合适的宽度
            if self.history_table.columnWidth(0) < 150:
                self.history_table.setColumnWidth(0, 150)
            if self.history_table.columnWidth(3) < 120:
                self.history_table.setColumnWidth(3, 120)  # 确保操作列宽度足够显示按钮文字
        except Exception as e:
            QMessageBox.warning(self, "警告", f"加载历史记录失败: {str(e)}")
    
    def load_history_item(self, row, col):
        """双击加载历史记录项"""
        try:
            result = self.api_client.get_histories(page=1, page_size=50)
            histories = result.get('items', [])
            if row < len(histories):
                history = histories[row]
                self.input_text.setPlainText(history['input_text'])
                self.output_text.setPlainText(history['optimized_prompt'])
        except Exception as e:
            QMessageBox.warning(self, "警告", f"加载历史记录失败: {str(e)}")
    
    def view_history(self, history):
        """查看历史记录详情"""
        dialog = QDialog(self)
        dialog.setWindowTitle("历史记录详情")
        dialog.setFixedSize(600, 500)
        # 应用当前主题样式
        if self.current_theme == "dark":
            dialog.setStyleSheet(DARK_STYLE)
        else:
            dialog.setStyleSheet(LIGHT_STYLE)
        
        layout = QVBoxLayout()
        
        input_label = QLabel("输入:")
        input_text = QTextEdit()
        input_text.setPlainText(history['input_text'])
        input_text.setReadOnly(True)
        layout.addWidget(input_label)
        layout.addWidget(input_text)
        
        output_label = QLabel("优化结果:")
        output_text = QTextEdit()
        output_text.setPlainText(history['optimized_prompt'])
        output_text.setReadOnly(True)
        layout.addWidget(output_label)
        layout.addWidget(output_text)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def show_template_dialog(self):
        """模板管理（用户可自定义，仅能编辑/删除自己创建的模板）"""
        # 确保拿到当前用户
        if not self.current_user:
            try:
                self.current_user = self.api_client.get_current_user()
            except Exception:
                pass
        current_user_id = self.current_user.get("id") if self.current_user else None

        dialog = QDialog(self)
        dialog.setWindowTitle("模板管理")
        dialog.setMinimumSize(700, 520)
        if self.current_theme == "dark":
            dialog.setStyleSheet(DARK_STYLE)
        else:
            dialog.setStyleSheet(LIGHT_STYLE)

        layout = QVBoxLayout()
        dialog_changed = {"changed": False}  # 使用可变对象在闭包中标记是否有变更

        # 加载提示标签
        loading_label = QLabel("加载中...")
        loading_label.setAlignment(Qt.AlignCenter)
        if self.current_theme == "dark":
            loading_label.setStyleSheet("color: #d4d4d4; padding: 10px; font-size: 12pt;")
        else:
            loading_label.setStyleSheet("color: #666666; padding: 10px; font-size: 12pt;")
        loading_label.hide()
        layout.addWidget(loading_label)

        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["名称", "分类", "公开", "操作"])
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.Fixed)
        table.setColumnWidth(3, 200)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(50)
        layout.addWidget(table)

        class TemplateFetchThread(QThread):
            success = pyqtSignal(list)
            error = pyqtSignal(str)

            def __init__(self, api_client, parent=None):
                super().__init__(parent)
                self.api_client = api_client

            def run(self_inner):
                try:
                    data = self_inner.api_client.get_templates()
                    self_inner.success.emit(data)
                except Exception as e:
                    self_inner.error.emit(str(e))

        def open_form(existing=None):
            form = QDialog(dialog)
            form.setWindowTitle("编辑模板" if existing else "新建模板")
            form.setMinimumWidth(500)
            if self.current_theme == "dark":
                form.setStyleSheet(DARK_STYLE)
            else:
                form.setStyleSheet(LIGHT_STYLE)

            form_layout = QFormLayout()
            name_edit = QLineEdit(existing["name"] if existing else "")
            category_edit = QLineEdit(existing.get("category") or "" if existing else "")
            desc_edit = QTextEdit(existing.get("description") or "" if existing else "")
            content_edit = QTextEdit(existing.get("content") or "" if existing else "")
            content_edit.setPlaceholderText("请输入模板的结构/要点，例如：需求描述、上下文、输出要求、约束条件")
            content_edit.setMinimumHeight(120)
            is_public_cb = QCheckBox("公开")
            if existing:
                is_public_cb.setChecked(existing.get("is_public", False))

            form_layout.addRow("名称", name_edit)
            form_layout.addRow("分类", category_edit)
            form_layout.addRow("描述", desc_edit)
            form_layout.addRow("结构/内容", content_edit)
            form_layout.addRow(is_public_cb)

            buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)

            def save_template():
                name = name_edit.text().strip()
                content_value = content_edit.toPlainText().strip()
                if not name:
                    QMessageBox.warning(form, "警告", "名称不能为空")
                    return
                if not content_value:
                    QMessageBox.warning(form, "警告", "结构/内容不能为空")
                    return
                payload = {
                    "name": name,
                    "category": category_edit.text().strip() or None,
                    "description": desc_edit.toPlainText().strip() or None,
                    "content": content_value,
                    "is_public": is_public_cb.isChecked()
                }
                try:
                    if existing:
                        self.api_client.update_template(existing["id"], payload)
                    else:
                        self.api_client.create_template(payload)
                    QMessageBox.information(form, "成功", "保存成功")
                    dialog_changed["changed"] = True
                    form.accept()
                    refresh_list()
                except Exception as e:
                    QMessageBox.critical(form, "失败", str(e))

            buttons.accepted.connect(save_template)
            buttons.rejected.connect(form.reject)

            form_layout.addWidget(buttons)
            form.setLayout(form_layout)
            form.exec_()

        def refresh_list():
            table.setEnabled(False)
            table.hide()
            loading_label.show()
            QApplication.processEvents()

            def on_success(templates):
                self.templates = templates
                table.setUpdatesEnabled(False)
                table.setRowCount(0)
                for idx, tpl in enumerate(templates):
                    row = table.rowCount()
                    table.insertRow(row)
                    table.setItem(row, 0, QTableWidgetItem(tpl.get("name", "")))
                    table.setItem(row, 1, QTableWidgetItem(tpl.get("category") or "未分类"))
                    table.setItem(row, 2, QTableWidgetItem("是" if tpl.get("is_public") else "否"))

                    can_edit = current_user_id is not None and tpl.get("created_by") == current_user_id
                    btn_widget = QWidget()
                    btn_layout = QHBoxLayout()
                    btn_layout.setContentsMargins(0, 0, 0, 0)
                    btn_layout.setSpacing(8)
                    edit_btn = QPushButton("编辑")
                    delete_btn = QPushButton("删除")
                    edit_btn.setEnabled(can_edit)
                    delete_btn.setEnabled(can_edit)
                    edit_btn.setMinimumWidth(70)
                    delete_btn.setMinimumWidth(70)
                    btn_layout.addWidget(edit_btn)
                    btn_layout.addWidget(delete_btn)
                    btn_layout.addStretch()
                    btn_widget.setLayout(btn_layout)
                    table.setCellWidget(row, 3, btn_widget)

                    def make_edit(tpl_ref):
                        return lambda: open_form(tpl_ref)

                    def make_delete(tpl_ref):
                        def _delete():
                            reply = QMessageBox.question(
                                dialog,
                                "确认删除",
                                f"确定删除模板 {tpl_ref.get('name')} 吗？",
                                QMessageBox.Yes | QMessageBox.No,
                                QMessageBox.No
                            )
                            if reply == QMessageBox.Yes:
                                try:
                                    self.api_client.delete_template(tpl_ref["id"])
                                    QMessageBox.information(dialog, "成功", "删除成功")
                                    dialog_changed["changed"] = True
                                    refresh_list()
                                except Exception as e:
                                    QMessageBox.critical(dialog, "失败", str(e))
                        return _delete

                    edit_btn.clicked.connect(make_edit(tpl))
                    delete_btn.clicked.connect(make_delete(tpl))

                    if (idx + 1) % 5 == 0:
                        QApplication.processEvents()
                table.setUpdatesEnabled(True)
                loading_label.hide()
                table.show()
                table.setEnabled(True)

            def on_error(msg):
                loading_label.hide()
                table.show()
                table.setEnabled(True)
                QApplication.processEvents()
                QMessageBox.warning(dialog, "警告", f"加载模板失败: {msg}")

            fetch_thread = TemplateFetchThread(self.api_client, dialog)
            fetch_thread.success.connect(on_success)
            fetch_thread.error.connect(on_error)
            fetch_thread.finished.connect(fetch_thread.deleteLater)
            # 持有引用，避免线程被回收导致崩溃
            self._threads.append(fetch_thread)
            def _cleanup():
                if fetch_thread in self._threads:
                    self._threads.remove(fetch_thread)
            fetch_thread.finished.connect(_cleanup)
            fetch_thread.start()

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("新建模板")
        add_btn.clicked.connect(lambda: open_form(None))
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(refresh_list)
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        dialog.setLayout(layout)
        dialog.show()
        QApplication.processEvents()
        QTimer.singleShot(50, refresh_list)
        dialog.exec_()
        # 仅在数据有变更时刷新下拉，且异步避免阻塞
        if dialog_changed["changed"]:
            QTimer.singleShot(100, self.refresh_templates_only)
    
    def show_config_dialog(self):
        """显示模型配置管理对话框（仅管理员）"""
        if not self.is_admin:
            QMessageBox.warning(self, "权限不足", "只有管理员可以配置模型")
            return
        
        # 创建配置管理窗口
        config_window = QDialog(self)
        config_window.setWindowTitle("模型配置管理")
        config_window.setMinimumSize(900, 600)
        # 应用当前主题样式
        if self.current_theme == "dark":
            config_window.setStyleSheet(DARK_STYLE)
        else:
            config_window.setStyleSheet(LIGHT_STYLE)
        
        layout = QVBoxLayout()
        
        # 加载提示标签
        loading_label = QLabel("加载中...")
        loading_label.setAlignment(Qt.AlignCenter)
        # 根据主题设置样式
        if self.current_theme == "dark":
            loading_label.setStyleSheet("color: #d4d4d4; padding: 10px; font-size: 12pt;")
        else:
            loading_label.setStyleSheet("color: #666666; padding: 10px; font-size: 12pt;")
        loading_label.hide()  # 初始隐藏
        layout.addWidget(loading_label)
        
        # 配置列表表格
        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["ID", "名称", "提供者", "模型", "状态", "操作"])
        # 设置列宽模式
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # ID列自适应
        header.setSectionResizeMode(1, QHeaderView.Stretch)  # 名称列拉伸
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # 提供者列自适应
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # 模型列自适应
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # 状态列自适应
        header.setSectionResizeMode(5, QHeaderView.Fixed)  # 操作列固定宽度
        # 设置最小列宽
        table.setColumnWidth(0, 50)   # ID列最小宽度
        table.setColumnWidth(2, 80)   # 提供者列最小宽度
        table.setColumnWidth(4, 60)   # 状态列最小宽度
        table.setColumnWidth(5, 200)  # 操作列固定宽度（90+90+间距+边距）
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        # 隐藏垂直表头（行号列）
        table.verticalHeader().setVisible(False)
        # 设置行高，确保按钮有足够空间显示文字
        table.verticalHeader().setDefaultSectionSize(55)
        
        class ConfigFetchThread(QThread):
            success = pyqtSignal(list)
            error = pyqtSignal(str)

            def __init__(self, api_client, parent=None):
                super().__init__(parent)
                self.api_client = api_client

            def run(self):
                try:
                    configs = self.api_client.get_model_configs()
                    self.success.emit(configs)
                except Exception as e:
                    self.error.emit(str(e))

        # 刷新列表（异步线程，避免阻塞UI）
        def refresh_list():
            table.setRowCount(0)
            table.setEnabled(False)  # 禁用表格，显示加载状态
            table.hide()  # 隐藏表格
            loading_label.show()  # 显示加载提示
            QApplication.processEvents()  # 保持UI响应
            
            def on_success(configs):
                loading_label.hide()  # 隐藏加载提示
                table.show()  # 显示表格
                table.setEnabled(True)
                if not configs:
                    return
                
                # 批量更新表格，减少UI刷新次数
                table.setUpdatesEnabled(False)  # 禁用更新以提高性能
                for config in configs:
                    row = table.rowCount()
                    table.insertRow(row)
                    table.setItem(row, 0, QTableWidgetItem(str(config.get('id', ''))))
                    table.setItem(row, 1, QTableWidgetItem(config.get('name', '')))
                    table.setItem(row, 2, QTableWidgetItem(config.get('provider', '')))
                    table.setItem(row, 3, QTableWidgetItem(config.get('model_name', 'N/A')))
                    status = "激活" if config.get('is_active') else "禁用"
                    table.setItem(row, 4, QTableWidgetItem(status))
                    
                    # 操作按钮 - 自适应填满单元格
                    btn_widget = QWidget()
                    btn_layout = QHBoxLayout()
                    btn_layout.setContentsMargins(3, 3, 3, 3)
                    btn_layout.setSpacing(4)
                    edit_btn = QPushButton("编辑")
                    # 按钮自适应宽度，填满可用空间
                    edit_btn.clicked.connect(lambda checked, c=config: self.show_edit_config_form(config_window, c, refresh_list))
                    delete_btn = QPushButton("删除")
                    # 按钮自适应宽度，填满可用空间
                    delete_btn.clicked.connect(lambda checked, c=config: self.delete_config_confirm(config_window, c, refresh_list))
                    btn_layout.addWidget(edit_btn, 1)  # 拉伸因子为1，平均分配空间
                    btn_layout.addWidget(delete_btn, 1)  # 拉伸因子为1，平均分配空间
                    btn_widget.setLayout(btn_layout)
                    table.setCellWidget(row, 5, btn_widget)
                    
                    # 每处理5条记录，处理一次事件以保持响应
                    if (row + 1) % 5 == 0:
                        QApplication.processEvents()
                
                table.setUpdatesEnabled(True)  # 重新启用更新
                
                # 确保各列有合适的宽度
                table.resizeColumnsToContents()
                # 设置最小列宽
                if table.columnWidth(0) < 50:
                    table.setColumnWidth(0, 50)   # ID列
                if table.columnWidth(2) < 80:
                    table.setColumnWidth(2, 80)   # 提供者列
                if table.columnWidth(3) < 120:
                    table.setColumnWidth(3, 120)  # 模型列
                if table.columnWidth(4) < 60:
                    table.setColumnWidth(4, 60)   # 状态列
                # 强制设置操作列宽度，确保按钮文字完全显示
                table.setColumnWidth(5, 180)  # 操作列固定宽度（按钮自适应宽度+间距+边距）

            def on_error(msg):
                table.setEnabled(True)
                loading_label.hide()
                QMessageBox.warning(config_window, "错误", f"加载配置列表失败: {msg}")

            fetch_thread = ConfigFetchThread(self.api_client, config_window)
            fetch_thread.success.connect(on_success)
            fetch_thread.error.connect(on_error)
            fetch_thread.finished.connect(fetch_thread.deleteLater)
            # 持有引用，避免线程被回收导致崩溃
            self._threads.append(fetch_thread)
            def _cleanup():
                if fetch_thread in self._threads:
                    self._threads.remove(fetch_thread)
            fetch_thread.finished.connect(_cleanup)
            fetch_thread.start()
        
        layout.addWidget(table)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("添加配置")
        add_btn.clicked.connect(lambda: self.show_config_form(config_window, None, refresh_list))
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(refresh_list)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        close_btn = QPushButton("关闭")
        def close_dialog():
            config_window.done(QDialog.Accepted)  # 使用done()立即关闭
        close_btn.clicked.connect(close_dialog)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)
        
        config_window.setLayout(layout)
        
        # 先显示窗口，让用户看到界面
        config_window.show()
        QApplication.processEvents()  # 处理事件，确保窗口显示
        
        # 延迟应用主题样式，避免阻塞窗口显示
        def apply_theme_delayed():
            self._apply_theme_to_children(config_window, self.current_theme)
            # 再次确保表格应用主题
            if self.current_theme == "dark":
                table.setStyleSheet(DARK_STYLE)
            else:
                table.setStyleSheet(LIGHT_STYLE)
        
        QTimer.singleShot(10, apply_theme_delayed)
        
        # 延迟加载数据，避免阻塞UI
        QTimer.singleShot(50, refresh_list)
        
        # 使用模态对话框
        config_window.exec_()
        
        # 对话框关闭后立即返回，不执行任何操作
        # 完全移除关闭时的自动刷新，避免阻塞
        # 用户可以通过重新打开配置管理界面或手动刷新来更新数据
    
    def show_config_form(self, parent, config=None, refresh_callback=None):
        """显示配置表单对话框（添加或编辑）"""
        dialog = QDialog(parent)
        dialog.setWindowTitle("编辑模型配置" if config else "添加模型配置")
        dialog.setFixedSize(550, 500)
        # 应用当前主题样式
        if self.current_theme == "dark":
            dialog.setStyleSheet(DARK_STYLE)
        else:
            dialog.setStyleSheet(LIGHT_STYLE)
        
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        name_edit = QLineEdit()
        name_edit.setPlaceholderText("配置名称，如：OpenAI GPT-4")
        if config:
            name_edit.setText(config.get('name', ''))
        
        # 提供者选择
        provider_combo = QComboBox()
        # 确保下拉框应用主题样式
        if self.current_theme == "dark":
            provider_combo.setStyleSheet(DARK_STYLE)
        else:
            provider_combo.setStyleSheet(LIGHT_STYLE)
        provider_combo.addItems(["openai", "baidu", "qwen", "zhipu", "doubao", "kimi", "deepseek"])
        if config:
            provider_combo.setCurrentText(config.get('provider', 'openai'))
        else:
            provider_combo.setCurrentText("openai")
        
        # API密钥
        api_key_edit = QLineEdit()
        api_key_edit.setPlaceholderText("API密钥（编辑时留空则不修改）")
        api_key_edit.setEchoMode(QLineEdit.Password)
        
        # Secret Key（仅百度需要）
        secret_key_label = QLabel("Secret Key:")
        secret_key_edit = QLineEdit()
        secret_key_edit.setPlaceholderText("Secret Key（仅百度文心一言需要，编辑时留空则不修改）")
        secret_key_edit.setEchoMode(QLineEdit.Password)
        secret_key_edit.setVisible(False)
        secret_key_label.setVisible(False)
        
        # 模型名称下拉框
        model_name_combo = QComboBox()
        model_name_combo.setEditable(False)
        # 确保下拉框应用主题样式（在设置属性后应用）
        if self.current_theme == "dark":
            model_name_combo.setStyleSheet(DARK_STYLE)
        else:
            model_name_combo.setStyleSheet(LIGHT_STYLE)
        
        # 激活状态
        is_active_check = QCheckBox()
        if config:
            is_active_check.setChecked(config.get('is_active', True))
        else:
            is_active_check.setChecked(True)
        
        # 模型列表定义
        model_lists = {
            "openai": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo", "gpt-3.5-turbo-16k"],
            "baidu": ["ernie-bot-turbo", "ernie-bot", "ernie-bot-4", "ernie-bot-8k"],
            "qwen": ["qwen-turbo", "qwen-plus", "qwen-max", "qwen-max-longcontext"],
            "zhipu": ["glm-4", "glm-4-plus", "glm-3-turbo", "glm-4-flash"],
            "doubao": ["doubao-pro-4k", "doubao-pro-32k", "doubao-lite-4k", "doubao-lite-32k"],
            "kimi": ["moonshot-v1-8k", "moonshot-v1-32k", "moonshot-v1-128k"],
            "deepseek": ["deepseek-chat", "deepseek-coder"]
        }
        
        def update_model_list(provider):
            """根据提供者更新模型列表"""
            model_name_combo.clear()
            models = model_lists.get(provider, [])
            model_name_combo.addItems(models)
            if config and config.get('model_name'):
                idx = model_name_combo.findText(config.get('model_name'))
                if idx >= 0:
                    model_name_combo.setCurrentIndex(idx)
            elif models:
                model_name_combo.setCurrentIndex(0)
            
            # 显示/隐藏 Secret Key 字段
            if provider == "baidu":
                secret_key_edit.setVisible(True)
                secret_key_label.setVisible(True)
            else:
                secret_key_edit.setVisible(False)
                secret_key_label.setVisible(False)
        
        provider_combo.currentTextChanged.connect(update_model_list)
        if config:
            update_model_list(config.get('provider', 'openai'))
        else:
            update_model_list("openai")
        
        form_layout.addRow("配置名称:", name_edit)
        form_layout.addRow("提供者:", provider_combo)
        form_layout.addRow("API密钥:", api_key_edit)
        form_layout.addRow(secret_key_label, secret_key_edit)
        form_layout.addRow("模型名称:", model_name_combo)
        form_layout.addRow("激活状态:", is_active_check)
        
        layout.addLayout(form_layout)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.save_config_form(
            dialog, config, name_edit.text(), provider_combo.currentText(),
            api_key_edit.text(), model_name_combo.currentText(), 
            secret_key_edit.text(), is_active_check.isChecked(), refresh_callback
        ))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def show_edit_config_form(self, parent, config, refresh_callback):
        """显示编辑配置表单"""
        self.show_config_form(parent, config, refresh_callback)
    
    def save_config_form(self, dialog, config, name, provider, api_key, model_name, secret_key, is_active, refresh_callback):
        """保存配置表单"""
        if not all([name, provider, model_name]):
            QMessageBox.warning(dialog, "警告", "请填写所有必填字段")
            return
        
        # 新建配置需要API密钥
        if not config and not api_key:
            QMessageBox.warning(dialog, "警告", "新建配置需要填写API密钥")
            return
        
        # 百度文心一言需要secret_key
        if provider == "baidu" and not secret_key and not config:
            QMessageBox.warning(dialog, "警告", "百度文心一言需要填写 Secret Key")
            return
        
        try:
            config_data = {
                "name": name,
                "provider": provider,
                "model_name": model_name,
                "is_active": is_active
            }
            
            # 如果提供了API密钥，则更新
            if api_key:
                config_data["api_key"] = api_key
            
            # 如果有secret_key，添加到parameters中
            if secret_key:
                config_data["parameters"] = {"secret_key": secret_key}
            elif config and provider == "baidu":
                # 编辑时如果没有提供secret_key，保留原有的
                if config.get('parameters') and 'secret_key' in config.get('parameters', {}):
                    config_data["parameters"] = config.get('parameters')
            
            if config:
                # 更新配置
                self.api_client.update_model_config(config['id'], config_data)
                QMessageBox.information(dialog, "成功", "配置已更新")
            else:
                # 创建配置
                self.api_client.create_model_config(config_data)
                QMessageBox.information(dialog, "成功", "配置已创建")
            
            dialog.accept()
            if refresh_callback:
                refresh_callback()
        except Exception as e:
            QMessageBox.critical(dialog, "失败", str(e))
    
    def delete_config_confirm(self, parent, config, refresh_callback):
        """确认删除配置"""
        reply = QMessageBox.question(
            parent,
            "确认删除",
            f"确定要删除配置 '{config['name']}' 吗？\n此操作不可恢复！",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.api_client.delete_model_config(config['id'])
                QMessageBox.information(parent, "成功", "配置已删除")
                if refresh_callback:
                    refresh_callback()
            except Exception as e:
                QMessageBox.critical(parent, "失败", f"删除失败: {str(e)}")
    
    def toggle_theme(self):
        """切换主题"""
        if self.current_theme == "light":
            self.setStyleSheet(DARK_STYLE)
            self.current_theme = "dark"
        else:
            self.setStyleSheet(LIGHT_STYLE)
            self.current_theme = "light"
        # 重新应用主题到所有子组件
        self._apply_theme_to_children(self, self.current_theme)
    
    def _apply_theme_to_children(self, widget, theme):
        """递归应用主题到所有子组件"""
        style = DARK_STYLE if theme == "dark" else LIGHT_STYLE
        # 批量处理，减少样式设置次数
        widgets_to_style = []
        for child in widget.findChildren(QWidget):
            if isinstance(child, (QTableWidget, QComboBox, QLineEdit, QTextEdit, QListWidget)):
                widgets_to_style.append(child)
        
        # 批量设置样式，每设置10个处理一次事件
        for i, child in enumerate(widgets_to_style):
            child.setStyleSheet(style)
            if (i + 1) % 10 == 0:
                QApplication.processEvents()
    
    def handle_logout(self):
        """处理退出登录"""
        from PyQt5.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self,
            "确认退出",
            "确定要退出登录吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 清除token
            from utils.config import clear_token
            clear_token()
            
            # 清除API客户端的token
            self.api_client.set_token("")
            
            # 发送退出登录信号
            self.logout_requested.emit()
            
            # 关闭主窗口
            self.close()

