"""
assertions.py：检查返回结果。
    1.检查返回的状态码对不对（比如200表示成功）
    2.检查返回的数据格式对不对
    3.检查响应时间快不快
    4.检查数据空不空
"""

import jsonschema
import time
from typing import Dict, Any, List, Optional, Union

"""断言增强库"""
class Assertions:

    @staticmethod
    def assert_status_code(response, expected_status: Union[int, List[int]] = 200):
        """断言状态码
        Args:
            response: requests.Response对象，响应的内容
            expected_status: 期望的状态码，可以是单个值或列表
        """
        actual_status = response.status_code

        if isinstance(expected_status, list):
            assert actual_status in expected_status, \
                f"期望状态码 {expected_status}，实际状态码 {actual_status}"
        else:
            assert actual_status == expected_status, \
                f"期望状态码 {expected_status}，实际状态码 {actual_status}"

    @staticmethod
    def assert_response_structure(response, check_data_structure: bool = True) :
        """断言响应结构
        Args:
            response: requests.Response对象
            check_data_structure: 是否检查data字段结构
        Responce:
            date:响应的数据
        """
        data = response.json()

        # 检查接口必须字段，判断接口返回的是否含有对应字段，以及对应字段的值是否正确
        required_fields = ["code", "msg", "data"]
        for field in required_fields:
            assert field in data, f"响应缺少必需字段: {field}"

        # 检查code是否为0（表示成功）
        assert data["code"] == 0, f"code值为: {data['code']}, 消息: {data.get('msg', '未知错误')} \n响应数据：{data}"

        # 检查msg是否为"Ok"或包含成功信息
        assert data["msg"].lower() == "ok" or "成功" or "数据更新成功" in data["msg"], f"msg返回异常: {data['msg']} \n响应数据：{data}"

        # 如果有count字段，检查是否为非负整数
        if "count" in data:
            assert isinstance(data["count"], (int, float)), f"count字段类型错误: {type(data['count'])} \n响应数据：{data}"
            assert data["count"] >= 0, f"count值为负数: {data['count']} \n响应数据：{data}"

        # 检查data字段类型
        if check_data_structure:
            if data["data"] is not None:
                assert isinstance(data["data"], (list, dict)), f"data字段类型应为list或dict，实际为: {type(data['data'])} \n响应数据：{data}"
        return data

    @staticmethod
    def assert_success(response):
        """对相应内容断言，判断code和msg是否为0和ok
        Args:
            response：相应的内容
        """
        data = response.json()

        # 检查状态码
        assert response.status_code == 200, f"HTTP状态码异常: {response.status_code} \n响应数据：{data}"

        # 检查业务码
        assert data["code"] == 0, f"业务错误码: {data['code']} \n响应数据：{data}"

        # 检查消息
        assert data["msg"].lower() == "ok" or "成功" in data["msg"], \
            f"业务消息异常: {data['msg']} \n响应数据：{data}"

    @staticmethod
    def assert_json_schema(response, schema: Dict[str, Any]):
        """验证JSON Schema"""
        jsonschema.validate(response.json(), schema)

    @staticmethod
    def assert_response_time(response, max_time: int = 3000):
        """断言响应时间（单位：毫秒）"""
        elapsed_ms = response.elapsed.total_seconds() * 1000
        assert elapsed_ms < max_time, \
            f"响应时间过长: {elapsed_ms:.2f}ms (最大允许: {max_time}ms)"
        return elapsed_ms

    @staticmethod
    def assert_data_not_empty(response, data_path: str = "data"):
        """断言数据不为空

        Args:
            response: requests.Response对象
            data_path: 数据路径，支持嵌套如 "data.list"
        """
        data = response.json()

        # 支持嵌套路径
        paths = data_path.split(".")
        target = data

        for path in paths:
            if isinstance(target, dict) and path in target:
                target = target[path]
            else:
                raise AssertionError(f"路径 '{data_path}' 不存在于响应中")

        # 检查数据是否为空
        if target is None:
            raise AssertionError(f"数据为空: {data_path}")

        if isinstance(target, list):
            assert len(target) > 0, f"数据列表为空: {data_path}"
            return len(target)
        elif isinstance(target, dict):
            assert bool(target), f"数据字典为空: {data_path}"
            return len(target)
        elif isinstance(target, (str, int, float)):
            assert target != "", f"数据为空字符串: {data_path}"
            return 1
        else:
            assert target is not None, f"数据为空: {data_path}"
            return 1

    @staticmethod
    def assert_list_length(response, expected_length: int, data_path: str = "data"):
        """断言列表长度
        Args:
            response: requests.Response对象
            expected_length: 期望的长度
            data_path: 列表所在的路径
        """
        data = response.json()

        # 获取列表
        paths = data_path.split(".")
        target = data
        for path in paths:
            target = target[path]

        assert isinstance(target, list), f"路径 '{data_path}' 不是列表类型"
        actual_length = len(target)

        if isinstance(expected_length, tuple):
            # 期望范围，如 (1, 10) 表示1到10之间
            assert expected_length[0] <= actual_length <= expected_length[1], \
                f"列表长度不在范围内: {actual_length} not in {expected_length}"
        else:
            # 精确长度
            assert actual_length == expected_length, \
                f"列表长度不匹配: 期望 {expected_length}，实际 {actual_length}"

    @staticmethod
    def assert_data_type(response, data_path: str, expected_type: type):
        """断言数据类型
        Args:
            response: requests.Response对象
            data_path: 数据路径，如 "data.0.pluName"
            expected_type: 期望的数据类型
        """
        data = response.json()

        # 获取数据
        paths = data_path.split(".")
        target = data
        for path in paths:
            if path.isdigit():  # 如果是数字，表示列表索引
                target = target[int(path)]
            else:
                target = target[path]

        assert isinstance(target, expected_type), \
            f"数据类型不匹配: 期望 {expected_type}，实际 {type(target)}，值: {target}"

    @staticmethod
    def assert_field_exists(response, field_path: str):
        """断言字段存在

        Args:
            response: requests.Response对象
            field_path: 字段路径，如 "data.0.pluName"
        """
        data = response.json()

        paths = field_path.split(".")
        target = data

        for i, path in enumerate(paths):
            if isinstance(target, dict):
                assert path in target, f"字段不存在: {'.'.join(paths[:i+1])}"
                target = target[path]
            elif isinstance(target, list) and path.isdigit():
                index = int(path)
                assert 0 <= index < len(target), f"列表索引越界: {index}"
                target = target[index]
            else:
                raise AssertionError(f"无法访问路径: {field_path}")

    @staticmethod
    def assert_field_value(response, field_path: str, expected_value: Any):
        """断言字段值

        Args:
            response: requests.Response对象
            field_path: 字段路径
            expected_value: 期望的值
        """
        data = response.json()

        paths = field_path.split(".")
        target = data

        for path in paths:
            if path.isdigit():
                target = target[int(path)]
            else:
                target = target[path]

        assert target == expected_value, \
            f"字段值不匹配: 期望 {expected_value}，实际 {target}"

    @staticmethod
    def assert_count_matches(response):
        """断言count字段与data列表长度匹配

        只有当data是列表时才检查
        """
        data = response.json()

        if "count" in data and isinstance(data["data"], list):
            actual_count = len(data["data"])
            expected_count = data["count"]

            # 如果是分页查询，data长度可能小于count
            # 这里可以检查data长度是否不超过count
            assert actual_count <= expected_count, \
                f"数据长度超过count: {actual_count} > {expected_count}"

            # 如果不是分页，可以检查是否完全相等
            # 这取决于具体业务逻辑
            return actual_count == expected_count

        return True

    @staticmethod
    def assert_no_error_popup(response):
        """断言没有错误弹窗（popUp为null或空）"""
        data = response.json()

        if "popUp" in data:
            popup = data["popUp"]
            assert popup is None or popup == "", f"存在错误弹窗: {popup}"

