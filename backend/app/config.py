import logging
import secrets
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=("cau_hinh.env", ".env"), env_file_encoding="utf-8", extra="ignore")

    database_url: str = "mysql+pymysql://root:@127.0.0.1:3306/assessment_db?charset=utf8mb4"
    database_admin_url: str = ""
    moodle_db_name: str = "moodle"
    moodle_prefix: str = "mdl_"
    jwt_secret: str = "doi-khoa-bi-mat-nay-khi-trien-khai-that-2025"
    jwt_expire_minutes: int = 8 * 60
    default_pass_threshold: float = 60.0
    default_clo_target: float = 70.0
    frontend_dist: str = "../frontend/dist"
    moodle_url: str = ""
    moodle_ws_token: str = ""
    moodle_new_user_password: str = "Sv@123456"
    moodle_sso_secret: str = ""
    rag_sync_minutes: int = 30
    rag_embed_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    rag_page_margin: float = 0.15
    rag_search_similarity: float = 0.40
    rag_min_similarity: float = 0.55
    rag_index: str = "numpy"
    rag_vlm_model: str = "qwen2.5vl:3b"
    rag_vlm_url: str = "http://127.0.0.1:11434"
    rag_llm_model: str = "qwen2.5:7b-instruct"
    rag_llm_max_context: int = 6000
    rag_llm_max_tokens: int = 350
    rag_llm_num_ctx: int = 4096
    rag_llm_timeout: int = 300
    demo_mode: bool = False
    app_env: str = "dev"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def app_db_name(self) -> str:
        from urllib.parse import urlparse
        return urlparse(self.database_url.replace("mysql+pymysql", "mysql")).path.lstrip("/") or "assessment_db"


settings = Settings()

_KEY_FILE = Path(__file__).resolve().parents[1] / ".jwt_secret"
_WEAK_SECRET = "doi-khoa-bi-mat" in settings.jwt_secret or len(settings.jwt_secret) < 32
if _WEAK_SECRET and settings.app_env == "production":
    logging.getLogger(__name__).warning("JWT_SECRET chưa đặt hoặc quá ngắn (cần từ 32 ký tự ngẫu nhiên): hệ thống tự sinh khóa tạm, phiên đăng nhập sẽ mất khi khởi động lại")
if _WEAK_SECRET:
    if _KEY_FILE.exists() and len(_KEY_FILE.read_text().strip()) >= 32:
        settings.jwt_secret = _KEY_FILE.read_text().strip()
    else:
        settings.jwt_secret = secrets.token_hex(32)
        try:
            _KEY_FILE.write_text(settings.jwt_secret)
        except OSError:
            pass
