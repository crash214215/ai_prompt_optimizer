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
    
    try:
        # 创建API客户端
        server_url = get_server_url()
        api_client = APIClient(server_url)
        
        # 定义显示登录窗口的函数（需要在前面定义，以便被回调使用）
        def show_login_window():
            """显示登录窗口"""
            login_window = LoginWindow(api_client)
            
            def on_login_success(token):
                """登录成功回调"""
                try:
                    set_token(token)
                    login_window.close()
                    show_main_window()
                except Exception as e:
                    from PyQt5.QtWidgets import QMessageBox
                    QMessageBox.critical(
                        login_window, 
                        "错误", 
                        f"打开主窗口失败: {str(e)}\n\n请重试登录"
                    )
            
            login_window.login_success.connect(on_login_success)
            login_window.show()
        
        # 定义显示主窗口的函数
        def show_main_window():
            """显示主窗口"""
            window = MainWindow(api_client)
            
            # 处理退出登录信号
            def on_logout():
                """退出登录后显示登录窗口"""
                window.close()
                show_login_window()
            
            window.logout_requested.connect(on_logout)
            window.show()
        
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
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.critical(
            None,
            "启动失败",
            f"应用程序启动失败：\n{str(e)}\n\n请检查配置和网络连接"
        )
        sys.exit(1)

if __name__ == "__main__":
    main()

