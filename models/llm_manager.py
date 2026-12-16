# app/models/llm_manager.py

from types import SimpleNamespace
from langchain_openai import ChatOpenAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.callbacks import StreamingStdOutCallbackHandler
from app.config import settings
from loguru import logger


class FallbackLLM:
    def invoke(self, *args, **kwargs):
        return SimpleNamespace(
            content=(
                "This app is running in offline/demo mode because its Groq "
                "client could not be initialized. Check the Groq API key and "
                "model configuration to enable live AI responses."
            )
        )


class LLMManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._llm = None
        self._vision_llm = None
        self._embeddings = None
        logger.info("LLM Manager initialized")

    def get_llm(self, streaming: bool = False):
        if self._llm is None or streaming:
            callbacks = [StreamingStdOutCallbackHandler()] if streaming else []
            try:
                self._llm = ChatOpenAI(
                    model=settings.LLM_MODEL,
                    temperature=settings.TEMPERATURE,
                    max_tokens=settings.MAX_TOKENS,
                    api_key=settings.GROQ_API_KEY,
                    base_url=settings.GROQ_BASE_URL,
                    callbacks=callbacks,
                    streaming=streaming,
                )
            except Exception as exc:
                logger.warning(f"Groq LLM initialization failed, using offline fallback: {exc}")
                self._llm = FallbackLLM()
        return self._llm

    def get_vision_llm(self):
        if self._vision_llm is None:
            try:
                self._vision_llm = ChatOpenAI(
                    model=settings.VISION_MODEL,
                    temperature=settings.TEMPERATURE,
                    max_tokens=settings.MAX_TOKENS,
                    api_key=settings.GROQ_API_KEY,
                    base_url=settings.GROQ_BASE_URL,
                )
            except Exception as exc:
                logger.warning(f"Groq vision initialization failed, using offline fallback: {exc}")
                self._vision_llm = FallbackLLM()
        return self._vision_llm

    def get_embeddings(self):
        if self._embeddings is None:
            try:
                self._embeddings = HuggingFaceEmbeddings(
                    model_name=settings.EMBEDDING_MODEL,
                    encode_kwargs={"normalize_embeddings": True},
                    show_progress=False,
                )
            except Exception as exc:
                logger.warning(f"Local sentence-transformer embeddings unavailable: {exc}")
                self._embeddings = None
        return self._embeddings


llm_manager = LLMManager()