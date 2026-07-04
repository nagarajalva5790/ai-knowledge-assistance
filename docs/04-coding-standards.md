# Coding Standards

Use Python 3.12.

Follow PEP8.

Use type hints everywhere.

Use async FastAPI endpoints.

Business logic must never exist inside API routes.

Use dependency injection.

Configuration must use Pydantic Settings.

Do not hardcode secrets.

All services should be easily replaceable.

Example:

EmbeddingService

↓

OpenAIEmbeddingService

Later another implementation could be:

GeminiEmbeddingService

Repository classes must only access the database.

Service classes may use multiple repositories.

Every API should have request and response schemas.

Raise custom exceptions.

Use structured logging.

Return meaningful HTTP status codes.

Keep functions under 50 lines whenever practical.

Prefer readability over cleverness.