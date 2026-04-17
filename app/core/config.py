"""
核心配置管理
使用Pydantic Settings管理所有配置项
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """应用配置"""

    # ========== 应用基础配置 ==========
    APP_NAME: str = Field(default="ERP Agent Service", description="应用名称")
    APP_VERSION: str = Field(default="1.0.0", description="应用版本")
    DEBUG: bool = Field(default=False, description="调试模式")
    API_V1_STR: str = Field(default="/api/v1", description="API v1路径前缀")

    # ========== 服务器配置 ==========
    HOST: str = Field(default="0.0.0.0", description="服务器地址")
    PORT: int = Field(default=8000, description="服务器端口")
    WORKERS: int = Field(default=4, description="工作进程数")

    # ========== CORS配置 ==========
    BACKEND_CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        description="允许的CORS源"
    )

    # ========== 数据库配置 ==========
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/erp_agent",
        description="数据库连接URL"
    )
    DATABASE_POOL_SIZE: int = Field(default=20, description="数据库连接池大小")
    DATABASE_MAX_OVERFLOW: int = Field(default=10, description="数据库连接池最大溢出")

    # ========== Redis配置 ==========
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis连接URL"
    )
    REDIS_MAX_CONNECTIONS: int = Field(default=50, description="Redis最大连接数")

    # ========== 主业务LLM配置 ==========
    # LLM类型: local(本地Ollama) 或 cloud(云端API)
    LLM_TYPE: str = Field(
        default="cloud",
        description="LLM类型：local(本地Ollama) 或 cloud(云端API)"
    )
    
    # OpenAI云端API配置 (LLM_TYPE=cloud时使用)
    OPENAI_API_KEY: str = Field(
        default="",
        description="OpenAI API密钥"
    )
    OPENAI_API_BASE: str = Field(
        default="https://api.openai.com/v1",
        description="OpenAI API基础URL"
    )
    OPENAI_MODEL: str = Field(
        default="gpt-3.5-turbo",
        description="OpenAI模型名称"
    )
    OPENAI_TEMPERATURE: float = Field(
        default=0.7,
        description="OpenAI温度参数"
    )
    OPENAI_MAX_TOKENS: int = Field(
        default=2000,
        description="OpenAI最大Token数"
    )
    OPENAI_TIMEOUT: int = Field(
        default=60,
        description="OpenAI API请求超时时间(秒)"
    )
    
    # 智谱AI云端API配置
    ZHIPUAI_API_KEY: str = Field(
        default="",
        description="智谱AI API密钥"
    )
    ZHIPUAI_API_BASE: str = Field(
        default="https://open.bigmodel.cn/api/paas/v4",
        description="智谱AI API基础URL"
    )
    ZHIPUAI_MODEL: str = Field(
        default="glm-4",
        description="智谱AI模型名称"
    )
    ZHIPUAI_TEMPERATURE: float = Field(
        default=0.7,
        description="智谱AI温度参数"
    )
    ZHIPUAI_MAX_TOKENS: int = Field(
        default=2000,
        description="智谱AI最大Token数"
    )
    ZHIPUAI_TIMEOUT: int = Field(
        default=60,
        description="智谱AI API请求超时时间(秒)"
    )

    # ========== 嵌入模型配置（向量转换） ==========
    EMBEDDING_TYPE: str = Field(
        default="cloud",
        description="Embedding类型：cloud(云端API) 或 local(本地模型)"
    )
    # 智谱AI Embedding配置
    ZHIPUAI_EMBEDDING_MODEL: str = Field(
        default="embedding-3",
        description="智谱AI嵌入模型名称（embedding-2/embedding-3）"
    )
    ZHIPUAI_EMBEDDING_DIMENSIONS: int = Field(
        default=1024,
        description="智谱AI嵌入向量维度"
    )

    # LangChain配置
    LANGCHAIN_VERBOSE: bool = Field(
        default=False,
        description="LangChain详细日志"
    )
    LANGCHAIN_TRACING_V2: bool = Field(
        default=False,
        description="LangChain Tracing V2"
    )
    LANGCHAIN_API_KEY: Optional[str] = Field(
        default=None,
        description="LangChain API Key"
    )
    LANGCHAIN_PROJECT: Optional[str] = Field(
        default=None,
        description="LangChain项目名称"
    )

    # ========== 微服务配置 ==========
    MICROSERVICE_BASE_URL: str = Field(
        default="http://localhost:8080",
        description="微服务基础URL"
    )
    MICROSERVICE_TIMEOUT: int = Field(
        default=30,
        description="微服务请求超时时间(秒)"
    )
    MICROSERVICE_MAX_RETRIES: int = Field(
        default=3,
        description="微服务请求最大重试次数"
    )

    # ========== 消息队列配置 ==========
    RABBITMQ_URL: str = Field(
        default="amqp://guest:guest@localhost:5672/",
        description="RabbitMQ连接URL"
    )
    RABBITMQ_QUEUE: str = Field(
        default="erp_events",
        description="RabbitMQ队列名称"
    )

    # ========== 安全配置 ==========
    SECRET_KEY: str = Field(
        default="your-secret-key-here",
        description="JWT密钥"
    )
    ALGORITHM: str = Field(
        default="HS256",
        description="JWT算法"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        description="访问Token过期时间(分钟)"
    )

    # ========== 日志配置 ==========
    LOG_LEVEL: str = Field(
        default="INFO",
        description="日志级别"
    )
    LOG_FORMAT: str = Field(
        default="json",
        description="日志格式(json/text)"
    )

    # ========== Agent配置 ==========
    AGENT_MAX_ITERATIONS: int = Field(
        default=10,
        description="Agent最大迭代次数"
    )
    AGENT_MAX_EXECUTION_TIME: int = Field(
        default=300,
        description="Agent最大执行时间(秒)"
    )
    AGENT_MEMORY_MAX_TOKENS: int = Field(
        default=2000,
        description="Agent记忆最大Token数"
    )

    # ========== RAG配置 ==========
    VECTOR_DB_TYPE: str = Field(
        default="chroma",
        description="向量数据库类型"
    )
    VECTOR_DB_PATH: str = Field(
        default="./data/vector_db",
        description="向量数据库存储路径"
    )
    VECTOR_DB_COLLECTION_PREFIX: str = Field(
        default="erp",
        description="向量数据库集合前缀"
    )
    RAG_CHUNK_SIZE: int = Field(
        default=500,
        description="文档分块大小"
    )
    RAG_CHUNK_OVERLAP: int = Field(
        default=50,
        description="文档分块重叠大小"
    )
    RAG_TOP_K: int = Field(
        default=5,
        description="检索返回的文档数量"
    )
    RAG_SCORE_THRESHOLD: float = Field(
        default=0.7,
        description="检索相似度阈值"
    )
    DOCUMENT_STORAGE_PATH: str = Field(
        default="./data/documents",
        description="文档存储路径"
    )

    # ========== 租户配置 ==========
    TENANT_HEADER_NAME: str = Field(
        default="X-Tenant-ID",
        description="租户ID请求头名称"
    )

    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()
