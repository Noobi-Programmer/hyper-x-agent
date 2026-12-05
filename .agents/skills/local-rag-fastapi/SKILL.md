---
name: local-rag-fastapi
description: Builds a $0-tier local RAG API using Ollama (nomic-embed-text + local chat model), ChromaDB persistent vector store, and FastAPI.
---

# Local $0-Tier RAG API (Ollama + ChromaDB + FastAPI)

## 1. Local Models (`http://localhost:11434`)
```bash
ollama pull nomic-embed-text
ollama pull qwen2.5:0.5b
pip install fastapi uvicorn chromadb ollama
```

## 2. Ingest Pipeline (`build_knowledge_base.py`)
1. Read source documents and split cleanly by paragraph (`\n\n`) or semantic chunk.
2. Initialize `chromadb.PersistentClient(path="./chroma_db")` with `OllamaEmbeddingFunction(model_name="nomic-embed-text")`.
3. Upsert chunks with stable IDs and source metadata.

## 3. Retrieve -> Augment -> Generate (`main.py`)
1. Expose `@app.get("/ask")` accepting `question: str`.
2. **Retrieve:** `collection.query(query_texts=[question], n_results=2)`.
3. **Augment:** Inject retrieved chunks into the system prompt with a strict grounding rule (*answer only from provided context; say "Not in context" otherwise*).
4. **Generate:** Call `ollama.chat(model="qwen2.5:0.5b", ...)` and return `{ question, answer, context_used }`.