# 为了方便使用，创建一些常用的断言组合
class CommonAssertions:
    """常用断言组合"""

    @staticmethod
    def assert_api_success(response, check_data: bool = True):
        """完整API成功断言"""
        # 检查HTTP状态码
        Assertions.assert_status_code(response, 200)

        # 检查响应时间
        Assertions.assert_response_time(response)

        # 检查响应结构
        data = Assertions.assert_response_structure(response)

        # 检查业务成功
        Assertions.assert_success(response)

        # 检查没有错误弹窗
        Assertions.assert_no_error_popup(response)

        # 检查数据不为空（如果需要）
        if check_data and data["data"] is not None:
            if isinstance(data["data"], list):
                Assertions.assert_data_not_empty(response, "data")
            elif isinstance(data["data"], dict):
                Assertions.assert_data_not_empty(response, "data")

        return data

    @staticmethod
    def assert_list_api_success(response, min_count: int = 1):
        """列表API成功断言"""
        data = CommonAssertions.assert_api_success(response, check_data=True)

        # 确保data是列表
        assert isinstance(data["data"], list), "data字段应该是列表"

        # 检查列表长度
        assert len(data["data"]) >= min_count, f"数据列表长度不足: {len(data['data'])} < {min_count}"

        # 检查count是否匹配
        if "count" in data:
            assert data["count"] >= len(data["data"]), \
                f"count值小于实际数据长度: {data['count']} < {len(data['data'])}"

        return data

    @staticmethod
    def assert_detail_api_success(response):
        """详情API成功断言"""
        data = CommonAssertions.assert_api_success(response, check_data=True)

        # 确保data是字典
        assert isinstance(data["data"], dict), "data字段应该是字典"

        # 检查字典不为空
        assert bool(data["data"]), "详情数据为空"

        return data