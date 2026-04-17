# ERP Agent Service

基于FastAPI + LangChain的分布式进销存ERP智能Agent服务。

> **⚠️ 项目状态：待开发**
> 本项目目前处于规划和开发初期阶段，核心功能正在逐步实现中。

## 项目结构

```
erp_agent/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI应用入口
│   ├── api/                    # API路由层
│   │   ├── __init__.py
│   │   ├── deps.py             # 依赖注入
│   │   └── v1/                 # API v1版本
│   │       ├── __init__.py
│   │       ├── router.py       # 路由聚合
│   │       └── endpoints/      # API端点
│   │           ├── __init__.py
│   │           ├── chat.py     # 聊天接口
│   │           ├── query.py    # 查询接口
│   │           └── health.py   # 健康检查
│   ├── core/                   # 核心配置
│   │   ├── __init__.py
│   │   ├── config.py           # 配置管理
│   │   ├── security.py         # 安全认证
│   │   └── tenant.py           # 租户上下文
│   ├── models/                 # 数据模型
│   │   ├── __init__.py
│   │   ├── database.py         # 数据库基类与连接
│   │   ├── redis.py            # Redis模型
│   │   └── vector.py           # 向量存储模型
│   ├── schemas/                # Pydantic模型
│   │   ├── __init__.py
│   │   ├── chat.py             # 聊天相关模型
│   │   ├── query.py            # 查询相关模型
│   │   └── common.py           # 通用模型
│   ├── rag/                    # RAG检索增强模块
│   │   ├── __init__.py
│   │   ├── knowledge_base.py   # 知识库管理
│   │   ├── retriever.py        # 文档检索器
│   │   └── embeddings.py       # 向量嵌入处理
│   ├── agents/                 # Agent实现
│   │   ├── __init__.py
│   │   ├── base.py             # Agent基类
│   │   ├── rag_base.py         # RAG增强Agent基类
│   │   ├── router.py           # 路由Agent
│   │   └── domains/            # 领域Agent
│   │       ├── __init__.py
│   │       ├── purchase.py     # 采购Agent
│   │       ├── sales.py        # 销售Agent
│   │       ├── inventory.py    # 库存Agent
│   │       ├── finance.py      # 财务Agent
│   │       └── rag_purchase.py # RAG增强采购Agent
│   ├── tools/                  # Tool实现
│   │   ├── __init__.py
│   │   ├── base.py             # Tool基类
│   │   ├── registry.py         # Tool注册中心
│   │   └── domains/            # 领域Tool
│   │       ├── __init__.py
│   │       ├── purchase.py     # 采购Tool
│   │       ├── sales.py        # 销售Tool
│   │       ├── inventory.py    # 库存Tool
│   │       └── finance.py      # 财务Tool
│   ├── services/               # 业务服务
│   │   ├── __init__.py
│   │   ├── llm.py              # LLM服务
│   │   ├── memory.py           # 记忆管理
│   │   └── microservice.py     # 微服务客户端
│   └── utils/                  # 工具函数
│       ├── __init__.py
│       ├── logger.py           # 日志工具
│       └── exceptions.py       # 异常处理
├── tests/                      # 测试目录
│   ├── __init__.py
│   ├── conftest.py             # pytest配置
│   └── unit/                   # 单元测试
├── alembic/                    # 数据库迁移
│   ├── versions/
│   └── env.py
├── scripts/                    # 脚本目录
├── docs/                       # 文档目录
├── .env.example                # 环境变量示例
├── .gitignore
├── alembic.ini                 # Alembic配置
├── pyproject.toml              # 项目配置
├── requirements.txt            # 依赖列表
└── README.md                   # 项目说明
```

## 快速开始

### 环境要求
- Python 3.10+
- PostgreSQL 14+
- Redis 7+
- Ollama (用于本地LLM)

### 安装依赖
```bash
pip install -r requirements.txt
```

### 配置环境变量
```bash
cp .env.example .env
# 编辑.env文件，填入配置信息
```

### 启动服务
```bash
# 开发环境
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产环境
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API文档
启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 项目架构

### 技术栈
- **Web框架**: FastAPI
- **AI框架**: LangChain
- **数据库**: PostgreSQL
- **缓存**: Redis
- **向量存储**: 待定（支持Chroma/Milvus等）
- **LLM**: Ollama（本地）/ OpenAI API（云端）

### 核心模块

#### 1. API层 (app/api/)
- RESTful API接口设计
- 依赖注入与认证
- 版本化管理

#### 2. Agent层 (app/agents/)
- 基础Agent框架
- RAG增强Agent
- 路由Agent
- 领域Agent（采购、销售、库存、财务）

#### 3. Tool层 (app/tools/)
- 工具注册中心
- 领域工具实现
- 工具调用管理

#### 4. RAG模块 (app/rag/)
- 知识库管理
- 文档检索
- 向量嵌入处理

#### 5. 服务层 (app/services/)
- LLM服务封装
- 记忆管理
- 微服务客户端

## 开发指南
详见 [开发指南](docs/开发指南.md)

## 开发计划

### 第一阶段：基础框架搭建
- [ ] 完成FastAPI基础架构
- [ ] 实现Agent基类
- [ ] 搭建Tool注册中心
- [ ] 完成基础配置管理

### 第二阶段：核心功能实现
- [ ] 实现路由Agent
- [ ] 完成RAG模块
- [ ] 开发领域Agent
- [ ] 实现领域Tool

### 第三阶段：集成与优化
- [ ] 微服务集成
- [ ] 性能优化
- [ ] 测试覆盖
- [ ] 文档完善
