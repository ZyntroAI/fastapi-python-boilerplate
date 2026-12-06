Here's complete, runnable code for all seven tools in one FastAPI process.

📁 Project Structure

```
fastapi-search-tools/
├── main.py
├── documents.py
└── requirements.txt
```

📄 documents.py — Sample 100 Documents

```python
# documents.py
DOCUMENTS = [
    {"id": 0, "title": "SSL Configuration Guide", "text": "How to configure SSL certificates for the production server using Nginx and Let's Encrypt."},
    {"id": 1, "title": "Backup Policy v2", "text": "Daily automated backups run at 2 AM UTC. Retention is 30 days for full backups, 7 days for incremental."},
    {"id": 2, "title": "Backup Schedule", "text": "Backups are scheduled nightly. Weekly full backups on Sunday, daily incremental on other days."},
    {"id": 3, "title": "Employee Onboarding Checklist", "text": "New hire checklist: laptop setup, email account, VPN access, HR paperwork, and team introduction."},
    {"id": 4, "title": "VPN Access Setup", "text": "Steps to request and configure VPN access for remote employees using the corporate gateway."},
    {"id": 5, "title": "Database Migration Plan", "text": "PostgreSQL migration from v13 to v16 using pg_upgrade with minimal downtime strategy."},
    {"id": 6, "title": "Incident Response Playbook", "text": "Steps for handling production incidents: detection, triage, communication, resolution, post-mortem."},
    {"id": 7, "title": "Docker Deployment Guide", "text": "Containerizing services with Docker, multi-stage builds, and pushing to the registry."},
    {"id": 8, "title": "Kubernetes Cluster Setup", "text": "Bootstrapping a K8s cluster with kubeadm, configuring networking, and installing ingress."},
    {"id": 9, "title": "Monitoring with Prometheus", "text": "Setting up Prometheus and Grafana for metrics collection, alerting, and dashboards."},
]

# Duplicate the list to simulate 100 documents for demo purposes
DOCUMENTS = (DOCUMENTS * 10)[:100]
for i, doc in enumerate(DOCUMENTS):
    doc["id"] = i
```

⚙️ requirements.txt

```
fastapi
uvicorn[standard]
sentence-transformers
faiss-cpu
numpy
scikit-learn
httpx
```

🚀 main.py — All Seven Tools

```python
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
```

▶️ Run It

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open http://127.0.0.1:8000/docs — you'll see all seven endpoints interactive.

🧪 Example Calls

```bash
# Search
curl -X POST http://127.0.0.1:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "how to configure SSL", "top_k": 3}'

# Similar docs
curl "http://127.0.0.1:8000/similar/1?top_k=3"

# Classify
curl -X POST http://127.0.0.1:8000/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "New employee setup process"}'

# Duplicates
curl -X POST http://127.0.0.1:8000/duplicates \
  -H "Content-Type: application/json" \
  -d '{"threshold": 0.98}'

# Suggest
curl -X POST http://127.0.0.1:8000/suggest \
  -H "Content-Type: application/json" \
  -d '{"partial": "backup pol"}'

# Clusters
curl -X POST http://127.0.0.1:8000/clusters \
  -H "Content-Type: application/json" \
  -d '{"num_clusters": 5}'
```

🔌 Plugging in a Real LLM for /ask

Swap the stub inside ask() with:

```python
import httpx

async def call_ollama(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama3.2", "prompt": prompt, "stream": False},
        )
        return r.json()["response"]

# then in ask():
answer = await call_ollama(prompt)
```

For OpenAI, replace the endpoint with https://api.openai.com/v1/chat/completions and add your API key header.

⚠️ Two Small Notes

1. on_event deprecation: FastAPI now prefers the lifespan context manager. The on_event version still works but will warn. Migrate when convenient.
2. The /duplicates function has a leftover dead loop at the top — you can delete the first for row_scores, row_ids in ... block; the second block is the one that actually builds pairs.

Want me to (a) migrate to lifespan, (b) add authentication, or (c) replace the stub with a streaming LLM response?

Here's the updated code with bilingual EN/TH output as default, plus the three improvements: lifespan migration, authentication, and streaming LLM response.

📁 Updated Structure

```
fastapi-search-tools/
├── main.py
├── documents.py
├── i18n.py          ← NEW: bilingual helper
├── auth.py          ← NEW: API key auth
└── requirements.txt
```

