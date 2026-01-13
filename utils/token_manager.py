import json
import time
from typing import Dict, Optional
from pathlib import Path


class TokenManager:
    """管理Token和获取Token"""

    def __init__(self, token_file: str):
        self.token_file = Path(token_file)
        self.tokens: Dict[str, str] = {}
        self._load_tokens()

    def _load_tokens(self):
        """从文件加载token"""
        if self.token_file.exists():
            try:
                with open(self.token_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        self.tokens = json.loads(content)
            except (json.JSONDecodeError, FileNotFoundError):
                self.tokens = {}

    def _save_tokens(self):
        """保存token到文件"""
        with open(self.token_file, 'w', encoding='utf-8') as f:
            json.dump(self.tokens, f, ensure_ascii=False, indent=2)

    def get_token(self, key: str = "default") -> Optional[str]:
        """获取token"""
        return self.tokens.get(key)

    def set_token(self, token: str, key: str = "default"):
        """设置token"""
        self.tokens[key] = token
        self._save_tokens()

    def remove_token(self, key: str = "default"):
        """删除token"""
        if key in self.tokens:
            del self.tokens[key]
            self._save_tokens()

    def get_dynamic_headers(self, config) -> Dict[str, str]:
        """生成动态headers"""
        headers = {}
        # 获取token
        token = self.get_token()
        if token:
            headers["token"] = token
        # 生成时间戳
        headers["timestamp"] = "str(int(time.time() * 1000))"
        # 其他动态header（根据实际需要设置）
        headers.update({
            "appId": "cmp7",
            "appName": "cmp7",
            "funcCode": "ACC_INV_STK_SUM",
            "currentLoginOrgCode": "46",
            "currentLoginOrgId": "46000001",
            "currentloginnodecode": "00010001"
        })
        return headers

    def get_cookies(self) -> Dict[str, str]:
        """获取cookies"""
        # 这里可以根据需要从文件或数据库中读取cookies
        cookies = self.tokens.get("cookies", {})
        return cookies


# 全局token管理器实例
token_manager = TokenManager("resources/tokens.txt")