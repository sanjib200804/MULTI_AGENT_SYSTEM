from pydantic_settings import BaseSettings , SettingsConfigDict


class Settings(BaseSettings):
       model_config = SettingsConfigDict(env_file=('.env.example', '.env'), extra='ignore')

       LLM_PROVIDER:str = "openai"
       OPENAI_API_KEY:str | None = None
       OPENAI_BASE_URL:str | None = None
       OPENAI_MODEL:str = "gpt-4o-mini"
       GROQ_API_KEY :str
       MISTRAL_API_KEY :str
       GOOGLE_API_KEY :str
       CHAT_SERVICE :str
       REDIS_URL :str = "redis://localhost:6379"
       AUTH_SERVICE :str
       TAVILY_API_KEY:str
       OPENROUTER_API_KEY:str

       AWS_REGION:str
       AWS_ACCESS_KEY_ID:str
       AWS_SECRET_KEY:str
       AWS_BUCKET_NAME:str
       AWS_ENDPOINT_URL:str | None = None

       QDRANT_API_KEY:str
       QDRANT_URL:str


settings = Settings()
