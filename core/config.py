import os
from pathlib import Path
from typing import Optional, Literal
from pydantic import BaseModel, Field
from dotenv import load_dotenv, set_key

env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)

class Settings(BaseModel):
    app_name: str = "AI Co-Scientist Platform"
    version: str = "1.2.0"
    
    # Active LLM Provider: "nvidia", "deepseek", or "gemini"
    llm_provider: str = Field(default_factory=lambda: os.getenv("LLM_PROVIDER", "nvidia").lower())
    
    # NVIDIA API / OpenAI-Compatible NIM Configuration (Primary Model)
    nvidia_api_key: str = Field(default_factory=lambda: os.getenv("NVIDIA_API_KEY", ""))
    nvidia_model: str = Field(default_factory=lambda: os.getenv("NVIDIA_MODEL_NAME", "nvidia/nemotron-3-ultra-550b-a55b"))
    nvidia_base_url: str = Field(default_factory=lambda: os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1"))

    # DeepSeek Configuration (used specifically for Deep Line-by-Line Paper Reading)
    deepseek_api_key: str = Field(default_factory=lambda: os.getenv("DEEPSEEK_API_KEY", ""))
    deepseek_model: str = Field(default_factory=lambda: os.getenv("DEEPSEEK_MODEL", "deepseek-ai/deepseek-v4-pro-0813"))
    deepseek_base_url: str = Field(default_factory=lambda: os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"))
    
    # Google Gemini Configuration
    gemini_api_key: str = Field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    pro_model: str = Field(default_factory=lambda: os.getenv("PRO_MODEL_NAME", "gemini-2.5-pro"))
    flash_model: str = Field(default_factory=lambda: os.getenv("FLASH_MODEL_NAME", "gemini-2.5-flash"))
    
    # Server settings
    host: str = Field(default_factory=lambda: os.getenv("HOST", "127.0.0.1"))
    port: int = Field(default_factory=lambda: int(os.getenv("PORT", "8000")))
    debug: bool = Field(default_factory=lambda: os.getenv("DEBUG", "True").lower() in ("true", "1", "yes"))
    
    # Pipeline Defaults
    default_num_hypotheses: int = 5
    default_tournament_rounds: int = 4
    default_elo: float = 1200.0

    def has_nvidia_key(self) -> bool:
        key = self.nvidia_api_key.strip()
        return bool(key and not key.startswith("your_") and len(key) > 10)

    def has_deepseek_key(self) -> bool:
        key = self.deepseek_api_key.strip()
        return bool(key and not key.startswith("your_") and len(key) > 8)

    def has_gemini_key(self) -> bool:
        key = self.gemini_api_key.strip()
        return bool(key and not key.startswith("your_") and len(key) > 10)

    def has_active_key(self) -> bool:
        if self.llm_provider == "deepseek":
            return self.has_deepseek_key()
        elif self.llm_provider == "nvidia":
            return self.has_nvidia_key()
        elif self.llm_provider == "gemini":
            return self.has_gemini_key()
        return self.has_nvidia_key() or self.has_deepseek_key() or self.has_gemini_key()

    def get_active_model_name(self) -> str:
        if self.llm_provider == "deepseek":
            return self.deepseek_model
        elif self.llm_provider == "nvidia":
            return self.nvidia_model
        return self.pro_model

    def update_config(
        self,
        provider: Optional[str] = None,
        nvidia_key: Optional[str] = None,
        nvidia_model: Optional[str] = None,
        deepseek_key: Optional[str] = None,
        deepseek_model: Optional[str] = None,
        gemini_key: Optional[str] = None
    ):
        if provider:
            self.llm_provider = provider.strip().lower()
            os.environ["LLM_PROVIDER"] = self.llm_provider
            self._save_to_env("LLM_PROVIDER", self.llm_provider)

        if nvidia_key is not None:
            self.nvidia_api_key = nvidia_key.strip()
            os.environ["NVIDIA_API_KEY"] = self.nvidia_api_key
            self._save_to_env("NVIDIA_API_KEY", self.nvidia_api_key)

        if nvidia_model is not None and nvidia_model.strip():
            self.nvidia_model = nvidia_model.strip()
            os.environ["NVIDIA_MODEL_NAME"] = self.nvidia_model
            self._save_to_env("NVIDIA_MODEL_NAME", self.nvidia_model)

        if deepseek_key is not None:
            self.deepseek_api_key = deepseek_key.strip()
            os.environ["DEEPSEEK_API_KEY"] = self.deepseek_api_key
            self._save_to_env("DEEPSEEK_API_KEY", self.deepseek_api_key)

        if deepseek_model is not None and deepseek_model.strip():
            self.deepseek_model = deepseek_model.strip()
            os.environ["DEEPSEEK_MODEL"] = self.deepseek_model
            self._save_to_env("DEEPSEEK_MODEL", self.deepseek_model)

        if gemini_key is not None:
            self.gemini_api_key = gemini_key.strip()
            os.environ["GEMINI_API_KEY"] = self.gemini_api_key
            self._save_to_env("GEMINI_API_KEY", self.gemini_api_key)

    def _save_to_env(self, key: str, value: str):
        try:
            if not env_path.exists():
                env_path.write_text(f"{key}={value}\n")
            else:
                set_key(str(env_path), key, value)
        except Exception as e:
            print(f"Warning: Could not save {key} to .env: {e}")

settings = Settings()
