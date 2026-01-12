from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship, DeclarativeBase
from datetime import datetime

# 1. 必须先定义 Base 基类
class Base(DeclarativeBase):
    pass

# 2. 然后定义平台表
class Platform(Base):
    __tablename__ = "platforms"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)
    base_url = Column(String(255), nullable=False)
    api_token = Column(String(255), nullable=False)
    # 适配器类型：'openai' 或 'doubao'
    adapter_type = Column(String(50), default="openai")
    
    # 关联模型
    models = relationship("AIModel", back_populates="platform", cascade="all, delete-orphan")

# 3. 定义模型表 (包含你新增的思考模式字段)
class AIModel(Base):
    __tablename__ = "models"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    platform_id = Column(Integer, ForeignKey("platforms.id"))
    
    last_duration = Column(Float, default=0.0)
    price_per_m_tokens = Column(Float, default=0.0)
    
    # 思考模式相关字段
    supports_thinking = Column(Boolean, default=False) # 硬件/接口是否支持
    enable_thinking = Column(Boolean, default=False)   # 用户是否开启
    
    platform = relationship("Platform", back_populates="models")
    logs = relationship("TestLog", back_populates="model", cascade="all, delete-orphan")

# 4. 定义测试日志表
class TestLog(Base):
    __tablename__ = "test_logs"
    
    id = Column(Integer, primary_key=True)
    model_id = Column(Integer, ForeignKey("models.id"))
    
    start_time = Column(DateTime, default=datetime.now)
    end_time = Column(DateTime)
    
    ttft = Column(Float)            # 首字耗时
    total_duration = Column(Float)  # 总耗时
    
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_cost = Column(Float, default=0.0)
    
    request_payload = Column(Text)  # 请求 JSON
    response_text = Column(Text)    # 响应文本
    status_code = Column(Integer)   # HTTP 状态码
    error_msg = Column(Text)        # 错误详情
    
    model = relationship("AIModel", back_populates="logs")

# 5. 定义应用配置表 (用于保存 Role 和 Prompt)
class AppConfig(Base):
    __tablename__ = "app_config"
    
    id = Column(Integer, primary_key=True)
    last_role = Column(Text)
    last_prompt = Column(Text)
