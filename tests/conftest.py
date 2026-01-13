'''
pytest专的配置 / 固件（fixture）共享文件
「把多个测试文件共用的配置、前置 / 后置操作、夹具集中管理」
不用在每个测试文件里重复写代码
'''

import pytest
import sys
import os
import traceback
import json
import requests
from datetime import  datetime

current_file = os.path.abspath(__file__)  # tests/conftest.py 的绝对路径
project_root = os.path.dirname(os.path.dirname(current_file))  # 上两级目录

#   确保项目根目录在 Python 路径中
if project_root not in sys.path:
    sys.path.insert(0, project_root)

api_dir = os.path.join(project_root, 'api')
collar_service_path = os.path.join(api_dir, 'collar_service.py')

if os.path.exists(api_dir):
    print(f"[DEBUG] api目录内容: {os.listdir(api_dir)}")

#   导入必要模组
try:
    from core.client import api_client
    from utils.Send_Repoer_To_FeiShu import send_test_report
    print(f"[DEBUG] 成功导入 api_client与utils")
except ImportError as e:
    print(f"[DEBUG] 导入失败 api_client 失败: {e}")
    traceback.print_exc()

try:
    from api.collar_service import collar_service
    print(f"[DEBUG] 成功导入 collar_service")
except ImportError as e:
    print(f"[DEBUG] 导入失败 collar_service 失败: {e}")
    traceback.print_exc()

try:
    from utils.token_manager import token_manager
    print(f"[DEBUG] 成功导入 token_manager")
except ImportError as e:
    print(f"[DEBUG] 导入失败 token_manager 失败: {e}")
    traceback.print_exc()

print(f"[DEBUG] 所有导入完成，开始定义fixture")

#   testcase FixTrue
@pytest.fixture(scope="session")
def client():
    """加载client里边的api_client对象，重写了post get delete put方法"""
    print("[DEBUG] 客户端 fixture 被调用")
    return api_client

@pytest.fixture(scope="session")
def service():
    """加载领用接口封装的对象"""
    print("[DEBUG] 领用 fixture 被调用")
    return collar_service

@pytest.fixture(scope="session")
def token():
    """获取token"""
    print("[DEBUG] Token fixture 被调用")
    token_str = token_manager.get_token()
    if not token_str:
        print("[DEBUG] 没有找到token，跳过测试")
        pytest.skip("未找到有效的token...测试终止")
    print(f"[DEBUG] 获取到token: {token_str[:20]}...")
    return token_str

@pytest.fixture(scope="function")
def default_query_params():
    """默认查询参数fixture"""
    print("[DEBUG] 默认参数 fixture 被调用")
    return {
        "pageSize": 100,
        "start": 1,
        "conditions": [
            {"field": "]crtDate", "value": datetime.now().strftime("%Y-%m-%d 00:00:00")},
            {"field": "[crtDate", "value": datetime.now().strftime("%Y-%m-%d 23:59:59")}
        ]
    }

@pytest.fixture(scope="function")
def query_schema():
    """查询响应的JSON Schema验证"""
    print("[DEBUG] 查询相应的JsON fixture 被调用")
    return {
        "type": "object",
        "required": ["success", "code", "message", "data"],
        "properties": {
            "success": {"type": "boolean"},
            "code": {"type": "string"},
            "message": {"type": "string"},
            "data": {
                "type": "object",
                "required": ["total", "list"],
                "properties": {
                    "total": {"type": "integer"},
                    "list": {"type": "array"}
                }
            }
        }
    }

def pytest_sessionfinish(session):
    """pytest钩子方法：测试结束时调用，发送报告到飞书
    Arg:
        session:当前测试执行的会话
    """
    print("测试执行完成，正在处理报告...")
    if session.testscollected and session.testscollected > 0:
        send_test_report()
    else:
        print("没有收集到测试用例，跳过报告发送")
    print("=" * 60)

print("[DEBUG] 前置检查 conftest.py 加载完成，测试开始！")