from cryptography.fernet import Fernet
import os
import base64
from dotenv import load_dotenv

load_dotenv()

def get_encryption_key():
    """获取或生成加密密钥"""
    key = os.getenv("ENCRYPTION_KEY")
    if not key:
        # 如果没有配置，生成一个（仅用于开发）
        key = Fernet.generate_key().decode()
        print(f"警告: 未配置ENCRYPTION_KEY，使用临时密钥: {key}")
        print("请在生产环境中设置ENCRYPTION_KEY环境变量")
    else:
        # 确保密钥是32字节的base64编码
        if len(key) != 44:  # Fernet密钥是44字符的base64字符串
            # 如果不是标准格式，尝试生成
            key_bytes = key.encode()[:32]  # 取前32字节
            key = base64.urlsafe_b64encode(key_bytes).decode()
    return key.encode()

def encrypt_data(data: str) -> str:
    """加密数据"""
    if not data:
        return ""
    f = Fernet(get_encryption_key())
    return f.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
    """解密数据"""
    if not encrypted_data:
        return ""
    try:
        f = Fernet(get_encryption_key())
        return f.decrypt(encrypted_data.encode()).decode()
    except Exception as e:
        raise ValueError(f"解密失败: {str(e)}")

