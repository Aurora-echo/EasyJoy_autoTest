"""
领用接口服务类：负责"领用申请"业务。
1.封装了查询领用申请的所有接口
2.提供简单的方法给测试用
3.处理复杂的请求参数组装
"""

from typing import Dict, Any, List
from core.client import api_client
from core.config import config
from datetime import datetime

class CollarApplyService:
    """领用申请服务接口封装"""

    def __init__(self):
        self.endpoint = config.api_paths["collar_apply_query"]


    def query_with_conditions(self,page_size: int = 100,start: int = 1,conditions: List[Dict[str, str]] = None,**kwargs) -> Dict[str, Any]:
        """
        带条件查询领用申请

        Args:
            page_size: 每页大小
            start: 起始页
            conditions: 查询条件列表
            **kwargs: 其他参数

        Returns:
            响应数据
        """
        # 默认条件
        default_conditions = [
            {"field": "%billNo", "value": ""},
            {"field": "=collarOrgId", "value": ""},
            {"field": "=outOrgCode", "value": ""},
            {"field": "%depCode", "value": ""},
            {"field": "=outWhCode", "value": ""},
            {"field": "=collarOrgCode", "value": ""},
            {"field": "%collarDepCode", "value": ""},
            {"field": "=collarType", "value": ""},
            {"field": "=outOrgId", "value": ""},
            {"field": "=outWhId", "value": ""},
            {"field": "=billStatus", "value": ""},
            {"field": "=dealStatus", "value": ""},
            {"field": "=pluCode", "value": ""},
            {"field": "]crtDate", "value": datetime.now().strftime("%Y-%m-%d 00:00:00")},
            {"field": "[crtDate", "value": datetime.now().strftime("%Y-%m-%d 23:59:59")},
            {"field": "=pluId", "value": ""}
        ]

        # 合并条件
        if conditions:
            # 更新默认条件
            for condition in conditions:
                for i, default_condition in enumerate(default_conditions):
                    if default_condition["field"] == condition["field"]:
                        default_conditions[i] = condition
                        break
                    else:
                        # 添加新条件
                        default_conditions.append(condition)

        params = {
            "dataobj": "collarApply",
            "pageSize": page_size,
            "start": start,
            "condition": default_conditions,
            "isMaster": True,
            "funccode": "STK-MAGE_COLLAR_APPLY",
            "strategy": 0,
            **kwargs
        }

        #拼装完成后，发送请求
        payload = {
            "method": "CollarApplyQueryService",
            "params": params
        }

        response = api_client.post(
            endpoint=self.endpoint,
            json=payload
        )

        return response

    def add_collar_apply(self) -> Dict[str, Any]:
        default_parme = {
            "method": "CollarApplySaveService",
            "params": {
                "saveData": [
                    {
                        "tableCode": "collarApplyPlu",
                        "funcCode": "STK-MAGE_COLLAR_APPLY",
                        "isMaster": False,
                        "detailRelation": [],
                        "rows": [
                            {
                                "billPluId": None,
                                "$state": "ADDED",
                                "billNo": None,
                                "serialNo": 1,
                                "pluId": "10000000079",
                                "pluCode": "00258",
                                "pluName": "味事达味极鲜酱油380ml",
                                "barCode": "6921480218287",
                                "depCode": None,
                                "packetId": "10000000079000007",
                                "packName": "瓶",
                                "packRate": "1",
                                "packetNum": "1",
                                "scatteredNum": "0",
                                "applyNum": "1.0000",
                                "collarNum": "0",
                                "taxesCode": "01",
                                "collarInTaxPrice": "7.5000",
                                "collarInTaxSum": "7.5000",
                                "price": "10.00",
                                "totalPrice": "10.00",
                                "unitName": "瓶",
                                "specDesc": "380ml",
                                "cargoNo": None,
                                "remark": None,
                                "collarExTaxPrice": "6.6400",
                                "collarExTaxSum": "6.6400",
                                "depName": None,
                                "pdtDate": None
                            }
                        ]
                    },
                    {
                        "tableCode": "collarApply",
                        "funcCode": "STK-MAGE_COLLAR_APPLY",
                        "isMaster": True,
                        "detailRelation": [
                            {
                                "masterKey": "billNo",
                                "detailKey": "billNo",
                                "tableCode": "collarApplyPlu"
                            }
                        ],
                        "rows": [
                            {
                                "rptDate": None,
                                "$state": "ADDED",
                                "collartypename": "职工福利",
                                "billId": None,
                                "billNo": None,
                                "bizBillType": "31603",
                                "collarOrgId": "46010003000005",
                                "outOrgCode": "46010003",
                                "depCode": "",
                                "outWhCode": "01",
                                "collarOrgCode": "46010003",
                                "collarCostBearing": None,
                                "collarDepCode": "",
                                "collarOrgName": "海口金盘站便利店",
                                "collarUserId": "1481392231439925264",
                                "collarUserCode": "111111",
                                "collarUserName": "郑少华",
                                "collarType": "1",
                                "outOrgId": "46010003000005",
                                "outOrgName": "海口金盘站便利店",
                                "outWhId": "460100030069",
                                "outWhName": "仓库",
                                "billStatus": "0",
                                "dealStatus": "0",
                                "collarItemNum": None,
                                "applyNum": "0",
                                "collarNum": "0",
                                "collarInTotal": "0",
                                "collarExTotal": "0",
                                "totalPrice": "0",
                                "subUserCode": None,
                                "subDate": None,
                                "approveUserCode": None,
                                "approveMsg": None,
                                "approveDate": None,
                                "accUserCode": None,
                                "accDate": None,
                                "accUserId": None,
                                "accUserName": None,
                                "crtUserId": None,
                                "crtUserCode": None,
                                "pluCode": None,
                                "crtDate": None,
                                "crtOrgCode": None,
                                "printNum": "0",
                                "printDate": None,
                                "crtUserName": None,
                                "crtOrgId": None,
                                "crtOrgName": None,
                                "subUserId": None,
                                "subUserName": None,
                                "approveProcessId": None,
                                "approceUserId": None,
                                "approveUserName": None,
                                "depName": "",
                                "collarDepName": "",
                                "sourceType": "0",
                                "remark": "自动化测试新建"+datetime.now().strftime("%Y-%m-%d"),
                                "version": "0",
                                "pluId": None,
                                "pluName": None
                            }
                        ]
                    }
                ],
                "saveMethod": "CollarApplySaveService"
            }
        }

        response = api_client.post(
            endpoint=self.endpoint,
            json=default_parme
        )

        return response

    def submit_collar_approval(self,billId: str) -> Dict[str,Any]:
        default_parme = {
            "method": "CollarApplySubmitService",
            "params":{
                "billId":billId,
                "version":0
            }
        }

        response = api_client.post(
            endpoint=self.endpoint,
            json=default_parme
        )

        return response

# 服务实例
collar_service = CollarApplyService()