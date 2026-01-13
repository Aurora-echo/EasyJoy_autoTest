import pytest
import allure
from typing import Dict, List
import json
from core.assertions import Assertions
from utils.token_manager import token_manager
from datetime import datetime

@allure.epic("领用申请管理")
@allure.feature("领用申请单")
class TestCollarApplyQuery:

    billId = ""

    @allure.story("查询领用申请单")
    @allure.title("查询当天领用申请单")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_query_collar_apply(self, service, default_query_params, query_schema):
        with allure.step("1、发送查询请求"):
            response = service.query_with_conditions(**default_query_params)

        with allure.step("2、验证响应状态码"):
            Assertions.assert_status_code(response,200)

        with allure.step("3、验证响应结构"):
            data = Assertions.assert_response_structure(response)

        with allure.step("4、验证请求成功"):
            Assertions.assert_success(response)

        # 记录测试数据
        allure.attach(
            json.dumps(data, ensure_ascii=False, indent=2),
            name="响应数据",
            attachment_type=allure.attachment_type.JSON
        )

    @allure.story("新建")
    @allure.title("新建领用申请")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_collar_apply(self, service):
        with allure.step("1、发送新建请求"):
            response = service.add_collar_apply()

        with allure.step("2、验证响应状态码"):
            Assertions.assert_status_code(response,200)

        with allure.step("3、验证响应结构"):
            data = Assertions.assert_response_structure(response)

        with allure.step("4、验证请求成功"):
            Assertions.assert_success(response)

        with allure.step("5、验证是否有对应备注的记录"):
            remake = "自动化测试新建" + datetime.now().strftime("%Y-%m-%d")
            bill_Id = self.get_billId(data,remake)
            assert bill_Id is not None, "未找到 remark=" + "自动化测试新建" + datetime.now().strftime("%Y-%m-%d") + "的记录"
            self.__class__.billId = bill_Id

            # 记录测试数据
        allure.attach(
            json.dumps(data, ensure_ascii=False, indent=2),
            name="响应数据",
            attachment_type=allure.attachment_type.JSON
        )

    def get_billId(self,response_data,remark):
        """从响应数据中根据remark提取billId"""
        data_list = response_data.get("data", [])
        for item in data_list:
            if item.get("remark") == remark:
                return item.get("billId")
        return None

    @allure.story("提交")
    @allure.title("提交领用申请到审批中心")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_submit_collar_approval(self,service):
        with allure.step("1、提交领用申请到审批中心"):
            if not self.__class__.billId:
                pytest.skip("billId未获取，跳过提交到审批中心的测试用例")
            response = service.submit_collar_approval(self.__class__.billId)

        with allure.step("2、验证响应状态码"):
            Assertions.assert_status_code(response, 200)

        with allure.step("3、验证响应结构"):
            data = Assertions.assert_response_structure(response)

        with allure.step("4、验证请求成功"):
            Assertions.assert_success(response)

        # 记录测试数据
        allure.attach(
            json.dumps(data, ensure_ascii=False, indent=2),
            name="响应数据",
            attachment_type=allure.attachment_type.JSON
        )
