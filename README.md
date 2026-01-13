# 接口自动化测试

## 项目概述
用于测试便利店后台相关接口的自动化测试框架。

##项目框架
├── 核心层 (Core)<br>
│   ├── 配置管理 (Config)<br>
│   ├── 请求客户端 (Client)<br>
│   ├── 数据驱动引擎 (Data Driver)<br>
│   ├── 断言库 (Assertions)<br>
│   └── 报告引擎 (Reporter)<br>
│<br>
├── 业务层 (Business)<br>
│   ├── 接口服务封装 (API Services)<br>
│   ├── 业务模型 (Models)<br>
│   └── 业务流程 (Test Flows)<br>
│<br>
├── 测试层 (Test Layer)<br>
│   ├── 测试用例 (Test Cases)<br>
│   ├── 测试数据 (Test Data)<br>
│   └── 测试夹具 (Fixtures)<br>
│<br>
├── 支撑层 (Support)<br>
│   ├── 公共工具 (Utilities)<br>
│   ├── 数据库操作 (DB Utils)<br>
│   ├── 消息队列 (MQ Utils)<br>
│   ├── 缓存操作 (Cache Utils)<br>
│   └── 文件操作 (File Utils)<br>
│<br>
├── 执行层 (Execution)<br>
│   ├── 测试调度 (Test Runner)<br>
│   ├── 持续集成 (CI/CD)<br>
│   └── 分布式执行 (Distributed)<br>
│<br>
└── 资源层 (Resources)<br>
    ├── 配置文件 (Configuration)<br>
    ├── 测试数据文件 (Data Files)<br>
    └── 日志与报告 (Logs/Reports)<br>
    
##文件作用
test_api_framework/<br>
├── config/<br>
│   ├── config.yaml         # 配置文件<br>
│   └── test_env.yaml       # 测试环境配置<br>
├── core/<br>
│   ├── __init__.py<br>
│   ├── client.py           # API客户端封装<br>
│   ├── config.py          # 配置管理<br>
│   ├── assertions.py      # 断言库<br>
│   └── logger.py          # 日志管理<br>
├── api/<br>
│   ├── __init__.py<br>
│   └── collar_service.py  # 领用申请服务接口封装<br>
├── tests/<br>
│   ├── __init__.py<br>
│   ├── conftest.py        # pytest fixture<br>
│   └── test_collar_apply.py  # 测试用例<br>
├── data/<br>
│   └── test_data.yaml     # 测试数据<br>
├── utils/<br>
│   ├── token_manager.py   # Token管理<br>
│   └── file_utils.py      # 文件操作<br>
│   └── Send_Repoer_ToFeiShu.py      #发送报告到飞书<br>
├── resources/<br>
│   └── tokens.txt         # token存储文件<br>
├── requirements.txt       # 依赖包<br>
├── pytest.ini            # pytest配置<br>
└── README.md<br>

## 安装依赖
```bash
pip install -r requirements.txt
```

## 常见问题
- 接口URL更换：`config.yaml`中的base_url
- token问题：检查`tokens.txt`中的token和cookie
- 测试失败：看`logger.py`的日志
- 可以模仿`test_collar_apply.py`添加测试用例