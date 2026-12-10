from types import SimpleNamespace

import pytest

from app.gemini_service import ConfigurationError, analyze
from app.schemas import AnalyzeRequest


def test_missing_key_rejected(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ConfigurationError):
        analyze(AnalyzeRequest(text="Một ngày đẹp trời"))


def test_evidence_must_come_from_input(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")
    captured = {}

    class FakeClient:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        @property
        def models(self):
            return self

        def generate_content(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                parsed={
                    "label": "tiêu cực",
                    "score": -0.6,
                    "figurative_meaning": "Môi trường xấu ảnh hưởng con người.",
                    "explanation": "Người viết phê bình.",
                    "evidence": ["gần mực thì đen", "cụm không có trong văn bản"],
                    "needs_context": False,
                },
                text=None,
            )

    monkeypatch.setattr("app.gemini_service.genai.Client", FakeClient)
    result = analyze(AnalyzeRequest(text="Gần mực thì đen", context="Lời chê"))
    assert result.evidence == ["Gần mực thì đen"]
    assert "Lời chê" in captured["contents"]
    assert "nghĩa bóng" in captured["config"].system_instruction
