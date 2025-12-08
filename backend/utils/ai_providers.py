from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

import requests

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


# 统一的系统提示词
SYSTEM_PROMPT = """你是一个专业的提示词优化专家。你的任务是将用户输入的模糊需求转化为结构化的、高质量的提示词。

要求：
1. 保持用户原始意图
2. 添加必要的上下文和约束条件
3. 使用清晰的结构和格式
4. 确保提示词具体、可执行
5. 如果提供了模板，请按照模板格式填充内容

返回优化后的提示词，不要添加额外的解释。"""


def build_user_prompt(input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
    """构建用户提示词，使用模板描述与结构"""
    if template_content:
        # 兼容字符串形式的模板内容（直接作为结构描述）
        if isinstance(template_content, str):
            structure = template_content
            desc = ""
        else:
            desc = template_content.get("description", "") if isinstance(template_content, dict) else ""
            structure = template_content.get("structure") if isinstance(template_content, dict) else None

        parts = []
        if desc:
            parts.append(f"模板描述：\n{desc}")
        if structure:
            parts.append(f"模板结构：\n{structure}")
        parts.append(f"用户需求：\n{input_text}")
        parts.append("请根据模板描述与结构，输出结构化、可执行的提示词。")
        return "\n\n".join(parts)

    return f"""用户需求：
{input_text}

请优化这个需求，生成结构化的提示词。"""


class ModelProvider(ABC):
    """AI模型提供者抽象基类"""
    
    @abstractmethod
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        """优化提示词"""
        pass

class OpenAIProvider(ModelProvider):
    """OpenAI模型提供者"""
    
    def __init__(self, api_key: str, model_name: str = "gpt-3.5-turbo"):
        self.client = OpenAI(api_key=api_key)
        self.model_name = model_name
    
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        """使用OpenAI优化提示词"""
        user_prompt = build_user_prompt(input_text, template_content)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"OpenAI API调用失败: {str(e)}")

class BaiduWenxinProvider(ModelProvider):
    """百度文心一言模型提供者"""
    
    def __init__(self, api_key: str, model_name: str = "ernie-bot-turbo", secret_key: str = ""):
        self.api_key = api_key
        self.secret_key = secret_key
        self.model_name = model_name
        self.access_token = None
        self._get_access_token()
    
    def _get_access_token(self):
        """获取访问令牌"""
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.secret_key
        }
        response = requests.post(url, params=params)
        if response.status_code == 200:
            self.access_token = response.json().get("access_token")
        else:
            raise Exception(f"获取百度访问令牌失败: {response.text}")
    
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        """使用文心一言优化提示词"""
        user_prompt = build_user_prompt(input_text, template_content)
        
        url = f"https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/{self.model_name}?access_token={self.access_token}"
        payload = {
            "messages": [
                {"role": "user", "content": f"{SYSTEM_PROMPT}\n\n{user_prompt}"}
            ],
            "temperature": 0.7,
            "max_output_tokens": 1000
        }
        
        try:
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                result = response.json()
                return result.get("result", "").strip()
            else:
                raise Exception(f"文心一言API调用失败: {response.text}")
        except Exception as e:
            raise Exception(f"文心一言API调用失败: {str(e)}")


class AlibabaQwenProvider(ModelProvider):
    """阿里通义千问模型提供者"""
    
    def __init__(self, api_key: str, model_name: str = "qwen-turbo"):
        self.api_key = api_key
        self.model_name = model_name
        self.base_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        """使用通义千问优化提示词"""
        user_prompt = build_user_prompt(input_text, template_content)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "input": {
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ]
            },
            "parameters": {
                "temperature": 0.7,
                "max_tokens": 1000
            }
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                if "output" in result:
                    return result.get("output", {}).get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                else:
                    return result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            else:
                error_msg = response.text
                try:
                    error_data = response.json()
                    error_msg = error_data.get("message", error_msg)
                except:
                    pass
                raise Exception(f"通义千问API调用失败: {error_msg}")
        except requests.exceptions.Timeout:
            raise Exception("通义千问API请求超时，请稍后重试")
        except Exception as e:
            raise Exception(f"通义千问API调用失败: {str(e)}")


class ZhipuAIProvider(ModelProvider):
    """智谱AI模型提供者"""
    
    def __init__(self, api_key: str, model_name: str = "glm-4"):
        self.api_key = api_key
        self.model_name = model_name
        self.base_url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        """使用智谱AI优化提示词"""
        user_prompt = build_user_prompt(input_text, template_content)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            else:
                error_msg = response.text
                try:
                    error_data = response.json()
                    error_msg = error_data.get("error", {}).get("message", error_msg)
                except:
                    pass
                raise Exception(f"智谱AI API调用失败: {error_msg}")
        except requests.exceptions.Timeout:
            raise Exception("智谱AI API请求超时，请稍后重试")
        except Exception as e:
            raise Exception(f"智谱AI API调用失败: {str(e)}")


