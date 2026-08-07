import os
import sys
import json
import asyncio
from dotenv import load_dotenv
from utils.config_loader import load_config
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from logger import GLOBAL_LOGGER as log 
from exceptions.custom_exception import ResearchAnalystException


class ApiKeyManager:
    """
    Loads and manages all environment-based API keys.
    """

    def __init__(self):
        load_dotenv()

        self.api_keys = {
            "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
            "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY"),
            "GROQ_API_KEY": os.getenv("GROQ_API_KEY"),
        }

        log.info("[model_loader] Initializing API Key Manager")

        # Log loaded key statuses without exposing secrets
        for key, val in self.api_keys.items():
            if val:
                log.info(f"[model_loader] {key} loaded successfully")
            else:
                log.warning(f"[model_loader] {key} is missing or not set in environment variables")

    def get(self, key: str):
        """
        Retrieve a specific API Key.
        Args:
            key (str): Name of the API key.
        Returns:
            str | None: API key value if found.
        """
        return self.api_keys.get(key)

class ModelLoader:
    """
    Loads embedding models and LLMs dynamically based on YAML configuration and environment settings.
    """

    def __init__(self):
        """
        Initializes the ModelLoader and loads configuration.
        """
        try:
            self.api_key_mgr = ApiKeyManager()
            self.config = load_config()
            log.info("[model_loader] ModelLoader initialized successfully", config_keys=list(self.config.keys()))
        except Exception as e:
            log.error(f"[model_loader] Failed to initialize ModelLoader: {str(e)}")
            raise ResearchAnalystException(f"Failed to initialize ModelLoader", sys)

    # -----------------------------------------------------------------------------------------
    #          Embedding Loader
    # -----------------------------------------------------------------------------------------

    def load_embeddings(self):
        """
        Load and return a Google Generative AI Embedding model.

        Returns:
            GoogleGenerativeAIEmbeddings: An instance of the Google Generative AI Embedding model loaded.
        """
        try:
            model_name = self.config["embedding_model"]["model_name"]
            log.info(f"[model_loader] Loading embedding model: {model_name}")

            # Ensure event loop exists for gRPC-based embedding aPI
            try:
                asyncio.get_running_loop()
            except RuntimeError:
                asyncio.set_event_loop(asyncio.new_event_loop())

            embeddings = GoogleGenerativeAIEmbeddings(
                model_name=model_name,
                google_api_key=self.api_key_mgr.get("GOOGLE_API_KEY"),
            )
            log.info(f"[model_loader] Embedding model loaded successfully: {model_name}")
            return embeddings
        except Exception as e:
            log.error(f"[model_loader] Failed to load embedding model: {str(e)}")
            raise ResearchAnalystException(f"Failed to load embedding model", sys)

    # -----------------------------------------------------------------------------------------
    #          LLM Loader
    # -----------------------------------------------------------------------------------------

    def load_llm(self):
        """
        Load and return a chat-based LLM according to the configured provider.

        Supported providers:
            - OpenAI
            - Google Generative AI
            - Groq
        
        Returns:
            ChatOpenAI | ChatGoogleGenerativeAI | ChatGroq: LLM instance
        """

        try:
            llm_block = self.config["llm"]
            provider_key = os.getenv("LLM_PROVIDER", "openai")

            if provider_key not in llm_block:
                log.error(f"[model_loader] LLM provider '{provider_key}' not found in configuration", provider=provider_key)
                raise ValueError(f"LLM provider '{provider_key}' not found in configuration")

            llm_config = llm_block[provider_key]
            provider = llm_config.get("provider")
            model_name = llm_config.get("model_name")
            temperature = llm_config.get("temperature", 0.2)
            max_tokens = llm_config.get("max_tokens", 2048)

            log.info(f"[model_loader] Loading LLM", provider=provider, model_name=model_name)

            if provider == "google":
                llm = ChatGoogleGenerativeAI(
                    model=model_name,
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                    google_api_key=self.api_key_mgr.get("GOOGLE_API_KEY"),
                )
            elif provider == "openai":
                llm = ChatOpenAI(
                    model=model_name,
                    api_key=self.api_key_mgr.get("OPENAI_API_KEY"),
                    temperature=temperature,
                )
            elif provider == "groq":
                llm = ChatGroq(
                    model=model_name,
                    api_key=self.api_key_mgr.get("GROQ_API_KEY"),
                    temperature=temperature,
                )
            else:
                log.error(f"[model_loader] Unsupported LLM provider: {provider}", provider=provider)
                raise ValueError(f"Unsupported LLM provider: {provider}")

            log.info(f"[model_loader] LLM loaded successfully", provider=provider, model_name=model_name)
            return llm

        except Exception as e:
            log.error(f"[model_loader] Failed to load LLM: {str(e)}")
            raise ResearchAnalystException(f"Failed to load LLM", sys)

# -----------------------------------------------------------------------------------------
#          TEST RUN (Standalone execution for testing purposes)
# -----------------------------------------------------------------------------------------
if __name__ == "__main__":
    try:
        loader = ModelLoader()

        # Test embedding model
        embeddings = loader.load_embeddings()
        print(f"Embedding model loaded: {embeddings}")
        result = embeddings.embed_query("Hello, how are you?")
        print(f"Embedding result: {result[:5]}")

        # Test LLM
        llm = loader.load_llm()
        print(f"LLM loaded: {llm}")
        result = llm.invoke("Hello, how are you?")
        print(f"LLM result: {result.content[:200]}")

        log.info("[model_loader] Test run completed successfully")

    except ResearchAnalystException as e:
        log.error("[model_loader] Test run failed", error=str(e))
        print(f"Error: {e}")
