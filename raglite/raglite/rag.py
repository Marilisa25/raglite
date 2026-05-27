"""Blueprint con le route dell'applicazione RAGlite."""

from datatime import datatime,timezone
from flask import Blueprint,jsonify,request,current_app

from raglite import db
from raglite.chunking  import chunk_text
from raglite.embedding import embed_text, vector_to_blob

bp = Blueprint("rag", __name__)  # TODO: dai un nome al blueprint (sarà il prefisso in url_for)


@bp.get("/api/health")  # TODO: scegli il decoratore HTTP e l'URL dell'endpoint (vedi "Risultati attesi")
def health():
    """Endpoint di verifica: l'app è in piedi?"""
    return jsonify({"ok": True, "version": "stub"})  # TODO: usa la funzione Flask che serializza in JSON

@bp.get("/api/stats")
def stats():
    """Conta gli elementi indicizzati nel database."""
    conn = db.get_db()
    docs_row = conn.execute("SELECT COUNT(*) AS n FROM documents").fetchone()
    chunks_row = conn.execute("SELECT COUNT(*) AS n FROM chunks").fetchone()
    emb_row = conn.execute("SELECT COUNT(*) AS n FROM embeddings").fetchone()
    return jsonify({
        "chunks_indexed": int(chunks_row["n"]),
        "docs_indexed": int(docs_row["n"]),
        "embeddings_indexed": int(emb_row["n"]),
    })
@bp.post("/api/ingest")
def ingest():
    """Indicizza un documento nella sessione di default."""
    payload = request.get_json(silent=True) or {}
    title = (payload.get("title") or "").strip()
    text = (payload.get("text") or "").strip()

    if not text:
        return {"error": "text is required"}, 400

    if not title:
        now = datetime.now(timezone.utc).isoformat()
        title = f"doc-{now}"

    conn = db.get_db()

    session_row = conn.execute(
        "SELECT id FROM sessions WHERE name = ?",
        ("Default Session",)
    ).fetchone()

    if not session_row:
        return {"error": "default session not found"}, 500

    session_id = session_row["id"]

    doc_cursor = conn.execute(
        "INSERT INTO documents (session_id, title) VALUES (?, ?)",
        (session_id, title)
    )
    document_id = doc_cursor.lastrowid

    size = current_app.config["RAG_CHUNK_SIZE"]
    overlap = current_app.config["RAG_CHUNK_OVERLAP"]

    chunks = chunk_text(text, size, overlap)

    chunk_count = 0
    embed_count = 0

    for idx, chunk_text_value in chunks:
        chunk_cursor = conn.execute(
            "INSERT INTO chunks (document_id, chunk_index, text) VALUES (?, ?, ?)",
            (document_id, idx, chunk_text_value)
        )
        chunk_id = chunk_cursor.lastrowid
        chunk_count += 1

        vector = embed_text(chunk_text_value)
        blob = vector_to_blob(vector)

        conn.execute(
            "INSERT INTO embeddings (chunk_id, vector) VALUES (?, ?)",
            (chunk_id, blob)
        )
        embed_count += 1

    conn.commit()

    return {
        "title": title,
        "document_id": document_id,
        "chunks_indexed": chunk_count,
        "embeddings_indexed": embed_count,
    }