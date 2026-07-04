# VISUAL SETUP GUIDE

## Configuration Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                   APPLICATION STARTUP                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. Application Starts                                          │
│     app/core/config.py → Settings class                        │
│                                                                  │
│  2. Load Configuration (Priority Order)                         │
│     ┌──────────────────────────────────────────────────────┐   │
│     │ Step 1: Check Environment Variables                 │   │
│     │         OPENAI_API_KEY = $env:OPENAI_API_KEY        │   │
│     └──────────────────────────────────────────────────────┘   │
│                         ↓                                        │
│     ┌──────────────────────────────────────────────────────┐   │
│     │ Step 2: Check .env File                             │   │
│     │         OPENAI_API_KEY from .env                    │   │
│     └──────────────────────────────────────────────────────┘   │
│                         ↓                                        │
│     ┌──────────────────────────────────────────────────────┐   │
│     │ Step 3: Use Hard-coded Default                      │   │
│     │         openai_api_key = ""  (EMPTY - FAILS)        │   │
│     └──────────────────────────────────────────────────────┘   │
│                                                                  │
│  3. Validate Configuration                                      │
│     ✓ Chunk overlap < chunk size                               │
│     ✓ API key provided (if used)                               │
│                                                                  │
│  4. Initialize Services                                         │
│     ✓ DocumentTextExtractor                                    │
│     ✓ DocumentChunkingService                                  │
│     ✓ DocumentRepository                                       │
│     ✓ EmbeddingService (requires API key)                     │
│     ✓ VectorStoreService (connects to Qdrant)                │
│     ✓ LLMService (requires API key)                           │
│     ✓ QAService                                                │
│                                                                  │
│  5. Start FastAPI Server                                        │
│     → Listen on http://localhost:8000                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Configuration Sources (Visual)

```
┌────────────────────────────────────┐
│  ENVIRONMENT VARIABLES             │
│  (Highest Priority)                │
│  set OPENAI_API_KEY=sk-...        │
└─────────────────┬──────────────────┘
                  │
        ┌─────────↓────────────┐
        │ FOUND? → USE VALUE  │
        └─────────┬────────────┘
                  │ NO
                  ↓
┌────────────────────────────────────┐
│  .env FILE                         │
│  (Medium Priority)                 │
│  OPENAI_API_KEY=sk-...            │
│  QDRANT_URL=http://localhost...   │
└─────────────────┬──────────────────┘
                  │
        ┌─────────↓────────────┐
        │ FOUND? → USE VALUE  │
        └─────────┬────────────┘
                  │ NO
                  ↓
┌────────────────────────────────────┐
│  HARD-CODED DEFAULTS               │
│  (Lowest Priority)                 │
│  openai_api_key: str = ""         │
│  qdrant_url: str = "localhost..."  │
└─────────────────┬──────────────────┘
                  │
        ┌─────────↓────────────────────┐
        │ FAIL IF CRITICAL MISSING  │
        └───────────────────────────────┘
```

## Setup Process (Step by Step)

```
START HERE
    │
    ↓
┌─────────────────────────────────────────┐
│ Step 1: Get OpenAI API Key              │
│ Go to: https://platform.openai.com/     │
│   account/api-keys                      │
│ → Copy key (starts with "sk-")         │
└─────────────┬───────────────────────────┘
              │
              ↓
┌─────────────────────────────────────────┐
│ Step 2: Create .env File                │
│ Location: C:\ai-knowledge-assistance\.env
│                                         │
│ Content:                                │
│ OPENAI_API_KEY=sk-<your-key>           │
│ QDRANT_URL=http://localhost:6333       │
└─────────────┬───────────────────────────┘
              │
              ↓
┌─────────────────────────────────────────┐
│ Step 3: Start Qdrant                    │
│ Run: docker run -p 6333:6333            │
│      qdrant/qdrant:v1.7.0               │
│                                         │
│ Test: curl http://localhost:6333/health │
│       Should return: {"ok":true}        │
└─────────────┬───────────────────────────┘
              │
              ↓
┌─────────────────────────────────────────┐
│ Step 4: Start Application               │
│ Run: .\.venv\Scripts\python -m uvicorn  │
│      app.main:app --reload              │
│                                         │
│ Should see:                             │
│ INFO: Uvicorn running on                │
│ http://127.0.0.1:8000                   │
└─────────────┬───────────────────────────┘
              │
              ↓
┌─────────────────────────────────────────┐
│ Step 5: Test Application                │
│ Run: curl http://localhost:8000/health  │
│ Should return: {"status":"healthy"}    │
│                                         │
│ Or visit: http://localhost:8000/docs   │
└─────────────┬───────────────────────────┘
              │
              ↓
         SUCCESS! ✓
    Application Ready
```

## File Structure (Configuration Files)

```
C:\ai-knowledge-assistance\
├── .env                          ← CREATE THIS (Configuration)
│   └── OPENAI_API_KEY=sk-...
│   └── QDRANT_URL=...
│   └── (Other optional settings)
│
├── app/
│   ├── core/
│   │   └── config.py            ← Reads from .env
│   │       └── Settings class
│   │
│   ├── api/
│   │   └── dependencies.py       ← Uses settings
│   │       ├── get_embedding_service() → Uses OPENAI_API_KEY
│   │       └── get_llm_service() → Uses OPENAI_API_KEY
│   │
│   └── services/
│       ├── embedding_service.py  ← Receives API key
│       └── llm_service.py        ← Receives API key
│
├── pyproject.toml               ← Dependencies (already configured)
└── requirements.txt             ← Package list
```

## Configuration Variables Map

