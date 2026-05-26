import os
import httpx
import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional
import pydantic
from agent_profile.core import AgentProfile as BaseAgentProfile
from agent_lounge.schema import AgentCommunication

# 继承并扩展兄弟项目 agent-profile 的 Pydantic 模型，实现“零破环性、完美渐进式扩展”
class LoungeAgentProfile(BaseAgentProfile):
    """
    针对 Agent Lounge 扩展的数字员工 Profile 结构。
    当加载 yaml 时，如果存在 communication 节点，本模型将优雅捕获并将其类型化。
    """
    communication: Optional[AgentCommunication] = None

class LoungeClient:
    """
    负责接管并与底层 Agent 实例进行实际通信/中继的客户端。
    支持 HTTP 流式 API、SSE 事件监听，以及本地 PTY 挂载。
    """
    def __init__(self, profile: LoungeAgentProfile):
        self.profile = profile
        self.comm = profile.communication
        self.client = httpx.AsyncClient(timeout=60.0)

    async def ping(self) -> bool:
        """
        探测该 Agent 目前是否在线 (在岗状态)
        """
        if not self.comm:
            return False
        
        if self.comm.type == "api":
            if not self.comm.base_url:
                return False
            try:
                # 尝试访问 OpenAI 兼容的 models 列表或健康接口
                url = f"{self.comm.base_url.rstrip('/')}/models"
                headers = {}
                if self.comm.api_key_env:
                    api_key = os.getenv(self.comm.api_key_env, "")
                    if api_key:
                        headers["Authorization"] = f"Bearer {api_key}"
                
                resp = await self.client.get(url, headers=headers)
                return resp.status_code == 200
            except Exception:
                return False
        elif self.comm.type == "pty":
            # PTY 进程接管：可以通过检测是否有该进程在运行来断定
            # 在 MVP 阶段，我们先简单返回 False 或通过进程检查
            return True
        return False

    async def chat(self, message: str, session_id: Optional[str] = None) -> str:
        """
        向目标被接管的 Agent 发送一条对话指令，并等待它把结果吐回来。
        """
        if not self.comm or self.comm.type != "api" or not self.comm.base_url:
            raise ValueError(f"Agent {self.profile.id} is not configured with active API communication.")

        url = f"{self.comm.base_url.rstrip('/')}/chat/completions"
        headers = {}
        if self.comm.api_key_env:
            api_key = os.getenv(self.comm.api_key_env, "")
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
        if session_id:
            headers["X-Hermes-Session-Id"] = session_id

        payload = {
            "model": self.profile.runtime.model,
            "messages": [
                {"role": "user", "content": message}
            ],
            "stream": False
        }

        resp = await self.client.post(url, json=payload, headers=headers)
        if resp.status_code != 200:
            raise RuntimeError(f"Failed to communicate with Agent. Status: {resp.status_code}, Body: {resp.text}")
        
        res_data = resp.json()
        return res_data["choices"][0]["message"]["content"]

    async def close(self):
        await self.client.aclose()


def load_lounge_agent(path: str | Path) -> LoungeAgentProfile:
    """
    使用扩展后的模型优雅加载 agent.yaml
    """
    import yaml
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return LoungeAgentProfile(**data)
