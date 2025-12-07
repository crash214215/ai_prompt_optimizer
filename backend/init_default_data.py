"""
初始化默认数据脚本
创建默认模板和测试用户
"""
from app.database import SessionLocal
from app.models import Template, User
from app.auth import get_password_hash
import json

def init_default_data():
    db = SessionLocal()
    try:
        # 创建默认模板
        default_templates = [
            {
                "name": "前端组件开发",
                "category": "前端开发",
                "description": "用于生成前端组件开发的提示词",
                "content": {
                    "structure": "组件名称、功能描述、技术要求、样式要求、交互要求",
                    "example": "创建一个登录组件，包含用户名和密码输入框，支持表单验证"
                },
                "is_public": True
            },
            {
                "name": "后端API设计",
                "category": "后端开发",
                "description": "用于生成后端API设计的提示词",
                "content": {
                    "structure": "API功能、请求方法、请求参数、响应格式、错误处理",
                    "example": "设计一个用户注册API，包含邮箱验证和密码加密"
                },
                "is_public": True
            },
            {
                "name": "数据分析",
                "category": "数据分析",
                "description": "用于生成数据分析任务的提示词",
                "content": {
                    "structure": "数据源、分析目标、分析方法、输出格式",
                    "example": "分析销售数据，找出月度趋势和异常值"
                },
                "is_public": True
            },
            {
                "name": "内容创作",
                "category": "内容创作",
                "description": "用于生成内容创作的提示词",
                "content": {
                    "structure": "主题、目标受众、内容类型、风格要求、字数要求",
                    "example": "写一篇关于AI技术的科普文章，面向普通读者，1000字左右"
                },
                "is_public": True
            },
            {
                "name": "代码优化",
                "category": "代码优化",
                "description": "用于生成代码优化的提示词",
                "content": {
                    "structure": "代码类型、优化目标、性能要求、代码规范",
                    "example": "优化Python数据处理代码，提高执行效率，遵循PEP8规范"
                },
                "is_public": True
            }
        ]
        
        for template_data in default_templates:
            existing = db.query(Template).filter(Template.name == template_data["name"]).first()
            if not existing:
                template = Template(
                    name=template_data["name"],
                    category=template_data["category"],
                    description=template_data["description"],
                    content=template_data["content"],
                    is_public=template_data["is_public"],
                    created_by=None  # 系统模板
                )
                db.add(template)
                print(f"创建模板: {template_data['name']}")
        
        # 创建测试用户（如果不存在）
        test_user = db.query(User).filter(User.username == "test").first()
        if not test_user:
            test_user = User(
                username="test",
                email="test@example.com",
                password_hash=get_password_hash("test123"),
                role="user"  # 普通用户
            )
            db.add(test_user)
            print("创建测试用户: test/test123")
        
        # 创建管理员用户（如果不存在）
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            from app.models import UserRole
            admin_user = User(
                username="admin",
                email="admin@example.com",
                password_hash=get_password_hash("admin123"),
                role=UserRole.admin
            )
            db.add(admin_user)
            print("创建管理员用户: admin/admin123")
        
        db.commit()
        print("默认数据初始化完成！")
    except Exception as e:
        db.rollback()
        print(f"初始化失败: {str(e)}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_default_data()

