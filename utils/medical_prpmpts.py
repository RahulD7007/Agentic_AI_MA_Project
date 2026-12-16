# app/models/llm_manager.py

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.callbacks import StreamingStdOutCallbackHandler
from app.config import settings
from loguru import logger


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

    def get_llm(self, streaming: bool = False) -> ChatOpenAI:
        if self._llm is None or streaming:
            callbacks = [StreamingStdOutCallbackHandler()] if streaming else []
            self._llm = ChatOpenAI(
                model=settings.LLM_MODEL,
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS,
                api_key=settings.OPENAI_API_KEY,
                callbacks=callbacks,
                streaming=streaming,
            )
        return self._llm

    def get_vision_llm(self) -> ChatOpenAI:
        if self._vision_llm is None:
            self._vision_llm = ChatOpenAI(
                model=settings.VISION_MODEL,
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS,
                api_key=settings.OPENAI_API_KEY,
            )
        return self._vision_llm

    def get_embeddings(self) -> OpenAIEmbeddings:
        if self._embeddings is None:
            self._embeddings = OpenAIEmbeddings(
                model=settings.EMBEDDING_MODEL,
                api_key=settings.OPENAI_API_KEY,
            )
        return self._embeddings


llm_manager = LLMManager()