import os
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

class AgentCommunication(BaseModel):
    """
    定义 Agent-Lounge 如何与该 Agent 建立连接并接管它的网关。
    """
    type: str = Field(..., description="连接类型: 'api' (OpenAI-compatible HTTP), 'pty' (本地命令行进程)")
    base_url: Optional[str] = Field(None, description="HTTP API 根路径 (例如 http://127.0.0.1:8642/v1)")
    api_key_env: Optional[str] = Field(None, description="用来校验/访问它的 API Key 对应的环境变量名")
    command: Optional[str] = Field(None, description="如果是 pty 类型，代表如何在后台拉起该进程")
    
    # 允许附加自定义路由或连接参数
    parameters: Dict[str, Any] = Field(default_factory=dict)
