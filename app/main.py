import os
import time
from collections import defaultdict, deque
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.gemini_service import AnalysisError, ConfigurationError, analyze
from app.schemas import AnalysisOutput, AnalyzeRequest


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

app = FastAPI(title="Sắc Thái API", docs_url="/api/docs", redoc_url=None)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

_rate_lock = Lock()
_recent_requests: dict[str, deque[float]] = defaultdict(deque)
RATE_LIMIT = 12
RATE_WINDOW_SECONDS = 60


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/health")
def health() -> dict[str, bool]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    return {"ready": bool(api_key and api_key != "your_api_key_here")}


@app.post("/api/analyze", response_model=AnalysisOutput)
def analyze_text(payload: AnalyzeRequest, request: Request) -> AnalysisOutput:
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    with _rate_lock:
        recent = _recent_requests[client_ip]
        while recent and now - recent[0] > RATE_WINDOW_SECONDS:
            recent.popleft()
        if len(recent) >= RATE_LIMIT:
            raise HTTPException(status_code=429, detail="Bạn đã gửi quá nhiều yêu cầu. Vui lòng thử lại sau một phút.")
        recent.append(now)

    try:
        return analyze(payload)
    except ConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AnalysisError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
