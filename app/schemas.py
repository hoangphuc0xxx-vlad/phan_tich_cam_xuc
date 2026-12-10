from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


SentimentLabel = Literal["tích cực", "tiêu cực", "trung tính", "hỗn hợp", "không xác định"]


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    context: str = Field(default="", max_length=500)

    @field_validator("text", "context")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def check_text(self):
        if not self.text:
            raise ValueError("Vui lòng nhập văn bản cần phân tích.")
        return self


class GeminiOutput(BaseModel):
    label: SentimentLabel
    score: float | None
    figurative_meaning: str | None
    explanation: str
    evidence: list[str]
    needs_context: bool


class AnalysisOutput(BaseModel):
    label: SentimentLabel
    score: float | None = Field(ge=-1, le=1)
    figurative_meaning: str | None = None
    explanation: str = Field(min_length=1, max_length=500)
    evidence: list[str] = Field(default_factory=list, max_length=2)
    needs_context: bool = False

    @model_validator(mode="after")
    def check_consistency(self):
        if self.label == "không xác định":
            self.score = None
            self.needs_context = True
        elif self.score is None:
            raise ValueError("Kết quả xác định phải có điểm sắc thái.")
        return self
