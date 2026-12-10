from fastapi.testclient import TestClient

from app.main import app
from app.schemas import AnalysisOutput


client = TestClient(app)


def test_home_and_static_assets():
    assert client.get("/").status_code == 200
    css = client.get("/static/styles.css")
    assert css.status_code == 200
    assert "gradient(" not in css.text


def test_analyze_returns_structured_result(monkeypatch):
    def fake_analyze(payload):
        assert payload.context == "Nhận xét về đồng nghiệp"
        return AnalysisOutput(
            label="tiêu cực",
            score=-0.7,
            figurative_meaning="Môi trường xấu ảnh hưởng đến con người.",
            explanation="Người viết chê sự thay đổi của đồng nghiệp.",
            evidence=["gần mực thì đen"],
        )

    monkeypatch.setattr("app.main.analyze", fake_analyze)
    response = client.post(
        "/api/analyze",
        json={"text": "Gần mực thì đen", "context": "Nhận xét về đồng nghiệp"},
    )
    assert response.status_code == 200
    assert response.json()["label"] == "tiêu cực"
    assert response.json()["figurative_meaning"]


def test_empty_and_too_long_input_rejected():
    assert client.post("/api/analyze", json={"text": "  "}).status_code == 422
    assert client.post("/api/analyze", json={"text": "a" * 5001}).status_code == 422
