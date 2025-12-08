import json
import os
from pathlib import Path

CONFIG_DIR = Path.home() / ".prompt_optimizer"
CONFIG_FILE = CONFIG_DIR / "config.json"

def ensure_config_dir():
    """确保配置目录存在"""
    CONFIG_DIR.mkdir(exist_ok=True)

def load_config() -> dict:
    """加载配置"""
    ensure_config_dir()
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_config(config: dict):
    """保存配置"""
    ensure_config_dir()
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

def get_server_url() -> str:
    """获取服务器URL"""
    config = load_config()
    return config.get("server_url", "http://111.231.25.213:8000")

def set_server_url(url: str):
    """设置服务器URL"""
    config = load_config()
    config["server_url"] = url
    save_config(config)

def get_token() -> str:
    """获取保存的token"""
    config = load_config()
    return config.get("token", "")

def set_token(token: str):
    """保存token"""
    config = load_config()
    config["token"] = token
    save_config(config)

def clear_token():
    """清除token"""
    config = load_config()
    config.pop("token", None)
    save_config(config)

