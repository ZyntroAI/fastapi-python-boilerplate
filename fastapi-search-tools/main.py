# main.py
import json
import numpy as np
import faiss
import httpx
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from collections import Counter
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from documents import DOCUMENTS
from i18n import Lang, pick, localize_doc, localize_response
from auth import require_api_key
python
from reranker import load_reranker, rerank
from config import RERANKER_MODEL

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ... โหลด embedding model + สร้าง FAISS index ...

    print(f"Loading reranker: {RERANKER_MODEL}")
    load_reranker(RERANKER_MODEL)
    print("Reranker ready.")

    yield
    state.clear()
from config import EMBEDDING_MODEL
# ...
state["model"] = SentenceTransformer(EMBEDDING_MODEL)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Loading embedding model...")
    state["model"] = SentenceTransformer("all-MiniLM-L6-v2")

    print(f"Embedding {len(DOCUMENTS)} documents...")
    # Embed BOTH languages so queries in EN or TH both match
    texts = []
    for d in DOCUMENTS:
        texts.append(f"{d['title']['en']}. {d['text']['en']}")
        texts.append(f"{d['title']['th']}. {d['text']['th']}")

    vecs = state["model"].encode(texts, normalize_embeddings=True)
    state["doc_vectors"] = np.array(vecs).astype("float32")

    dim = state["doc_vectors"].shape[1]
    state["index"] = faiss.IndexFlatIP(dim)
    state["index"].add(state["doc_vectors"])

    state["id_to_doc"] = {d["id"]: d for d in DOCUMENTS}
    print(f"Index built with {state['index'].ntotal} bilingual vectors.")
    yield
    state.clear()


