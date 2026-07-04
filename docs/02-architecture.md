# Architecture

The application follows a simple layered architecture.

```
API

↓

Services

↓

Repositories

↓

Database / Vector Database
```

Folder structure:

```
app/

    api/

    services/

    repositories/

    db/

    schemas/

    models/

    core/

    utils/

main.py
```

Responsibilities:

API
- Validate requests
- Return responses

Services
- Business logic
- Parsing
- Embeddings
- Retrieval
- LLM interaction

Repositories
- Database operations only

Database
- Store document metadata

Vector Database
- Store embeddings

---

Flow

Upload

↓

Extract text

↓

Chunk

↓

Generate embeddings

↓

Store vectors

↓

Question

↓

Embed question

↓

Similarity search

↓

Prompt

↓

LLM

↓

Answer