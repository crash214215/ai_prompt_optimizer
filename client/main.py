import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from api.client import APIClient
from ui.login_window import LoginWindow
from ui.main_window import MainWindow
from utils.config import get_server_url, set_token, clear_token, get_token

def main():
    # 必须在创建 QApplication 之前设置高 DPI 缩放属性
    # 注意：在 PyQt5 5.14+ 中，这个属性可能已被弃用或默认启用
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    
    # 保存窗口引用，避免被垃圾回收
    main_window_ref = None
    login_window_ref = None
    
    try:
        # 创建API客户端
        server_url = get_server_url()
        api_client = APIClient(server_url)
        
        # 定义显示登录窗口的函数（需要在前面定义，以便被回调使用）
        def show_login_window():
            """显示登录窗口"""
            nonlocal login_window_ref
            login_window_ref = LoginWindow(api_client)
            
            def on_login_success(token):
                """登录成功回调"""
                nonlocal main_window_ref, login_window_ref
                # 保存登录窗口引用到局部变量，避免在异常处理中访问未赋值的变量
                current_login_window = login_window_ref
                try:
                    set_token(token)
                    api_client.set_token(token)  # 确保API客户端使用新token
                    if current_login_window:
                        current_login_window.close()
                    login_window_ref = None  # 释放登录窗口引用
                    show_main_window()
                except Exception as e:
                    import traceback
                    error_msg = f"打开主窗口失败: {str(e)}\n\n{traceback.format_exc()}"
                    from PyQt5.QtWidgets import QMessageBox
                    QMessageBox.critical(
                        current_login_window if current_login_window else None, 
                        "错误", 
                        error_msg
                    )
            
            login_window_ref.login_success.connect(on_login_success)
            login_window_ref.show()
        
        # 定义显示主窗口的函数
        def show_main_window():
            """显示主窗口"""
            nonlocal main_window_ref
            try:
                main_window_ref = MainWindow(api_client)
                
                # 处理退出登录信号
                def on_logout():
                    """退出登录后显示登录窗口"""
                    nonlocal main_window_ref
                    if main_window_ref:
                        main_window_ref.close()
                        main_window_ref = None  # 释放主窗口引用
                    show_login_window()
                
                main_window_ref.logout_requested.connect(on_logout)
                main_window_ref.show()
            except Exception as e:
                import traceback
                error_msg = f"创建主窗口失败: {str(e)}\n\n{traceback.format_exc()}"
                from PyQt5.QtWidgets import QMessageBox
                QMessageBox.critical(
                    None,
                    "错误",
                    error_msg
                )
                # 如果主窗口创建失败，返回登录窗口
                show_login_window()
        
        # 尝试使用保存的token
        saved_token = get_token()
        if saved_token:
            api_client.set_token(saved_token)
            try:
                # 验证token是否有效
                api_client.get_current_user()
                # Token有效，直接进入主窗口
                show_main_window()
                sys.exit(app.exec_())
            except Exception as e:
                # Token无效，清除并显示登录窗口
                print(f"Token验证失败: {e}")
                clear_token()
        
        # 显示登录窗口
        show_login_window()
        
        sys.exit(app.exec_())
    except Exception as e:
        import traceback
        error_msg = f"应用程序启动失败：\n{str(e)}\n\n{traceback.format_exc()}"
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.critical(
            None,
            "启动失败",
            error_msg
        )
        sys.exit(1)

if __name__ == "__main__":
    main()

