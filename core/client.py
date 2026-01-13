'''
client.py：发送HTTP请求封装。
 1.封装了所有发请求的复杂操作
 2.自动添加token、headers、cookies
 3.支持重试（失败自动重试）
 4.记录请求和响应日志
'''
import json

import requests
from typing import Dict, Any, Optional
import time
from tenacity import retry, stop_after_attempt, wait_exponential
from .config import config
from utils.token_manager import token_manager
from .logger import setup_logger
import allure

logger = setup_logger(__name__)

class APIClient:
    """API客户端封装"""

    def __init__(self):
        self.session = requests.Session()
        self.base_url = config.gateway_url
        self.timeout = config.timeout

        #禁用SSL验证
        self.session.verify = False
        self.session_ssl = False

        # 设置默认headers
        self.session.headers.update(config.headers)

        # 设置cookies
        cookies = token_manager.get_cookies()
        for key, value in cookies.items():
            self.session.cookies.set(key, value)

    def _prepare_headers(self, extra_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """准备请求头"""
        headers = {}

        # 添加动态headers
        dynamic_headers = token_manager.get_dynamic_headers(config)
        headers.update(dynamic_headers)

        # 添加额外headers
        if extra_headers:
            headers.update(extra_headers)

        return headers

    @retry(
        stop=stop_after_attempt(config.retry_times),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    def request(self, method: str, endpoint: str, **kwargs):
        """发送请求"""
        url = f"{self.base_url}{endpoint}"

        # 准备headers
        headers = self._prepare_headers(kwargs.get('headers'))
        kwargs['headers'] = headers

        # 设置超时
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout

        # 记录请求信息
        logger.info(f"发送请求: {method} {url}")
        logger.debug(f"请求头: {headers}")
        if 'json' in kwargs:
            logger.debug(f"请求体: {kwargs['json']}")

        try:
            response = self.session.request(method, url, **kwargs)

            # 记录响应信息
            logger.info(f"响应状态码: {response.status_code}")
            logger.debug(f"响应头: {dict(response.headers)}")
            logger.debug(f"响应体: {response.text}")

            return response

        except requests.exceptions.RequestException as e:
            logger.error(f"请求失败: {str(e)}")
            raise

    def post(self, endpoint: str, **kwargs):
        """POST请求"""

        # 提取不同的参数
        params = kwargs.get('params', {})
        data = kwargs.get('data', {})
        json_data = kwargs.get('json', {})
        headers = kwargs.get('headers', {})

        # 记录完整的请求信息
        request_info = {
            "url": f"{self.base_url}{endpoint}",
            "method": "POST",
            "params": params,
            "data": data,
            "json": json_data,
            "headers": headers
        }

        allure.attach(
            json.dumps(request_info, ensure_ascii=False, indent=2),
            name="请求信息",
            attachment_type=allure.attachment_type.JSON
        )

        return self.request("POST", endpoint, **kwargs)

    def get(self, endpoint: str, **kwargs):
        """GET请求"""
        return self.request("GET", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs):
        """PUT请求"""
        return self.request("PUT", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs):
        """DELETE请求"""
        return self.request("DELETE", endpoint, **kwargs)

# 全局客户端实例
api_client = APIClient()