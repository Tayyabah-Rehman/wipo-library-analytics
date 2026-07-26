"""
Stage 3: Information retrieval
Maps to WIPO WKC duty around "discoverability" and the "information
retrieval" library keyword.

Builds a semantic search index over the cleaned metadata records using
ChromaDB + sentence-transformer embeddings, so users can query in
natural language (e.g. "patent statistics in developing countries")
instead of relying on exact keyword matches.
"""

import sqlite3
import chromadb
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "library.db"
CHROMA_DIR = Path(__file__).resolve().parent.parent / "data" / "chroma"


def load_clean_records():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT record_id, title, creator, subject, citation_count FROM clean_records")
    rows = cur.fetchall()
    conn.close()
    return rows


def build_index(collection_name: str = "library_records"):
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    # Recreate collection each run to keep the index in sync with metadata_management output
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
    collection = client.create_collection(collection_name)

    rows = load_clean_records()
    ids, docs, metadatas = [], [], []
    for record_id, title, creator, subject, citation_count in rows:
        ids.append(str(record_id))
        docs.append(f"{title}. Subject: {subject}. Author(s): {creator}.")
        metadatas.append({"title": title, "subject": subject, "citation_count": citation_count})

    if ids:
        collection.add(ids=ids, documents=docs, metadatas=metadatas)
    print(f"Indexed {len(ids)} records into Chroma collection '{collection_name}'")
    return collection


def search(query: str, n_results: int = 5, collection_name: str = "library_records"):
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_collection(collection_name)
    results = collection.query(query_texts=[query], n_results=n_results)
    return results


if __name__ == "__main__":
    build_index()
    demo = search("patent statistics developing countries")
    for doc, meta in zip(demo["documents"][0], demo["metadatas"][0]):
        print(f"- {meta['title']} (subject: {meta['subject']}, citations: {meta['citation_count']})")
