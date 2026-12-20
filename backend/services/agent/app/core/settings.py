from pydantic_settings import BaseSettings , SettingsConfigDict


class Settings(BaseSettings):
       model_config = SettingsConfigDict(env_file=('.env.example', '.env'), extra='ignore')

       LLM_PROVIDER:str = "openai"
       AGENT_MODE:str = "react"
       OPENAI_API_KEY:str | None = None
       OPENAI_BASE_URL:str | None = None
       OPENAI_MODEL:str = "gpt-4o-mini"
       GROQ_API_KEY :str | None = None
       MISTRAL_API_KEY :str | None = None
       GOOGLE_API_KEY :str | None = None
       CHAT_SERVICE :str
       REDIS_URL :str = "redis://localhost:6379"
       AUTH_SERVICE :str
       DATABASE_URL:str | None = None
       TAVILY_API_KEY:str | None = None
       OPENROUTER_API_KEY:str | None = None

       AWS_REGION:str | None = None
       AWS_ACCESS_KEY_ID:str | None = None
       AWS_SECRET_KEY:str | None = None
       AWS_BUCKET_NAME:str | None = None
       AWS_ENDPOINT_URL:str | None = None

       QDRANT_API_KEY:str | None = None
       QDRANT_URL:str | None = None


settings = Settings()
