import json
from langchain_core.tools import tool


@tool
async def query_pdf_rag(query: str, collection_name: str = "agentra_docs", top_k: int = 4) -> str:
    """Query the Qdrant vector store for relevant PDF document chunks with source citations."""
    try:
        from config.vectorDB import get_vector_store

        store = get_vector_store(collection_name=collection_name)
        docs = store.similarity_search(query, k=max(1, min(int(top_k or 4), 10)))
        chunks = [
            {
                "content": (d.page_content or "")[:600],
                "metadata": d.metadata or {},
            }
            for d in docs
        ]
        return json.dumps({"ok": True, "query": query, "chunks": chunks})
    except Exception as err:
        return json.dumps({"ok": False, "query": query, "error": str(err), "chunks": []})