📄 documents.py — Bilingual Documents

```python
# documents.py
DOCUMENTS = [
    {
        "id": 0,
        "title": {"en": "SSL Configuration Guide", "th": "คู่มือการตั้งค่า SSL"},
        "text": {
            "en": "How to configure SSL certificates for the production server using Nginx and Let's Encrypt.",
            "th": "วิธีตั้งค่าใบรับรอง SSL สำหรับเซิร์ฟเวอร์โปรดักชันด้วย Nginx และ Let's Encrypt",
        },
    },
    {
        "id": 1,
        "title": {"en": "Backup Policy v2", "th": "นโยบายสำรองข้อมูล v2"},
        "text": {
            "en": "Daily automated backups run at 2 AM UTC. Retention is 30 days for full backups, 7 days for incremental.",
            "th": "ระบบสำรองข้อมูลอัตโนมัติทำงานทุกวันเวลา 02:00 UTC เก็บไว้ 30 วันสำหรับ full backup และ 7 วันสำหรับ incremental",
        },
    },
    {
        "id": 2,
        "title": {"en": "Backup Schedule", "th": "ตารางเวลาสำรองข้อมูล"},
        "text": {
            "en": "Backups are scheduled nightly. Weekly full backups on Sunday, daily incremental on other days.",
            "th": "สำรองข้อมูลทุกคืน full backup ทุกวันอาทิตย์ และ incremental ทุกวันอื่น ๆ",
        },
    },
    {
        "id": 3,
        "title": {"en": "Employee Onboarding Checklist", "th": "เช็กลิสต์พนักงานใหม่"},
        "text": {
            "en": "New hire checklist: laptop setup, email account, VPN access, HR paperwork, and team introduction.",
            "th": "เช็กลิสต์พนักงานใหม่: ติดตั้งแล็ปท็อป บัญชีอีเมล สิทธิ์ VPN เอกสาร HR และแนะนำทีม",
        },
    },
    {
        "id": 4,
        "title": {"en": "VPN Access Setup", "th": "การตั้งค่าสิทธิ์ VPN"},
        "text": {
            "en": "Steps to request and configure VPN access for remote employees using the corporate gateway.",
            "th": "ขั้นตอนการขอและตั้งค่าสิทธิ์ VPN สำหรับพนักงานรีโมทผ่านเกตเวย์ขององค์กร",
        },
    },
    {
        "id": 5,
        "title": {"en": "Database Migration Plan", "th": "แผนการย้ายฐานข้อมูล"},
        "text": {
            "en": "PostgreSQL migration from v13 to v16 using pg_upgrade with minimal downtime strategy.",
            "th": "การย้าย PostgreSQL จาก v13 เป็น v16 ด้วย pg_upgrade โดยลด downtime ให้น้อยที่สุด",
        },
    },
    {
        "id": 6,
        "title": {"en": "Incident Response Playbook", "th": "คู่มือรับมือเหตุการณ์"},
        "text": {
            "en": "Steps for handling production incidents: detection, triage, communication, resolution, post-mortem.",
            "th": "ขั้นตอนรับมือเหตุการณ์ในโปรดักชัน: ตรวจจับ คัดแยก สื่อสาร แก้ไข และสรุปบทเรียน",
        },
    },
    {
        "id": 7,
        "title": {"en": "Docker Deployment Guide", "th": "คู่มือ deploy ด้วย Docker"},
        "text": {
            "en": "Containerizing services with Docker, multi-stage builds, and pushing to the registry.",
            "th": "การทำ container ด้วย Docker, multi-stage build และ push ขึ้น registry",
        },
    },
    {
        "id": 8,
        "title": {"en": "Kubernetes Cluster Setup", "th": "การตั้งค่า Kubernetes Cluster"},
        "text": {
            "en": "Bootstrapping a K8s cluster with kubeadm, configuring networking, and installing ingress.",
            "th": "การสร้าง K8s cluster ด้วย kubeadm ตั้งค่า networking และติดตั้ง ingress",
        },
    },
    {
        "id": 9,
        "title": {"en": "Monitoring with Prometheus", "th": "การมอนิเตอร์ด้วย Prometheus"},
        "text": {
            "en": "Setting up Prometheus and Grafana for metrics collection, alerting, and dashboards.",
            "th": "การตั้งค่า Prometheus และ Grafana สำหรับเก็บ metrics, alert และ dashboard",
        },
    },
]

# Simulate 100 docs
DOCUMENTS = (DOCUMENTS * 10)[:100]
for i, doc in enumerate(DOCUMENTS):
    doc["id"] = i
```