app = FastAPI(title="Bilingual Search Tools API", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index():
    return FileResponse("static/index.html")

# ---------- Request models ----------
class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    lang: Lang = "both"


class AskRequest(BaseModel):
    question: str
    top_k: int = 3
    lang: Lang = "both"
    stream: bool = False


class ClassifyRequest(BaseModel):
    text: str
    top_k: int = 5
    lang: Lang = "both"


class ThresholdRequest(BaseModel):
    threshold: float = 0.95
    lang: Lang = "both"


class SuggestRequest(BaseModel):
    partial: str
    lang: Lang = "both"


class ClusterRequest(BaseModel):
    num_clusters: int = 5
    lang: Lang = "both"


# ---------- Helper: dedupe bilingual index hits ----------
def search_docs(query: str, top_k: int):
    """Search and return top_k unique documents (index holds EN+TH)."""
    q_vec = state["model"].encode([query], normalize_embeddings=True).astype("float32")
    # Ask for 2x results, then dedupe by doc id
    scores, ids = state["index"].search(q_vec, top_k * 2)

    seen = set()
    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx == -1:
            continue
        doc_id = int(idx) // 2  # two vectors per doc
        if doc_id in seen:
            continue
        seen.add(doc_id)
        results.append((float(score), doc_id))
        if len(results) >= top_k:
            break
    return results


# ---------- Tool 1: /search ----------
@app.post("/search", dependencies=[Depends(require_api_key)])
def search(req: SearchRequest):
    hits = search_docs(req.query, req.top_k)
    results = []
    for score, doc_id in hits:
        doc = localize_doc(state["id_to_doc"][doc_id], req.lang)
        doc["score"] = score
        results.append(doc)
    return localize_response({"query": req.query, "results": results}, req.lang)


# ---------- Tool 2: /ask (RAG, with optional streaming) ----------
async def call_ollama_stream(prompt: str):
    async with httpx.AsyncClient(timeout=120) as client:
        async with client.stream(
            "POST",
            "http://localhost:11434/api/generate",
            json={"model": "llama3.2", "prompt": prompt, "stream": True},
        ) as r:
            async for line in r.aiter_lines():
                if not line.strip():
                    continue
                try:
                    chunk = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "response" in chunk:
                    yield chunk["response"]


@app.post("/ask", dependencies=[Depends(require_api_key)])
async def ask(req: AskRequest):
    hits = search_docs(req.question, req.top_k)
    context_docs = [state["id_to_doc"][doc_id] for _, doc_id in hits]

    context = "\n\n".join(
        f"[{d['id']}] EN: {d['title']['en']} — {d['text']['en']}\n"
        f"[{d['id']}] TH: {d['title']['th']} — {d['text']['th']}"
        for d in context_docs
    )

    instruction = (
        "Answer the question in both English and Thai. "
        "Format:\nEN: <english answer>\nTH: <คำตอบภาษาไทย>\n"
        "Use only the context below and cite [id]."
    )
    prompt = f"{instruction}\n\nContext:\n{context}\n\nQuestion: {req.question}\nAnswer:"

    if req.stream:
        return StreamingResponse(
            call_ollama_stream(prompt), media_type="text/plain"
        )

    # Non-streaming stub (replace with real LLM call)
    answer = {
        "en": f"[STUB] Based on docs {[d['id'] for d in context_docs]}, here is the English answer.",
        "th": f"[STUB] อ้างอิงจากเอกสาร {[d['id'] for d in context_docs]} นี่คือคำตอบภาษาไทย",
    }
    sources = [
        {"id": d["id"], "title": pick(d["title"], req.lang)}
        for d in context_docs
    ]
    return localize_response(
        {"question": req.question, "answer": answer, "sources": sources},
        req.lang,
    )


# ---------- Tool 3: /classify ----------
@app.post("/classify", dependencies=[Depends(require_api_key)])
def classify(req: ClassifyRequest):
    hits = search_docs(req.text, req.top_k)
    neighbor_tags = []
    for _, doc_id in hits:
        title = state["id_to_doc"][doc_id]["title"]
        neighbor_tags.append(pick(title, req.lang).split()[0].lower())

    counts = Counter(neighbor_tags)
    total = sum(counts.values()) or 1
    suggestions = [
        {"tag": tag, "confidence": round(c / total, 2)}
        for tag, c in counts.most_common()
    ]
    return localize_response(
        {"text": req.text, "suggested_tags": suggestions}, req.lang
    )


# ---------- Tool 4: /similar/{doc_id} ----------
@app.get("/similar/{doc_id}", dependencies=[Depends(require_api_key)])
def similar(doc_id: int, top_k: int = 5, lang: Lang = "both"):
    if doc_id not in state["id_to_doc"]:
        raise HTTPException(status_code=404, detail="Document not found")

    # doc's EN vector is at index doc_id*2
    vec = state["doc_vectors"][doc_id * 2: doc_id * 2 + 1]
    scores, ids = state["index"].search(vec, top_k * 2 + 2)

    results = []
    seen = {doc_id}
    for score, idx in zip(scores[0], ids[0]):
        if idx == -1:
            continue
        other_id = int(idx) // 2
        if other_id in seen:
            continue
        seen.add(other_id)
        doc = localize_doc(state["id_to_doc"][other_id], lang)
        doc["score"] = float(score)
        results.append(doc)
        if len(results) >= top_k:
            break

    return localize_response({"source_id": doc_id, "similar": results}, lang)


# ---------- Tool 5: /duplicates ----------
@app.post("/duplicates", dependencies=[Depends(require_api_key)])
def duplicates(req: ThresholdRequest):
    # Only compare EN vectors to avoid EN↔TH self-matches
    en_vecs = state["doc_vectors"][0::2]
    scores, ids = state["index"].search(en_vecs, len(DOCUMENTS))

    pairs = set()
    for i, (row_scores, row_ids) in enumerate(zip(scores, ids)):
        for score, idx in zip(row_scores, row_ids):
            idx = int(idx)
            if idx == -1 or idx % 2 != 0:
                continue  # only EN vectors
            other = idx // 2
            if other == i or score < req.threshold:
                continue
            pairs.add(tuple(sorted((i, other))))

    groups = []
    for a, b in pairs:
        groups.append({
            "doc_a": localize_doc(state["id_to_doc"][a], req.lang),
            "doc_b": localize_doc(state["id_to_doc"][b], req.lang),
        })
    return localize_response(
        {"threshold": req.threshold, "duplicate_pairs": groups}, req.lang
    )


# ---------- Tool 6: /suggest ----------
@app.post("/suggest", dependencies=[Depends(require_api_key)])
def suggest(req: SuggestRequest):
    hits = search_docs(req.partial, 5)
    suggestions = [
        pick(state["id_to_doc"][doc_id]["title"], req.lang)
        for _, doc_id in hits
    ]
    return localize_response(
        {"partial": req.partial, "suggestions": suggestions}, req.lang
    )


# ---------- Tool 7: /clusters ----------
@app.post("/clusters", dependencies=[Depends(require_api_key)])
def clusters(req: ClusterRequest):
    en_vecs = state["doc_vectors"][0::2]
    n = min(req.num_clusters, len(DOCUMENTS))
    km = KMeans(n_clusters=n, random_state=42, n_init=10)
    labels = km.fit_predict(en_vecs)

    grouped = {}
    for doc, label in zip(DOCUMENTS, labels):
        grouped.setdefault(int(label), []).append({
            "id": doc["id"],
            "title": pick(doc["title"], req.lang),   # ← ให้ title เคารพ lang
        })
    return localize_response(
        {"num_clusters": n, "clusters": grouped}, req.lang
    )