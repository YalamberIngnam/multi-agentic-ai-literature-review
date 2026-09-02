import logging
from typing import Callable, Optional, Dict, Any

logger = logging.getLogger("co_scientist.agents")

class BaseAgent:
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.log_callback: Optional[Callable[[Dict[str, Any]], None]] = None
        self.status_callback: Optional[Callable[[str, str, str], None]] = None

    def set_log_callback(self, callback: Callable[[Dict[str, Any]], None]):
        self.log_callback = callback

    def set_status_callback(self, callback: Callable[[str, str, str], None]):
        self.status_callback = callback

    async def update_status(self, agent_id: str, status: str, current_task: str):
        if self.status_callback:
            try:
                res = self.status_callback(agent_id, status, current_task)
                if hasattr(res, "__await__"):
                    await res
            except Exception as e:
                logger.error(f"Error in status callback: {e}")

    async def log_event(
        self,
        message: str,
        level: str = "info",
        metadata: Optional[Dict[str, Any]] = None,
        agent_override: Optional[str] = None,
        role_override: Optional[str] = None,
        model_called: Optional[str] = None
    ):
        agent_name = agent_override or self.name
        role_name = role_override or self.role
        payload = {
            "agent": agent_name,
            "role": role_name,
            "message": message,
            "level": level,
            "model_called": model_called or "",
            "metadata": metadata or {}
        }
        logger.info(f"[{agent_name}]: {message}")
        if self.log_callback:
            try:
                res = self.log_callback(payload)
                if hasattr(res, "__await__"):
                    await res
            except Exception as e:
                logger.error(f"Error in log callback: {e}")