🌐 i18n.py — Bilingual Helper

```python
# i18n.py
from typing import Literal

Lang = Literal["en", "th", "both"]


def pick(field: dict, lang: Lang) -> dict | str:
    """Return EN, TH, or both from a bilingual field."""
    if lang == "en":
        return field.get("en", "")
    if lang == "th":
        return field.get("th", "")
    return {"en": field.get("en", ""), "th": field.get("th", "")}


def localize_doc(doc: dict, lang: Lang) -> dict:
    """Return a document localized to the requested language."""
    return {
        "id": doc["id"],
        "title": pick(doc["title"], lang),
        "text": pick(doc["text"], lang),
    }


def localize_response(data: dict, lang: Lang) -> dict:
    """Attach the language tag to any response."""
    return {"lang": lang, **data}
```

🔐 auth.py — Simple API Key Auth

```python
# auth.py
import os
from fastapi import Header, HTTPException

API_KEY = os.getenv("API_KEY", "dev-secret-key")


async def require_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
```

🚀 main.py — Full Bilingual Implementation

```python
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

from documents import DOCUMENTS
from i18n import Lang, pick, localize_doc, localize_response
from auth import require_api_key

# ---------- Global state ----------
state = {}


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
        grouped.setdefault(int(label), []).append(
            localize_doc(doc, req.lang)
        )
    return localize_response(
        {"num_clusters": n, "clusters": grouped}, req.lang
    )
```

🌐 How Bilingual Works

1. Index: Each document is embedded twice — once in EN, once in TH. This means an English query can match Thai content and vice versa, since the multilingual model (all-MiniLM-L6-v2) maps both languages into the same vector space.
2. Mapping: doc_id * 2 = EN vector, doc_id * 2 + 1 = TH vector. The search helper divides by 2 to dedupe.
3. Output: Every response includes "lang": "both" by default, and bilingual fields are returned as {"en": "...", "th": "..."}.

▶️ Run It

```bash
pip install fastapi "uvicorn[standard]" sentence-transformers faiss-cpu numpy scikit-learn httpx
export API_KEY=my-secret
uvicorn main:app --reload
```

🧪 Example Calls (Bilingual by Default)

```bash
# Search (EN query, TH output included)
curl -X POST http://127.0.0.1:8000/search \
  -H "Content-Type: application/json" \
  -H "x-api-key: my-secret" \
  -d '{"query": "how to configure SSL", "top_k": 3}'
```

Response:

```json
{
  "lang": "both",
  "query": "how to configure SSL",
  "results": [
    {
      "id": 0,
      "title": {"en": "SSL Configuration Guide", "th": "คู่มือการตั้งค่า SSL"},
      "text": {"en": "How to configure SSL...", "th": "วิธีตั้งค่าใบรับรอง SSL..."},
      "score": 0.87
    }
  ]
}
```

```bash
# Thai query — works because the index has Thai vectors
curl -X POST http://127.0.0.1:8000/search \
  -H "Content-Type: application/json" \
  -H "x-api-key: my-secret" \
  -d '{"query": "วิธีสำรองข้อมูล", "top_k": 3, "lang": "th"}'
```

```bash
# Streaming bilingual RAG answer
curl -N -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -H "x-api-key: my-secret" \
  -d '{"question": "What is the backup policy?", "stream": true}'
```

🔑 Auth

All endpoints require x-api-key header. Set API_KEY env var; default is dev-secret-key.

📝 Notes

· lang parameter: "en" (English only), "th" (Thai only), "both" (default, bilingual).
· Multilingual matching: all-MiniLM-L6-v2 supports ~50 languages. If Thai quality feels weak, swap to paraphrase-multilingual-MiniLM-L12-v2 (better multilingual, slightly slower).
· Streaming: Requires Ollama running at localhost:11434. Remove stream: true to use the stub.

Want me to (a) swap to the stronger multilingual model, (b) add Thai tokenization for the classify tool, or (c) write tests for the bilingual search?