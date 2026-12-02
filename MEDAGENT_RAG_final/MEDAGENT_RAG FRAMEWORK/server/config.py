import os
from pathlib import Path
from dotenv import load_dotenv

# Use a portable Hugging Face cache location; deployments can override HF_HOME.
os.environ.setdefault("HF_HOME", str(Path.home() / ".cache" / "huggingface"))
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

# Try loading from workspace root .env or .env.local or server/.env
workspace_root = Path(__file__).resolve().parent.parent
env_files = [
    workspace_root / ".env.local",
    workspace_root / ".env",
    Path(__file__).resolve().parent / ".env",
]

for env_path in env_files:
    if env_path.exists():
        load_dotenv(dotenv_path=env_path, override=False)

class Settings:
    # LLM Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

    # Selected provider preference: 'gemini', 'openai', 'anthropic', or 'auto'
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "auto").lower()

    # Model names
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    NLI_MODEL: str = os.getenv("NLI_MODEL", "cross-encoder/nli-deberta-v3-base")

    # Clinical grounding / coding thresholds
    ICD_MIN_NOTE_SUPPORT: float = float(os.getenv("ICD_MIN_NOTE_SUPPORT", "0.70"))
    ICD_MIN_RETRIEVAL_SCORE: float = float(os.getenv("ICD_MIN_RETRIEVAL_SCORE", "0.45"))
    ICD_MIN_VERIFICATION_SCORE: float = float(os.getenv("ICD_MIN_VERIFICATION_SCORE", "0.70"))
    ICD_VERIFIED_CONFIDENCE: float = float(os.getenv("ICD_VERIFIED_CONFIDENCE", "0.80"))
    ICD_PROVISIONAL_CONFIDENCE: float = float(os.getenv("ICD_PROVISIONAL_CONFIDENCE", "0.60"))
    MAX_SELF_CORRECTION_ITERATIONS: int = int(os.getenv("MAX_SELF_CORRECTION_ITERATIONS", "3"))
    RETRIEVAL_TOP_K: int = int(os.getenv("RETRIEVAL_TOP_K", "5"))

    # ICD-11 lookup
    # ICD_ONLINE_LOOKUP: 'auto' (use online sources unless OFFLINE_MODE=true), 'true', or 'false'
    ICD_ONLINE_LOOKUP: str = os.getenv("ICD_ONLINE_LOOKUP", "auto").lower()
    WHO_ICD_CLIENT_ID: str = os.getenv("WHO_ICD_CLIENT_ID", "")
    WHO_ICD_CLIENT_SECRET: str = os.getenv("WHO_ICD_CLIENT_SECRET", "")
    WHO_ICD_RELEASE: str = os.getenv("WHO_ICD_RELEASE", "2024-01")
    ICD_ONLINE_TIMEOUT: float = float(os.getenv("ICD_ONLINE_TIMEOUT", "8"))
    # Minimum terminology match for a code to be offered at all
    ICD_MIN_TERMINOLOGY_MATCH: float = float(os.getenv("ICD_MIN_TERMINOLOGY_MATCH", "0.55"))

    # Server settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

settings = Settings()
