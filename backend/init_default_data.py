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
                "name": "后端API设计",
                "category": "后端开发",
                "description": "设计健壮的 REST/HTTP API",
                "content": "业务背景、资源定义、端点和动词、请求参数校验、响应结构、鉴权与权限、错误码与错误信息、幂等性与重试、性能和分页、示例请求响应",
                "is_public": True
            },
            {
                "name": "数据库建模与DDL",
                "category": "后端开发",
                "description": "为业务场景设计数据库模型与建表语句",
                "content": "业务实体及关系、字段清单（类型/约束/默认值）、主键与唯一键、索引与分区、外键与级联策略、时间与审计字段、示例DDL、容量与扩展考虑",
                "is_public": True
            },
            {
                "name": "前端组件与交互",
                "category": "前端开发",
                "description": "设计可复用的前端组件及交互细节",
                "content": "组件职责与使用场景、输入属性与类型、输出事件、状态管理、交互流程与边界情况、无障碍与键盘交互、样式与主题、性能与懒加载、测试要点",
                "is_public": True
            },
            {
                "name": "单元测试与用例设计",
                "category": "测试与质量",
                "description": "为代码模块生成高覆盖的单元测试与用例说明",
                "content": "被测功能与依赖、前置条件与输入组合、正常/异常/边界用例、Mock/Stub 策略、断言点、覆盖率目标、示例测试代码结构",
                "is_public": True
            },
            {
                "name": "性能优化与调优计划",
                "category": "性能优化",
                "description": "为现有系统制定性能优化方案",
                "content": "当前瓶颈描述、指标目标、热点路径与数据量、优化策略（缓存/并发/批处理/索引/异步）、风险与回退、验证方案与基准测试设计、度量与监控",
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

