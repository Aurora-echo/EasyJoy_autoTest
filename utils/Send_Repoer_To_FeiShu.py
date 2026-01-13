#!/usr/bin/env python3
"""
发送测试报告到飞书
"""

import os
import requests
import json
from datetime import datetime


def send_test_report():
    """发送测试报告"""

    # 飞书webhook
    webhook_url = "https://open.feishu.cn/open-apis/bot/v2/hook/512b3f16-7b56-4cff-9ffa-e1c4e6e9f72d"

    # 报告文件路径
    report_path = r"D:\python_exma\EasyJoy_autoTest\reports\html\test_report.html"

    # 检查文件是否存在
    if not os.path.exists(report_path):
        print(f"报告文件不存在: {report_path}")

        # 检查目录
        report_dir = os.path.dirname(report_path)
        if os.path.exists(report_dir):
            print(f"目录存在，目录内容:")
            for file in os.listdir(report_dir):
                print(f"  - {file}")
        else:
            print(f"目录也不存在: {report_dir}")

        return False

    print(f"找到报告文件: {report_path}")
    print(f"文件大小: {os.path.getsize(report_path) / 1024:.1f} KB")

    # 创建飞书消息
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    message = {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"测试报告 - {timestamp}"
                },
                "template": "blue"
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": "自动化测试执行完成**\n\n测试报告已生成，请查收。"
                    }
                },
                {
                    "tag": "div",
                    "fields": [
                        {
                            "is_short": True,
                            "text": {
                                "tag": "lark_md",
                                "content": "报告文件**\ntest_report.html"
                            }
                        },
                        {
                            "is_short": True,
                            "text": {
                                "tag": "lark_md",
                                "content": f"文件大小**\n{os.path.getsize(report_path) / 1024:.1f} KB"
                            }
                        }
                    ]
                },
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"文件路径**\n`{report_path}`"
                    }
                },
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"生成时间**\n{timestamp}"
                    }
                }
            ]
        }
    }

    # 发送消息
    try:
        print("正在发送消息...")
        response = requests.post(
            webhook_url,
            headers={"Content-Type": "application/json"},
            json=message,
            timeout=10
        )

        print(f"响应状态码: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            if result.get("code") == 0:
                print(" 消息发送成功！")
                return True
            else:
                print(f" 飞书返回错误: {result}")
                return False
        else:
            print(f" 发送失败: {response.text}")
            return False

    except Exception as e:
        print(f" 发送失败: {e}")
        return False