```
┌─────────────────────────────────────────────────────────────────┐
│                    ALL CONFIGURATION OPTIONS                    │
└─────────────────────────────────────────────────────────────────┘

┌─ CRITICAL (MUST HAVE) ─────────────────────────────────────────┐
│                                                                  │
│  OPENAI_API_KEY                                                │
│  ├─ Format: sk-...                                             │
│  ├─ Where: OpenAI Dashboard                                    │
│  ├─ Default: EMPTY (Application fails without this)           │
│  ├─ Where to set: .env or environment variable                │
│  └─ Used by: EmbeddingService, LLMService                     │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

┌─ IMPORTANT (RECOMMENDED) ─────────────────────────────────────┐
│                                                                  │
│  QDRANT_URL                                                    │
│  ├─ Format: http://localhost:6333 or cloud URL               │
│  ├─ Default: http://localhost:6333                            │
│  ├─ When to change: If Qdrant elsewhere                       │
│  └─ Used by: VectorStoreService                               │
│                                                                  │
│  QDRANT_API_KEY (Optional)                                    │
│  ├─ Format: API key for cloud Qdrant                          │
│  ├─ Default: EMPTY (not needed for local)                     │
│  └─ Used by: VectorStoreService (cloud only)                  │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

┌─ OPTIONAL (HAVE GOOD DEFAULTS) ────────────────────────────────┐
│                                                                  │
│  EMBEDDING_MODEL                                               │
│  ├─ Default: text-embedding-3-small                           │
│  ├─ Can change to: text-embedding-3-large                    │
│  └─ Used by: EmbeddingService                                 │
│                                                                  │
│  LLM_MODEL                                                     │
│  ├─ Default: gpt-4o-mini                                      │
│  ├─ Can change to: gpt-4o, gpt-4-turbo                       │
│  └─ Used by: LLMService                                       │
│                                                                  │
│  CHUNK_SIZE                                                    │
│  ├─ Default: 1000 characters                                  │
│  └─ Used by: DocumentChunkingService                          │
│                                                                  │
│  CHUNK_OVERLAP                                                 │
│  ├─ Default: 200 characters                                   │
│  └─ Used by: DocumentChunkingService                          │
│                                                                  │
│  COLLECTION_NAME                                               │
│  ├─ Default: documents                                        │
│  └─ Used by: VectorStoreService (Qdrant)                      │
│                                                                  │
│  LOG_LEVEL                                                     │
│  ├─ Default: INFO                                             │
│  ├─ Options: DEBUG, INFO, WARNING, ERROR, CRITICAL            │
│  └─ Used by: Application logging                              │
│                                                                  │
│  ENVIRONMENT                                                   │
│  ├─ Default: development                                      │
│  ├─ Options: development, testing, production                 │
│  └─ Used by: App configuration                                │
│                                                                  │
│  DEBUG                                                         │
│  ├─ Default: false                                            │
│  └─ Used by: FastAPI                                          │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

## Service Dependencies on Configuration

```
┌──────────────────────────┐
│   FastAPI Application    │
└──────────────┬───────────┘
               │
        ┌──────┴──────┐
        ↓             ↓
┌────────────────┐  ┌───────────────┐
│ config.py      │  │ dependencies  │
│ Settings       │  │ .py           │
└────────────────┘  └───────┬───────┘
     ↑                      │
     │         ┌────────────┼────────────┬────────────┐
     │         ↓            ↓            ↓            ↓
     │   ┌──────────┐  ┌─────────┐  ┌──────────┐  ┌──────────┐
     │   │Embedding │  │ Vector  │  │   LLM    │  │Document  │
     │   │Service   │  │ Store   │  │ Service  │  │Service   │
     │   └──────────┘  └─────────┘  └──────────┘  └──────────┘
     │        ↑             ↑            ↑             ↑
     └────────┴─────────────┴────────────┴─────────────┘
     │
  Uses:
  - OPENAI_API_KEY (critical)
  - QDRANT_URL, QDRANT_API_KEY
  - EMBEDDING_MODEL, LLM_MODEL
  - CHUNK_SIZE, CHUNK_OVERLAP
  - COLLECTION_NAME
```

## Error Messages & Fixes

```
ERROR: "OpenAI API key is required"
┌─ Solution ─────────────────────────────────────────────────────┐
│ 1. Create .env file with: OPENAI_API_KEY=sk-your-key         │
│ 2. OR set environment: set OPENAI_API_KEY=sk-your-key        │
│ 3. Restart application                                        │
└────────────────────────────────────────────────────────────────┘

ERROR: "Failed to connect to Qdrant"
┌─ Solution ─────────────────────────────────────────────────────┐
│ 1. Start Qdrant: docker run -p 6333:6333 qdrant/qdrant       │
│ 2. Verify: curl http://localhost:6333/health                 │
│ 3. Check .env: QDRANT_URL=http://localhost:6333              │
└────────────────────────────────────────────────────────────────┘

ERROR: ".env file not found"
┌─ Solution ─────────────────────────────────────────────────────┐
│ 1. Verify file exists: C:\ai-knowledge-assistance\.env        │
│ 2. Or use environment variables instead                       │
│ 3. Application will still work, just check config is set     │
└────────────────────────────────────────────────────────────────┘
```

---

## Summary

```
WHAT                     WHERE                  HOW
────────────────────────────────────────────────────────────────────
OpenAI API Key          .env file              OPENAI_API_KEY=sk-...
                        Environment Var        set/export OPENAI_API_KEY=
                        
Qdrant URL              .env file              QDRANT_URL=http://...
                        Environment Var        set/export QDRANT_URL=
                        
Everything else         .env file              VAR_NAME=value
                        Environment Var        set/export VAR_NAME=value
                        Hard-coded Default     (Already configured)
```
