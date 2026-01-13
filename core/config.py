'''
config.py:专门读取和管配置文件的。
 1.从`config.yaml`读取配置
 2.把配置变成Python能用的对象
 3.方便其他地方使用配置
'''

import os
import yaml
from typing import Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field

class Config(BaseSettings):
    """配置管理类"""

    # 环境配置
    env: str = "sit"
    base_url: str = ""
    gateway_url: str = ""

    # 请求配置
    timeout: int = 30
    retry_times: int = 3

    # Headers
    headers: Dict[str, str] = {}
    dynamic_headers: list = []

    # Cookies
    cookies: Dict[str, str] = {}

    # API路径
    api_paths: Dict[str, str] = {}

    # Token管理
    token_file: str = "resources/tokens.txt"

    class Config:
        env_file = ".env"

    @classmethod
    def from_yaml(cls, config_path: str = "config/config.yaml"):
        """从YAML文件加载配置"""
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)

        # 加载环境配置
        env_config = config_data['environments'][cls().env]

        # 加载headers
        headers = config_data['headers']['default'].copy()

        # 合并配置
        return cls(
            env=cls().env,
            base_url=env_config['base_url'],
            gateway_url=env_config['gateway_url'],
            timeout=env_config['timeout'],
            retry_times=env_config['retry_times'],
            headers=headers,
            dynamic_headers=config_data['headers']['dynamic'],
            cookies={},
            api_paths=config_data['api_paths'],
            token_file=config_data['token_file']
        )


# 全局配置实例
config = Config.from_yaml()