# AI Knowledge Assistant

## Goal

Build a production-quality backend-only Retrieval Augmented Generation (RAG) application using Python and FastAPI.

There will be no frontend.

The application exposes REST APIs for:

- Uploading documents
- Indexing documents
- Asking questions
- Listing uploaded documents

The application should answer questions only using the uploaded documents.

If the answer is unavailable, the application must clearly respond that the information was not found instead of hallucinating.

---

## Primary Objectives

Learn and implement:

- FastAPI
- LangChain
- Vector Databases
- Embeddings
- Document Parsing
- Chunking
- Retrieval
- LLM Prompting

---

## Out of Scope (Version 1)

Do NOT implement:

- Authentication
- User accounts
- Multi-tenancy
- Background workers
- Redis
- Streaming responses
- Chat history
- Hybrid search
- Reranking
- Kubernetes
- Docker Swarm
- Microservices

Keep the implementation simple and maintainable.