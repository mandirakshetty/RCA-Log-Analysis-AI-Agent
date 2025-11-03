# src/embed_and_retrieve.py
import os, json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"   # fast prototype model
MODEL = SentenceTransformer(MODEL_NAME)
DATA_DIR = "data"
EVENTS_IN = os.path.join(DATA_DIR, "events.jsonl")
KB_IN = os.path.join(DATA_DIR, "kb.json")
EVENT_INDEX = os.path.join(DATA_DIR, "events.index")
KB_INDEX = os.path.join(DATA_DIR, "kb.index")
EVENT_MAP = os.path.join(DATA_DIR, "events_map.json")
KB_MAP = os.path.join(DATA_DIR, "kb_map.json")

def load_events(path=EVENTS_IN):
    ev = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            ev.append(json.loads(line))
    return ev

def build_index(embs, out_path):
    dim = embs.shape[1]
    idx = faiss.IndexFlatIP(dim)
    faiss.normalize_L2(embs)
    idx.add(embs)
    faiss.write_index(idx, out_path)
    return idx

def create_indexes():
    os.makedirs(DATA_DIR, exist_ok=True)
    # events
    events = load_events()
    print(f"[embed] Loaded {len(events)} events")
    event_texts = []
    for e in events:
        pieces = [e.get("parsed_message") or "", e.get("raw_message") or "", e.get("component") or ""]
        event_texts.append(" | ".join([p for p in pieces if p]))
    ev_embs = MODEL.encode(event_texts, convert_to_numpy=True, show_progress_bar=True)
    faiss.normalize_L2(ev_embs)
    build_index(ev_embs, EVENT_INDEX)
    with open(EVENT_MAP, "w", encoding="utf-8") as fo:
        json.dump(events, fo, indent=2, ensure_ascii=False)
    print(f"[embed] events index saved to {EVENT_INDEX}")

    # KB
    with open(KB_IN, "r", encoding="utf-8") as f:
        kb = json.load(f)
    print(f"[embed] Loaded {len(kb)} KB entries")
    kb_texts = [k["error"] + " | " + k["fix"] for k in kb]
    kb_embs = MODEL.encode(kb_texts, convert_to_numpy=True, show_progress_bar=True)
    faiss.normalize_L2(kb_embs)
    build_index(kb_embs, KB_INDEX)
    with open(KB_MAP, "w", encoding="utf-8") as fo:
        json.dump(kb, fo, indent=2, ensure_ascii=False)
    print(f"[embed] kb index saved to {KB_INDEX}")

# Retrieval helpers
def _load_index_and_map(index_path, map_path):
    idx = faiss.read_index(index_path)
    with open(map_path, "r", encoding="utf-8") as f:
        mapping = json.load(f)
    return idx, mapping

def embed_query(text):
    q = MODEL.encode([text], convert_to_numpy=True)
    faiss.normalize_L2(q)
    return q

def retrieve_events(query, top_k=5):
    idx, mapping = _load_index_and_map(EVENT_INDEX, EVENT_MAP)
    q = embed_query(query)
    D, I = idx.search(q, top_k)
    res = []
    for dist, i in zip(D[0], I[0]):
        e = mapping[i]
        res.append({"event_id": e["event_id"], "component": e["component"], "timestamp": e["timestamp_utc"], "raw_message": e["raw_message"], "parsed_message": e["parsed_message"], "error_code": e["error_code"], "score": float(dist)})
    return res

def retrieve_kb(query, top_k=5):
    idx, mapping = _load_index_and_map(KB_INDEX, KB_MAP)
    q = embed_query(query)
    D, I = idx.search(q, top_k)
    res = []
    for dist, i in zip(D[0], I[0]):
        k = mapping[i]
        res.append({"id": k["id"], "error": k["error"], "fix": k["fix"], "version": k["version"], "score": float(dist)})
    return res

if __name__ == "__main__":
    create_indexes()
    print("Indexes created. Try calling retrieve_events/retrieve_kb in other scripts.")
