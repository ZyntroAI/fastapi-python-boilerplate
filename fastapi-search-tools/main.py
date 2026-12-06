# main.py
import numpy as np
import faiss
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from collections import Counter

from documents import DOCUMENTS

app = FastAPI(title="Search Tools API")

# ---------- Global state ----------
model: SentenceTransformer = None
index: faiss.IndexFlatIP = None
doc_vectors: np.ndarray = None
id_to_doc: dict = {}


# ---------- Startup: build the index ----------
@app.on_event("startup")
def build_index():
    global model, index, doc_vectors, id_to_doc

    print("Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    print(f"Embedding {len(DOCUMENTS)} documents...")
    texts = [f"{d['title']}. {d['text']}" for d in DOCUMENTS]
    embeddings = model.encode(texts, normalize_embeddings=True)
    doc_vectors = np.array(embeddings).astype("float32")

    # Inner product on normalized vectors == cosine similarity
    dim = doc_vectors.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(doc_vectors)

    id_to_doc = {d["id"]: d for d in DOCUMENTS}
    print(f"Index built with {index.ntotal} documents.")


# ---------- Request models ----------
class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class AskRequest(BaseModel):
    question: str
    top_k: int = 3


class ClassifyRequest(BaseModel):
    text: str
    top_k: int = 5


class ThresholdRequest(BaseModel):
    threshold: float = 0.95


class SuggestRequest(BaseModel):
    partial: str


class ClusterRequest(BaseModel):
    num_clusters: int = 5


# ---------- Tool 1: /search ----------
@app.post("/search")
def search(req: SearchRequest):
    q_vec = model.encode([req.query], normalize_embeddings=True).astype("float32")
    scores, ids = index.search(q_vec, req.top_k)
    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx == -1:
            continue
        doc = id_to_doc[int(idx)]
        results.append({
            "id": doc["id"],
            "title": doc["title"],
            "text": doc["text"],
            "score": float(score),
        })
    return {"query": req.query, "results": results}


# ---------- Tool 2: /ask (RAG) ----------
@app.post("/ask")
async def ask(req: AskRequest):
    q_vec = model.encode([req.question], normalize_embeddings=True).astype("float32")
    scores, ids = index.search(q_vec, req.top_k)
    context_docs = [id_to_doc[int(i)] for i in ids[0] if i != -1]

    context = "\n\n".join(
        f"[{d['id']}] {d['title']}: {d['text']}" for d in context_docs
    )
    prompt = (
        f"Answer the question using only the context below. "
        f"Cite sources by their [id].\n\n"
        f"Context:\n{context}\n\nQuestion: {req.question}\nAnswer:"
    )

    # Replace this block with a real LLM call (OpenAI, Ollama, etc.)
    answer = f"[STUB] Based on documents {[d['id'] for d in context_docs]}, " \
             f"here is a placeholder answer to: {req.question}"

    return {
        "question": req.question,
        "answer": answer,
        "sources": [d["id"] for d in context_docs],
        "prompt_preview": prompt[:300] + "...",
    }


# ---------- Tool 3: /classify (k-NN tagging) ----------
@app.post("/classify")
def classify(req: ClassifyRequest):
    q_vec = model.encode([req.text], normalize_embeddings=True).astype("float32")
    scores, ids = index.search(q_vec, req.top_k)

    # Derive "tags" from the first word of each neighbor's title
    neighbor_tags = []
    for i in ids[0]:
        if i == -1:
            continue
        title = id_to_doc[int(i)]["title"]
        neighbor_tags.append(title.split()[0].lower())

    tag_counts = Counter(neighbor_tags)
    total = sum(tag_counts.values()) or 1
    suggestions = [
        {"tag": tag, "confidence": round(count / total, 2)}
        for tag, count in tag_counts.most_common()
    ]
    return {"text": req.text, "suggested_tags": suggestions}


# ---------- Tool 4: /similar/{doc_id} ----------
@app.get("/similar/{doc_id}")
def similar(doc_id: int, top_k: int = 5):
    if doc_id not in id_to_doc:
        raise HTTPException(status_code=404, detail="Document not found")

    vec = doc_vectors[doc_id:doc_id + 1]
    # Search top_k + 1 to exclude the document itself
    scores, ids = index.search(vec, top_k + 1)

    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx == -1 or int(idx) == doc_id:
            continue
        doc = id_to_doc[int(idx)]
        results.append({
            "id": doc["id"],
            "title": doc["title"],
            "score": float(score),
        })
    return {"source_id": doc_id, "similar": results[:top_k]}


# ---------- Tool 5: /duplicates ----------
@app.post("/duplicates")
def duplicates(req: ThresholdRequest):
    scores, ids = index.search(doc_vectors, len(DOCUMENTS))

    seen = set()
    groups = []
    for row_scores, row_ids in zip(scores, ids):
        for score, idx in zip(row_scores, row_ids):
            if idx == -1 or score < req.threshold:
                continue
            pair = tuple(sorted((int(idx), int(idx))))
            # Build duplicate pairs; avoid self-matches
            # We use the outer loop doc id via row index later
        # handled below

    # Simpler: build pairs
    pairs = set()
    for i, (row_scores, row_ids) in enumerate(zip(scores, ids)):
        for score, idx in zip(row_scores, row_ids):
            idx = int(idx)
            if idx == -1 or idx == i or score < req.threshold:
                continue
            pairs.add(tuple(sorted((i, idx))))

    for a, b in pairs:
        groups.append({
            "doc_a": {"id": a, "title": id_to_doc[a]["title"]},
            "doc_b": {"id": b, "title": id_to_doc[b]["title"]},
        })
    return {"threshold": req.threshold, "duplicate_pairs": groups}


# ---------- Tool 6: /suggest ----------
@app.post("/suggest")
def suggest(req: SuggestRequest):
    q_vec = model.encode([req.partial], normalize_embeddings=True).astype("float32")
    scores, ids = index.search(q_vec, 5)

    suggestions = []
    for score, idx in zip(scores[0], ids[0]):
        if idx == -1:
            continue
        suggestions.append(id_to_doc[int(idx)]["title"])
    return {"partial": req.partial, "suggestions": suggestions}


# ---------- Tool 7: /clusters ----------
@app.post("/clusters")
def clusters(req: ClusterRequest):
    n = min(req.num_clusters, len(DOCUMENTS))
    km = KMeans(n_clusters=n, random_state=42, n_init=10)
    labels = km.fit_predict(doc_vectors)

    grouped = {}
    for doc, label in zip(DOCUMENTS, labels):
        grouped.setdefault(int(label), []).append({
            "id": doc["id"],
            "title": doc["title"],
        })
    return {"num_clusters": n, "clusters": grouped}