from typing import Optional, Dict, Any, List

import requests


class APIClient:
    """API客户端"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.token: Optional[str] = None
    
    def set_token(self, token: str):
        """设置认证token"""
        self.token = token
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """发送HTTP请求"""
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        headers.update(kwargs.pop("headers", {}))
        
        try:
            response = requests.request(method, url, headers=headers, **kwargs)
            return response
        except requests.exceptions.ConnectionError:
            raise Exception("无法连接到服务器，请检查服务器是否运行")
        except requests.exceptions.Timeout:
            raise Exception("请求超时，请稍后重试")
        except Exception as e:
            raise Exception(f"请求失败: {str(e)}")
    
    # 认证相关
    def register(self, username: str, email: str, password: str) -> Dict[str, Any]:
        """用户注册"""
        response = self._request(
            "POST",
            "/api/auth/register",
            json={"username": username, "email": email, "password": password}
        )
        if response.status_code == 201:
            return response.json()
        else:
            error = response.json().get("detail", "注册失败")
            raise Exception(error)
    
    def login(self, username: str, password: str) -> str:
        """用户登录，返回token"""
        form_data = {
            "username": username,
            "password": password
        }
        try:
            response = self._request(
                "POST",
                "/api/auth/login",
                data=form_data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("access_token")
                if not self.token:
                    raise Exception("服务器返回的数据格式错误：缺少 access_token")
                return self.token
            else:
                # 尝试解析错误信息
                try:
                    error_data = response.json()
                    error = error_data.get("detail", f"登录失败 (状态码: {response.status_code})")
                except:
                    error = f"登录失败 (状态码: {response.status_code})"
                raise Exception(error)
        except Exception as e:
            # 重新抛出异常，让调用者处理
            raise
    
    def get_current_user(self) -> Dict[str, Any]:
        """获取当前用户信息"""
        response = self._request("GET", "/api/auth/me")
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception("获取用户信息失败")
    
    def is_admin(self) -> bool:
        """检查当前用户是否是管理员"""
        try:
            user = self.get_current_user()
            return user.get("role") == "admin"
        except:
            return False
    
    # 优化相关
    def optimize(self, input_text: str, template_id: Optional[int] = None, 
                 model_config_id: Optional[int] = None) -> Dict[str, Any]:
        """优化提示词"""
        response = self._request(
            "POST",
            "/api/optimize",
            json={
                "input_text": input_text,
                "template_id": template_id,
                "model_config_id": model_config_id
            }
        )
        if response.status_code == 200:
            return response.json()
        else:
            error = response.json().get("detail", "优化失败")
            raise Exception(error)
    
    # 模板相关
    def get_templates(self, category: Optional[str] = None, 
                     public_only: bool = False) -> List[Dict[str, Any]]:
        """获取模板列表"""
        params = {}
        if category:
            params["category"] = category
        if public_only:
            params["public_only"] = "true"
        
        response = self._request("GET", "/api/templates", params=params)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception("获取模板列表失败")
    
    def get_template(self, template_id: int) -> Dict[str, Any]:
        """获取单个模板"""
        response = self._request("GET", f"/api/templates/{template_id}")
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception("获取模板失败")

    def create_template(self, template_data: Dict[str, Any]) -> Dict[str, Any]:
        """创建模板"""
        response = self._request("POST", "/api/templates", json=template_data)
        if response.status_code == 201:
            return response.json()
        else:
            error = response.json().get("detail", "创建模板失败")
            raise Exception(error)

    def update_template(self, template_id: int, template_data: Dict[str, Any]) -> Dict[str, Any]:
        """更新模板（仅创建者）"""
        response = self._request("PUT", f"/api/templates/{template_id}", json=template_data)
        if response.status_code == 200:
            return response.json()
        else:
            error = response.json().get("detail", "更新模板失败")
            raise Exception(error)

    def delete_template(self, template_id: int):
        """删除模板（仅创建者）"""
        response = self._request("DELETE", f"/api/templates/{template_id}")
        if response.status_code == 204:
            return True
        else:
            error = response.json().get("detail", "删除模板失败")
            raise Exception(error)
    
    # 历史记录相关
    def get_histories(self, page: int = 1, page_size: int = 20, 
                     tags: Optional[str] = None) -> Dict[str, Any]:
        """获取历史记录列表"""
        params = {"page": page, "page_size": page_size}
        if tags:
            params["tags"] = tags
        
        response = self._request("GET", "/api/history", params=params)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception("获取历史记录失败")
    
    def get_history(self, history_id: int) -> Dict[str, Any]:
        """获取单个历史记录"""
        response = self._request("GET", f"/api/history/{history_id}")
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception("获取历史记录失败")
    
    # 配置相关
    def get_model_configs(self) -> List[Dict[str, Any]]:
        """获取模型配置列表"""
        response = self._request("GET", "/api/config/models")
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception("获取模型配置失败")
    
    def create_model_config(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """创建模型配置（仅管理员）"""
        # 处理secret_key，如果存在则添加到parameters
        request_data = config_data.copy()
        if "parameters" in request_data and "secret_key" in request_data["parameters"]:
            # secret_key已经在parameters中，直接使用
            pass
        elif "secret_key" in request_data:
            # 将secret_key移到parameters中
            if "parameters" not in request_data:
                request_data["parameters"] = {}
            request_data["parameters"]["secret_key"] = request_data.pop("secret_key")
        
        response = self._request(
            "POST",
            "/api/config/models",
            json=request_data
        )
        if response.status_code == 201:
            return response.json()
        else:
            error = response.json().get("detail", "创建配置失败")
            raise Exception(error)
    
    def update_model_config(self, config_id: int, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """更新模型配置（仅管理员）"""
        # 处理secret_key
        request_data = config_data.copy()
        if "parameters" in request_data and "secret_key" in request_data["parameters"]:
            pass
        elif "secret_key" in request_data:
            if "parameters" not in request_data:
                request_data["parameters"] = {}
            request_data["parameters"]["secret_key"] = request_data.pop("secret_key")
        
        response = self._request(
            "PUT",
            f"/api/config/models/{config_id}",
            json=request_data
        )
        if response.status_code == 200:
            return response.json()
        else:
            error = response.json().get("detail", "更新配置失败")
            raise Exception(error)
    
    def delete_model_config(self, config_id: int):
        """删除模型配置（仅管理员）"""
        response = self._request("DELETE", f"/api/config/models/{config_id}")
        if response.status_code == 204:
            return True
        else:
            error = response.json().get("detail", "删除配置失败")
            raise Exception(error)