class DoubaoProvider(ModelProvider):
    """字节跳动豆包模型提供者"""
    
    def __init__(self, api_key: str, model_name: str = "doubao-pro-4k"):
        self.api_key = api_key
        self.model_name = model_name
        self.base_url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
    
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        """使用豆包优化提示词"""
        user_prompt = build_user_prompt(input_text, template_content)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            else:
                error_msg = response.text
                try:
                    error_data = response.json()
                    error_msg = error_data.get("error", {}).get("message", error_msg)
                except:
                    pass
                raise Exception(f"豆包API调用失败: {error_msg}")
        except requests.exceptions.Timeout:
            raise Exception("豆包API请求超时，请稍后重试")
        except Exception as e:
            raise Exception(f"豆包API调用失败: {str(e)}")


class KimiProvider(ModelProvider):
    """月之暗面Kimi模型提供者"""
    
    def __init__(self, api_key: str, model_name: str = "moonshot-v1-8k"):
        self.api_key = api_key
        self.model_name = model_name
        self.base_url = "https://api.moonshot.cn/v1/chat/completions"
    
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        """使用Kimi优化提示词"""
        user_prompt = build_user_prompt(input_text, template_content)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            else:
                error_msg = response.text
                try:
                    error_data = response.json()
                    error_msg = error_data.get("error", {}).get("message", error_msg)
                except:
                    pass
                raise Exception(f"Kimi API调用失败: {error_msg}")
        except requests.exceptions.Timeout:
            raise Exception("Kimi API请求超时，请稍后重试")
        except Exception as e:
            raise Exception(f"Kimi API调用失败: {str(e)}")


class DeepSeekProvider(ModelProvider):
    """DeepSeek模型提供者"""
    
    def __init__(self, api_key: str, model_name: str = "deepseek-chat"):
        self.api_key = api_key
        self.model_name = model_name
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
    
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        """使用DeepSeek优化提示词"""
        user_prompt = build_user_prompt(input_text, template_content)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            else:
                error_msg = response.text
                try:
                    error_data = response.json()
                    error_msg = error_data.get("error", {}).get("message", error_msg)
                except:
                    pass
                raise Exception(f"DeepSeek API调用失败: {error_msg}")
        except requests.exceptions.Timeout:
            raise Exception("DeepSeek API请求超时，请稍后重试")
        except Exception as e:
            raise Exception(f"DeepSeek API调用失败: {str(e)}")


def create_provider(provider_type: str, api_key: str, model_name: Optional[str] = None, **kwargs) -> ModelProvider:
    """创建模型提供者实例"""
    provider_lower = provider_type.lower()
    
    if provider_lower == "openai":
        if OpenAI is None:
            raise ValueError("OpenAI库未安装，请运行: pip install openai")
        model = model_name or "gpt-3.5-turbo"
        return OpenAIProvider(api_key=api_key, model_name=model)
    elif provider_lower == "baidu" or provider_lower == "wenxin":
        model = model_name or "ernie-bot-turbo"
        secret_key = kwargs.get("secret_key", "")
        if not secret_key:
            raise ValueError("百度文心一言需要提供 secret_key 参数")
        return BaiduWenxinProvider(api_key=api_key, model_name=model, secret_key=secret_key)
    elif provider_lower == "qwen" or provider_lower == "alibaba":
        model = model_name or "qwen-turbo"
        return AlibabaQwenProvider(api_key=api_key, model_name=model)
    elif provider_lower == "zhipu" or provider_lower == "glm":
        model = model_name or "glm-4"
        return ZhipuAIProvider(api_key=api_key, model_name=model)
    elif provider_lower == "doubao" or provider_lower == "volcengine":
        model = model_name or "doubao-pro-4k"
        return DoubaoProvider(api_key=api_key, model_name=model)
    elif provider_lower == "kimi" or provider_lower == "moonshot":
        model = model_name or "moonshot-v1-8k"
        return KimiProvider(api_key=api_key, model_name=model)
    elif provider_lower == "deepseek":
        model = model_name or "deepseek-chat"
        return DeepSeekProvider(api_key=api_key, model_name=model)
    else:
        raise ValueError(f"不支持的模型提供者: {provider_type}")

