from abc import ABC, abstractmethod

from app.core.logging import get_logger

logger = get_logger(__name__)


class LLMService(ABC):
    """Abstract base class for LLM services."""

    @abstractmethod
    def generate_answer(self, prompt: str) -> str:
        """Generate answer from prompt."""
        pass


class OpenAILLMService(LLMService):
    """OpenAI LLM service using langchain."""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini") -> None:
        if not api_key:
            raise ValueError("OpenAI API key is required")
        self._api_key = api_key
        self._model = model
        self._llm = self._initialize_llm()

    def _initialize_llm(self):
        """Initialize the OpenAI LLM."""
        try:
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(
                api_key=self._api_key,
                model=self._model,
                temperature=0.7,
            )
        except ImportError as e:
            logger.error("Failed to import ChatOpenAI", extra={"error": str(e)})
            raise

    def generate_answer(self, prompt: str) -> str:
        """Generate answer from prompt."""
        try:
            response = self._llm.invoke(prompt)
            # LangChain returns AIMessage object, extract content
            if hasattr(response, "content"):
                return response.content
            return str(response)
        except Exception as e:
            logger.error(
                "Failed to generate answer",
                extra={"error": str(e), "prompt_length": len(prompt)},
            )
            raise
