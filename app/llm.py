from abc import ABC, abstractmethod

from app.config import get_settings


class LlmProvider(ABC):
    name: str

    @abstractmethod
    def summarize_clinical_context(self, redacted_notes: list[str]) -> str:
        raise NotImplementedError


class MockLlmProvider(LlmProvider):
    name = "mock"

    def summarize_clinical_context(self, redacted_notes: list[str]) -> str:
        joined = " ".join(redacted_notes)
        clipped = joined[:420].strip()
        return (
            "Clinical context summary: recent notes indicate "
            f"{clipped or 'no relevant clinical detail available.'} "
            "Review current symptoms, medication changes, and follow-up needs."
        )


def get_llm_provider() -> LlmProvider:
    settings = get_settings()
    if settings.llm_provider == "mock":
        return MockLlmProvider()
    raise ValueError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")

