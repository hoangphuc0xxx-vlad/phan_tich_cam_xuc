import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from app.gemini_service import AnalysisError, ConfigurationError, analyze
from app.schemas import AnalyzeRequest


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

try:
    result = analyze(
        AnalyzeRequest(text="Hôm nay mọi việc thật suôn sẻ, tôi rất vui với kết quả.")
    )
except (AnalysisError, ConfigurationError) as exc:
    cause = exc.__cause__
    code = getattr(cause, "code", None)
    print(f"Gemini smoke test failed: {type(cause or exc).__name__}; status={code}")
    if cause is not None:
        detail = str(cause).replace(os.getenv("GEMINI_API_KEY", ""), "[REDACTED]")
        print(detail[:500])
    sys.exit(1)
else:
    print(result.model_dump_json(ensure_ascii=False))
