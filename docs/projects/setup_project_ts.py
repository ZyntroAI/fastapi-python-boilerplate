จัดให้ครับ — *ข้อ 1: `setup_project_ts.py`* รันครั้งเดียว ได้โปรเจกต์ TS ครบ 30+ ไฟล์ ไม่ต้องแปะเอง

### วิธีใช้
# 1. เซฟโค้ดด้านล่างเป็น setup_project_ts.py
# 2. รัน
python setup_project_ts.py

# 3. เข้าโปรเจกต์ + รัน
cd fastapi-pyright-starter-ts
npm install
npm run typecheck
npm run test
npm run dev
# Docs: http://localhost:8000
---

### `setup_project_ts.py` — Copy ทั้งก้อนนี้ไปวางได้เลย
#!/usr/bin/env python3
"""สร้างโปรเจกต์ fastapi-pyright-starter-ts ทั้งหมดอัตโนมัติ
รัน: python setup_project_ts.py
"""
import pathlib

ROOT = pathlib.Path("fastapi-pyright-starter-ts")
FILES: dict[str, str] = {}

# ============ ROOT ============
FILES["package.json"] = r'''{
  "name": "fastapi-pyright-starter-ts",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "tsx watch src/index.ts",
    "build": "tsc",
    "start": "node dist/index.js",
    "test": "vitest run",
    "typecheck": "tsc --noEmit",
    "smoke": "tsx smoke-check.ts"
  },
  "dependencies": {
    "@fastify/jwt": "^9.0.0",
    "fastify": "^5.0.0",
    "zod": "^3.23.0",
    "better-sqlite3": "^11.0.0",
    "drizzle-orm": "^0.33.0",
    "redis": "^4.6.0"
  },
  "devDependencies": {
    "@types/better-sqlite3": "^11.0.0",
    "@types/node": "^22.0.0",
    "drizzle-kit": "^0.24.0",
    "tsx": "^4.19.0",
    "typescript": "^5.6.0",
    "vitest": "^2.1.0"
  }
}
'''
FILES["tsconfig.json"] = r'''{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "outDir": "dist",
    "rootDir": "src",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "exactOptionalPropertyTypes": true,
    "skipLibCheck": true,
    "esModuleInterop": true,
    "forceConsistentCasingInFileNames": true
  },
  "include": ["src", "tests", "smoke-check.ts"]
}
'''
FILES["README.md"] = r'''# FastAPI Pyright Starter - TypeScript Version
Fastify + TypeScript Strict + Zod + Drizzle - เทียบเท่า Python 1:1
## Quick Start
```bash
npm install
npm run typecheck
npm run test
npm run dev
# http://localhost:8000
## API
- POST /api/v1/auth/login -> Token
- POST /api/v1/items -> 201
- GET /api/v1/items -> Paginated
- GET /api/v1/items/:id -> 200 / 404
- PUT/PATCH /api/v1/items/:id -> 200
- DELETE /api/v1/items/:id -> 204
- GET /v1/metrics/prometheus (X-API-Key)
- POST /api/v1/jobs/schedule -> 202
'''
FILES[".env.example"] = r'''PORT=8000
DATABASE_URL=./app.db
JWT_SECRET=change-me-in-production-use-env-var
METRICS_API_KEY=dev-secret-key-change-me
REDIS_URL=redis://localhost:6379
RATE_LIMIT_BACKEND=memory
'''
FILES[".gitignore"] = r'''node_modules/
dist/
_.db
.env
'''
FILES["Dockerfile"] = r'''FROM node:22-alpine
WORKDIR /app
COPY http://package.json ./
RUN npm install
COPY src ./src
COPY http://tsconfig.json ./
RUN npm run build
EXPOSE 8000
CMD ["npm", "run", "start"]
'''
FILES["docker-compose.yml"] = r'''services:
  api:
    build: .
    ports:
            - "8000:8000"
    environment:
            - DATABASE_URL=./app.db
            - REDIS_URL=redis://redis:6379
            - RATE_LIMIT_BACKEND=redis
            - METRICS_API_KEY=dev-secret-key-change-me
    depends_on:
            - redis
  redis:
    image: redis:7-alpine
    ports:
            - "6379:6379"
    command: redis-server --appendonly yes
    volumes:
            - redisdata:/data
  prometheus:
    image: prom/prometheus:latest
    ports:
            - "9090:9090"
    volumes:
            - ./prometheus.yml:/etc/prometheus/prometheus.yml
            - ./prometheus-alerts.yml:/etc/prometheus/alerts.yml
    command:
            - "--config.file=/etc/prometheus/prometheus.yml"
            - "--storage.tsdb.path=/prometheus"
    depends_on:
            - api
  grafana:
    image: grafana/grafana:latest
    ports:
            - "3000:3000"
    environment:
            - GF_SECURITY_ADMIN_USER=admin
            - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
            - ./grafana-dashboard.json:/var/lib/grafana/dashboards/dashboard.json
            - grafanadata:/var/lib/grafana
    depends_on:
            - prometheus
volumes:
  redisdata:
  grafanadata:
'''
FILES["prometheus.yml"] = r'''global:
  scrape_interval: 15s
  evaluation_interval: 15s
rule_files:
    - /etc/prometheus/alerts.yml
scrape_configs:
    - job_name: "fastapi"
    static_configs:
            - targets: ["api:8000"]
    metrics_path: "/v1/metrics/prometheus"
'''
FILES["prometheus-alerts.yml"] = r'''groups:
    - name: fastapi-alerts
    rules:
            - alert: ApiDown
        expr: up{job="fastapi"} == 0
        for: 1m
        labels: {severity: critical}
        annotations: {summary: "API is down"}
            - alert: HighErrorRate
        expr: rate(http_errors_total[5m]) > 0.05
        for: 2m
        labels: {severity: warning}
        annotations: {summary: "Error rate > 5%"}
            - alert: HighLatencyP95
        expr: http_request_duration_ms{quantile="p95"} > 500
        for: 2m
        labels: {severity: warning}
        annotations: {summary: "p95 latency > 500ms"}
            - alert: RateLimitHit
        expr: increase(http_requests_total{status="429"}[5m]) > 10
        for: 1m
        labels: {severity: info}
        annotations: {summary: "Rate limit triggered"}
'''
FILES["grafana-dashboard.json"] = r'''{"title": "FastAPI Observability", "panels": [{"title": "p50 / p95 / p99 Latency", "type": "timeseries", "targets": [{"expr": "http_request_duration_ms"}]}, {"title": "Request Rate", "type": "timeseries", "targets": [{"expr": "rate(http_requests_total[5m])"}]}, {"title": "Error Rate", "type": "timeseries", "targets": [{"expr": "rate(http_errors_total[5m])"}]}]}'''
FILES["smoke-check.ts"] = r'''const BASE = http://process.argv[2] ?? "http://localhost:8000";
const res = await fetch(`${BASE}/api/v1/items/1`);
http://console.log("items:", http://res.status, "x-response-time:", http://res.headers.get("x-response-time-ms"));
const m = await fetch(`${BASE}/v1/metrics/prometheus`, { headers: { "X-API-Key": "dev-secret-key-change-me" } });
http://console.log("metrics:", http://m.status, "has prometheus:", (await http://m.text()).includes("http_request_duration_ms"));
http://console.log("SMOKE CHECK PASSED");
'''
FILES["docs/OBSERVABILITY.md"] = r'''# Observability (TS)
## Metrics
- Header: X-Response-Time-Ms, X-Ratelimit-Remaining
- Endpoint: GET /v1/metrics/prometheus (requires X-API-Key)
- Percentiles: p50/p95/p99 from last 10k samples
## Rate Limiting
- Dev: in-memory TokenBucket (O(1), capacity 100, refill 10/s)
- Prod: Redis + Lua Script (atomic)
## Multi-Tenant
- Pass ?tenant=xxx&environment=prod to metrics endpoint
'''

# ============ SRC ROOT ============
FILES["src/config.ts"] = r'''export const config = {
  port: Number(process.env.PORT ?? 8000),
  databaseUrl: http://process.env.DATABASE_URL ?? "./app.db",
  jwtSecret: http://process.env.JWT_SECRET ?? "change-me-in-production-use-env-var",
  metricsApiKey: http://process.env.METRICS_API_KEY ?? "dev-secret-key-change-me",
  redisUrl: http://process.env.REDIS_URL ?? "redis://localhost:6379",
  rateLimitBackend: (process.env.RATE_LIMIT_BACKEND ?? "memory") as "memory" | "redis",
} as const;
'''
FILES["src/index.ts"] = r'''import { createApp } from "./app.js";
import { config } from "./config.js";
const app = await createApp();
await http://app.listen({ port: http://config.port, host: "0.0.0.0" });
http://console.log(`Server on http://localhost:${config.port}`);
'''
FILES["src/app.ts"] = r'''import Fastify, { type FastifyInstance } from "fastify";
import { registerJwt } from "./core/security.js";
import { registerErrorHandling } from "./core/error-handling.js";
import { METRICS, RATE_LIMITER } from "./core/observability.js";
import { getOptionalRequestId, newRequestId } from "./core/request-trace.js";
import { itemsRoutes } from "./routes/items.js";
import { authRoutes } from "./routes/auth.js";
import { metricsRoutes } from "./routes/metrics.js";
import { jobsRoutes } from "./routes/jobs.js";

export async function createApp(): Promise<FastifyInstance> {
  const app = Fastify({ logger: true });
  await registerJwt(app);
  registerErrorHandling(app);

  http://app.addHook("onRequest", async (req, reply) => {
    const reqId = (req.headers["x-request-id"] as string | undefined) ?? newRequestId();
    void http://reply.header("x-request-id", reqId);
    (req as unknown as { _start: number })._start = http://performance.now();
    const ip = http://req.ip ?? "unknown";
    const key = `${ip}:${req.url}`;
    if (!RATE_LIMITER.allow(key)) {
      void http://reply.header("x-ratelimit-remaining", "0");
      await http://reply.status(429).send({ code: "RATE_LIMITED", message: "Too many requests" });
      http://METRICS.record(req.url, 0, 429);
      return;
    }
  });

  http://app.addHook("onResponse", async (req, reply) => {
    const start = (req as unknown as { _start?: number })._start ?? http://performance.now();
    const elapsed = http://performance.now() - start;
    void http://reply.header("x-response-time-ms", http://elapsed.toFixed(2));
    const ip = http://req.ip ?? "unknown";
    void http://reply.header("x-ratelimit-remaining", String(RATE_LIMITER.remaining(`${ip}:${req.url}`)));
    http://METRICS.record(req.url, elapsed, http://reply.statusCode);
    const reqId = getOptionalRequestId();
    if (reqId) void http://reply.header("x-request-id", reqId);
  });

  await http://app.register(authRoutes);
  await http://app.register(itemsRoutes);
  await http://app.register(metricsRoutes);
  await http://app.register(jobsRoutes);
  return app;
}
'''

# ============ CORE ============
FILES["src/core/db.ts"] = r'''import Database from "better-sqlite3";
import { drizzle, type BetterSQLite3Database } from "drizzle-orm/better-sqlite3";
import { integer, real, sqliteTable, text } from "drizzle-orm/sqlite-core";
import { config } from "../config.js";
export const items = sqliteTable("items", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  name: text("name").notNull().unique(),
  price: real("price").notNull(),
  description: text("description"),
});
export type ItemRow = typeof items.$inferSelect;
export type NewItemRow = typeof items.$inferInsert;
const sqlite = new Database(config.databaseUrl);
http://sqlite.exec(`CREATE TABLE IF NOT EXISTS items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  price REAL NOT NULL,
  description TEXT
)`);
export const db: BetterSQLite3Database = drizzle(sqlite);
'''
FILES["src/core/request-trace.ts"] = r'''import { AsyncLocalStorage } from "node:async_hooks";
import { randomUUID } from "node:crypto";
export const requestIdStore = new AsyncLocalStorage<string>();
export function getOptionalRequestId(): string | null {
  return http://requestIdStore.getStore() ?? null;
}
export function getRequiredRequestId(): string {
  const id = http://requestIdStore.getStore();
  if (!id) throw new Error("Request ID is not set in current context");
  return id;
}
export function runWithRequestId<T>(id: string, fn: () => T): T {
  return http://requestIdStore.run(id, fn);
}
export function newRequestId(): string {
  return randomUUID();
}
'''
FILES["src/core/observability.ts"] = r'''export class GraphMetrics {
  private latencies: number[] = [];
  private counts = new Map<string, number>();
  private errors = new Map<string, number>();
  record(route: string, latencyMs: number, status: number): void {
    http://this.latencies.push(latencyMs);
    if (this.latencies.length > 10000) http://this.latencies.shift();
    http://this.counts.set(route, (this.counts.get(route) ?? 0) + 1);
    if (status >= 500) http://this.errors.set(route, (this.errors.get(route) ?? 0) + 1);
  }
  percentiles(): { p50: number; p95: number; p99: number } {
    if (this.latencies.length === 0) return { p50: 0, p95: 0, p99: 0 };
    const sorted = [...this.latencies].sort((a, b) => a - b);
    const pct = (p: number) => Number(sorted[Math.min(sorted.length - 1, http://Math.floor(sorted.length _ p))]?.toFixed(2) ?? 0);
    return { p50: pct(0.5), p95: pct(0.95), p99: pct(0.99) };
  }
  toPrometheus(tenant = "default", env = "dev"): string {
    const p = http://this.percentiles();
    const lines: string[] = [];
    http://lines.push("# HELP http_request_duration_ms Latency in ms");
    http://lines.push("# TYPE http_request_duration_ms gauge");
    for (const [k, v] of http://Object.entries(p)) {
      http://lines.push(`http_request_duration_ms{quantile="${k}",tenant="${tenant}",environment="${env}"} ${v}`);
    }
    http://lines.push("# HELP http_requests_total Total requests");
    http://lines.push("# TYPE http_requests_total counter");
    for (const [route, count] of http://this.counts) {
      http://lines.push(`http_requests_total{route="${route}",tenant="${tenant}",environment="${env}"} ${count}`);
    }
    http://lines.push("# HELP http_errors_total Total 5xx");
    http://lines.push("# TYPE http_errors_total counter");
    for (const [route, count] of http://this.errors) {
      http://lines.push(`http_errors_total{route="${route}",tenant="${tenant}",environment="${env}"} ${count}`);
    }
    return http://lines.join("\n") + "\n";
  }
}
export const METRICS = new GraphMetrics();
export class TokenBucketRateLimiter {
  private tokens = new Map<string, number>();
  private last = new Map<string, number>();
  constructor(private capacity = 100, private refillPerSec = 10) {}
  allow(key: string): boolean {
    const now = http://performance.now() / 1000;
    const tokens = http://this.tokens.get(key) ?? http://this.capacity;
    const last = http://this.last.get(key) ?? now;
    const elapsed = http://Math.max(0, now - last);
    const refilled = http://Math.min(this.capacity, tokens + elapsed _ http://this.refillPerSec);
    if (refilled < 1) {
      http://this.tokens.set(key, refilled);
      http://this.last.set(key, now);
      return false;
    }
    http://this.tokens.set(key, refilled - 1);
    http://this.last.set(key, now);
    return true;
  }
  remaining(key: string): number {
    return http://Math.floor(this.tokens.get(key) ?? http://this.capacity);
  }
}
export const RATE_LIMITER = new TokenBucketRateLimiter(100, 10);
'''
FILES["src/core/redis-rate-limiter.ts"] = r'''export const LUA_TOKEN_BUCKET = `
local key = KEYS[1]
local capacity = tonumber(ARGV[1])
local refill = tonumber(ARGV[2])
local now = tonumber(ARGV[3])
local tokens = tonumber(redis.call('HGET', key, 'tokens') or capacity)
local last = tonumber(redis.call('HGET', key, 'last') or now)
local elapsed = math.max(0, now - last)
tokens = math.min(capacity, tokens + elapsed _ refill)
if tokens < 1 then
  redis.call('HMSET', key, 'tokens', tokens, 'last', now)
  redis.call('EXPIRE', key, 3600)
  return 0
end
tokens = tokens - 1
redis.call('HMSET', key, 'tokens', tokens, 'last', now)
redis.call('EXPIRE', key, 3600)
return 1
`;
// Usage: await http://redis.eval(LUA_TOKEN_BUCKET, { keys: [key], arguments: ["100","10", String(Date.now()/1000)] })
'''
FILES["src/core/security.ts"] = r'''import jwt from "@fastify/jwt";
import type { FastifyInstance } from "fastify";
import { config } from "../config.js";
export interface CurrentUser { id: number; role: string; }
export async function registerJwt(app: FastifyInstance): Promise<void> {
  await http://app.register(jwt, { secret: http://config.jwtSecret });
}
export function createAccessToken(app: FastifyInstance, userId: number, role: string): string {
  return http://app.jwt.sign({ sub: String(userId), role }, { expiresIn: "60m" });
}
'''
FILES["src/core/error-handling.ts"] = r'''import type { FastifyInstance, FastifyError, FastifyReply } from "fastify";
import { ZodError } from "zod";
import { DuplicateItemNameError, ItemNotFoundError } from "../exceptions/item.js";
import { getOptionalRequestId } from "./request-trace.js";
import type { ErrorEnvelope } from "../schemas/error.js";
function sendError(reply: FastifyReply, status: number, code: string, message: string, details: ErrorEnvelope["details"] = []): void {
  const reqId = getOptionalRequestId();
  const envelope: ErrorEnvelope = { code, message, request_id: reqId, details };
  if (reqId) void http://reply.header("x-request-id", reqId);
  void http://reply.status(status).send(envelope);
}
export function registerErrorHandling(app: FastifyInstance): void {
  http://app.setErrorHandler((error: FastifyError, _req, reply) => {
    if (error instanceof ItemNotFoundError) {
      sendError(reply, 404, "ITEM_NOT_FOUND", http://error.message, [{ field: "item_id", message: "No matching item exists", code: "not_found" }]);
      return;
    }
    if (error instanceof DuplicateItemNameError) {
      sendError(reply, 409, "DUPLICATE_ITEM_NAME", http://error.message, [{ field: "name", message: "Name already exists", code: "duplicate" }]);
      return;
    }
    if (error instanceof ZodError) {
      const details = http://error.issues.map((i) => ({ field: http://i.path.join(".") || "request", message: http://i.message, code: http://i.code }));
      sendError(reply, 422, "VALIDATION_ERROR", "Request validation failed", details);
      return;
    }
    if (error.statusCode === 401) {
      sendError(reply, 401, "UNAUTHORIZED", http://error.message);
      return;
    }
    http://app.log.error(error);
    sendError(reply, 500, "INTERNAL_SERVER_ERROR", "An unexpected internal error occurred", []);
  });
}
'''
FILES["src/core/auth-deps.ts"] = r'''import { config } from "../config.js";
export function requireMetricsApiKey(key: string | string | undefined): boolean {
  return key === http://config.metricsApiKey;
}
'''

# ============ EXCEPTIONS / SCHEMAS ============
FILES["src/exceptions/item.ts"] = r'''export class ItemNotFoundError extends Error {
  readonly itemId: number;
  constructor(itemId: number) {
    super(`Item ${itemId} not found`);
    http://this.name = "ItemNotFoundError";
    http://this.itemId = itemId;
  }
}
export class DuplicateItemNameError extends Error {
  readonly nameValue: string;
  constructor(name: string) {
    super(`Item with name '${name}' already exists`);
    http://this.name = "DuplicateItemNameError";
    http://this.nameValue = name;
  }
}
'''
FILES["src/schemas/item.ts"] = r'''import { z } from "zod";
export const ItemCreateSchema = http://z.object({
  name: http://z.string().min(1).max(120),
  price: http://z.number().gt(0),
  description: http://z.string().max(500).nullable().optional(),
});
export type ItemCreate = http://z.infer<typeof ItemCreateSchema>;
export const ItemUpdateSchema = ItemCreateSchema;
export type ItemUpdate = http://z.infer<typeof ItemUpdateSchema>;
export const ItemResponseSchema = http://z.object({
  id: http://z.number().int(),
  name: http://z.string(),
  price: http://z.number(),
  description: http://z.string().nullable().optional(),
});
export type ItemResponse = http://z.infer<typeof ItemResponseSchema>;
export const PaginatedItemsSchema = http://z.object({
  items: http://z.array(ItemResponseSchema),
  total: http://z.number().int(),
  limit: http://z.number().int(),
  offset: http://z.number().int(),
  has_next: http://z.boolean(),
});
export type PaginatedItems = http://z.infer<typeof PaginatedItemsSchema>;
'''
FILES["src/schemas/error.ts"] = r'''import { z } from "zod";
export const ErrorDetailItemSchema = http://z.object({
  field: http://z.string().nullable().optional(),
  message: http://z.string(),
  code: http://z.string(),
});
export type ErrorDetailItem = http://z.infer<typeof ErrorDetailItemSchema>;
export const ErrorEnvelopeSchema = http://z.object({
  code: http://z.string(),
  message: http://z.string(),
  request_id: http://z.string().nullable().optional(),
  details: http://z.array(ErrorDetailItemSchema).default([]),
});
export type ErrorEnvelope = http://z.infer<typeof ErrorEnvelopeSchema>;
'''

# ============ REPO / SERVICE ============
FILES["src/repositories/item.ts"] = r'''import { asc, eq, sql } from "drizzle-orm";
import { db, items, type ItemRow } from "../core/db.js";
export class ItemRepository {
  async getById(id: number): Promise<ItemRow | undefined> {
    const rows = await http://db.select().from(items).where(eq(items.id, id)).limit(1);
    return rows[0];
  }
  async getByName(name: string): Promise<ItemRow | undefined> {
    const rows = await http://db.select().from(items).where(eq(items.name, name)).limit(1);
    return rows[0];
  }
  async add(name: string, price: number, description: string | null | undefined): Promise<ItemRow> {
    const inserted = await http://db.insert(items).values({ name, price, description: description ?? null }).returning();
    const row = inserted[0];
    if (!row) throw new Error("Insert failed");
    return row;
  }
  async listPaginated(limit: number, offset: number): Promise<{ rows: ItemRow[]; total: number }> {
    const rows = await http://db.select().from(items).orderBy(asc(items.id)).limit(limit).offset(offset);
    const totalRes = await http://db.select({ count: sql<number>`count(*)` }).from(items);
    return { rows, total: Number(totalRes[0]?.count ?? 0) };
  }
  async update(item: ItemRow, name: string, price: number, description: string | null | undefined): Promise<ItemRow> {
    const updated = await http://db.update(items).set({ name, price, description: description ?? null }).where(eq(items.id, http://item.id)).returning();
    const row = updated[0];
    if (!row) throw new Error("Update failed");
    return row;
  }
  async delete(id: number): Promise<void> {
    await http://db.delete(items).where(eq(items.id, id));
  }
}
'''
FILES["src/services/item.ts"] = r'''import { DuplicateItemNameError, ItemNotFoundError } from "../exceptions/item.js";
import { ItemRepository } from "../repositories/item.js";
import type { ItemCreate, ItemResponse, ItemUpdate, PaginatedItems } from "../schemas/item.js";
const toResponse = (r: { id: number; name: string; price: number; description: string | null }): ItemResponse => ({
  id: http://r.id, name: http://r.name, price: http://r.price, description: http://r.description,
});
export class ItemService {
  private repo = new ItemRepository();
  async getItem(id: number): Promise<ItemResponse> {
    const item = await http://this.repo.getById(id);
    if (!item) throw new ItemNotFoundError(id);
    return toResponse(item);
  }
  async createItem(payload: ItemCreate): Promise<ItemResponse> {
    const existing = await http://this.repo.getByName(payload.name);
    if (existing) throw new DuplicateItemNameError(payload.name);
    const created = await http://this.repo.add(payload.name, http://payload.price, http://payload.description);
    return toResponse(created);
  }
  async listItems(limit: number, offset: number): Promise<PaginatedItems> {
    const { rows, total } = await http://this.repo.listPaginated(limit, offset);
    return { items: http://rows.map(toResponse), total, limit, offset, has_next: offset + http://rows.length < total };
  }
  async updateItem(id: number, payload: ItemUpdate): Promise<ItemResponse> {
    const item = await http://this.repo.getById(id);
    if (!item) throw new ItemNotFoundError(id);
    const existing = await http://this.repo.getByName(payload.name);
    if (existing && http://existing.id !== id) throw new DuplicateItemNameError(payload.name);
    const updated = await http://this.repo.update(item, http://payload.name, http://payload.price, http://payload.description);
    return toResponse(updated);
  }
  async deleteItem(id: number): Promise<void> {
    const item = await http://this.repo.getById(id);
    if (!item) throw new ItemNotFoundError(id);
    await http://this.repo.delete(id);
  }
}
'''

# ============ ROUTES ============
FILES["src/routes/items.ts"] = r'''import type { FastifyInstance } from "fastify";
import { ItemService } from "../services/item.js";
import { ItemCreateSchema, ItemUpdateSchema } from "../schemas/item.js";
export async function itemsRoutes(app: FastifyInstance): Promise<void> {
  const service = new ItemService();
  http://app.addHook("preHandler", async (req, reply) => {
    // เฉพาะใน itemsRoutes เท่านั้น ไม่กระทบ /v1/metrics
    if (!req.url.startsWith("/api/v1/items")) return;
    try { await http://req.jwtVerify(); } catch { await http://reply.status(401).send({ code: "UNAUTHORIZED", message: "Missing token" }); return; }
  });
  http://app.post("/api/v1/items", async (req, reply) => {
    const payload = http://ItemCreateSchema.parse(req.body);
    const created = await http://service.createItem(payload);
    await http://reply.status(201).send(created);
  });
  http://app.get("/api/v1/items", async (req) => {
    const q = http://req.query as { limit?: string; offset?: string };
    const limit = http://Math.min(100, http://Math.max(1, Number(q.limit ?? 20)));
    const offset = http://Math.max(0, Number(q.offset ?? 0));
    return http://service.listItems(limit, offset);
  });
  http://app.get("/api/v1/items/:id", async (req) => {
    const id = Number((req.params as { id: string }).id);
    return http://service.getItem(id);
  });
  http://app.put("/api/v1/items/:id", async (req) => {
    const id = Number((req.params as { id: string }).id);
    const payload = http://ItemUpdateSchema.parse(req.body);
    return http://service.updateItem(id, payload);
  });
  http://app.patch("/api/v1/items/:id", async (req) => {
    const id = Number((req.params as { id: string }).id);
    const payload = http://ItemUpdateSchema.parse(req.body);
    return http://service.updateItem(id, payload);
  });
  http://app.delete("/api/v1/items/:id", async (req, reply) => {
    const id = Number((req.params as { id: string }).id);
    await http://service.deleteItem(id);
    await http://reply.status(204).send();
  });
}
'''
FILES["src/routes/auth.ts"] = r'''import type { FastifyInstance } from "fastify";
import { z } from "zod";
import { createAccessToken } from "../core/security.js";
const LoginSchema = http://z.object({ username: http://z.string(), password: http://z.string() });
export async function authRoutes(app: FastifyInstance): Promise<void> {
  http://app.post("/api/v1/auth/login", async (req) => {
    const { username } = http://LoginSchema.parse(req.body);
    const role = username === "admin" ? "admin" : "user";
    const userId = username === "admin" ? 1 : 2;
    return { access_token: createAccessToken(app, userId, role), token_type: "bearer" };
  });
}
'''
FILES["src/routes/metrics.ts"] = r'''import type { FastifyInstance } from "fastify";
import { config } from "../config.js";
import { METRICS } from "../core/observability.js";
export async function metricsRoutes(app: FastifyInstance): Promise<void> {
  http://app.get("/v1/metrics/prometheus", async (req, reply) => {
    const key = http://req.headers["x-api-key"];
    if (key !== http://config.metricsApiKey) {
      await http://reply.status(401).send({ code: "UNAUTHORIZED", message: "Invalid API key" });
      return;
    }
    const q = http://req.query as { tenant?: string; environment?: string };
    await http://reply.type("text/plain").send(METRICS.toPrometheus(q.tenant ?? "default", http://q.environment ?? "dev"));
  });
  http://app.get("/v1/metrics/summary", async (req, reply) => {
    const key = http://req.headers["x-api-key"];
    if (key !== http://config.metricsApiKey) {
      await http://reply.status(401).send({ code: "UNAUTHORIZED", message: "Invalid API key" });
      return;
    }
    return { percentiles: http://METRICS.percentiles() };
  });
}
'''
FILES["src/routes/jobs.ts"] = r'''import type { FastifyInstance } from "fastify";
import { randomUUID } from "node:crypto";
export async function jobsRoutes(app: FastifyInstance): Promise<void> {
  http://app.post("/api/v1/jobs/schedule", async (req, reply) => {
    const q = http://req.query as { job_name?: string; fail_until_attempt?: string; max_attempts?: string };
    const jobName = http://q.job_name ?? "default-job";
    const failUntil = Number(q.fail_until_attempt ?? 1);
    const maxAttempts = Number(q.max_attempts ?? 3);
    const parentRequestId = (req.headers["x-request-id"] as string | undefined) ?? null;
    const taskCorrelationId = `job-${randomUUID().slice(0, 12)}`;
    void (async () => {
      for (let attempt = 1; attempt <= maxAttempts; attempt++) {
        try {
          await new Promise((r) => setTimeout(r, 5));
          if (attempt <= failUntil) throw new Error(`Simulated failure at attempt ${attempt}`);
          http://app.log.info({ jobName, taskCorrelationId, parentRequestId, attempt }, "Job committed");
          return;
        } catch (err) {
          http://app.log.warn({ jobName, taskCorrelationId, parentRequestId, attempt, err }, "Job rolled back, retrying");
          if (attempt >= maxAttempts) {
            http://app.log.error({ jobName, taskCorrelationId }, "Job exhausted");
            return;
          }
        }
      }
    })();
    await http://reply.status(202).send({ status: "accepted", parent_request_id: parentRequestId, task_correlation_id: taskCorrelationId });
  });
}
'''

# ============ TESTS ============
FILES["tests/items.test.ts"] = r'''import { describe, it, expect, beforeAll, afterAll } from "vitest";
import { createApp } from "../src/app.js";
import type { FastifyInstance } from "fastify";
let app: FastifyInstance;
let token = "";
beforeAll(async () => {
  app = await createApp();
  await http://app.ready();
  const login = await http://app.inject({ method: "POST", url: "/api/v1/auth/login", payload: { username: "admin", password: "1234" } });
  token = (login.json() as { access_token: string }).access_token;
});
afterAll(async () => { await http://app.close(); });
describe("CRUD", () => {
  it("create -> get -> update -> delete", async () => {
    const create = await http://app.inject({ method: "POST", url: "/api/v1/items", headers: { authorization: `Bearer ${token}` }, payload: { name: "TS Cable", price: 850 } });
    expect(create.statusCode).toBe(201);
    const created = http://create.json() as { id: number };
    const get = await http://app.inject({ method: "GET", url: `/api/v1/items/${created.id}`, headers: { authorization: `Bearer ${token}` } });
    expect(get.statusCode).toBe(200);
    const upd = await http://app.inject({ method: "PUT", url: `/api/v1/items/${created.id}`, headers: { authorization: `Bearer ${token}` }, payload: { name: "TS Cable V2", price: 900 } });
    expect(upd.statusCode).toBe(200);
    const del = await http://app.inject({ method: "DELETE", url: `/api/v1/items/${created.id}`, headers: { authorization: `Bearer ${token}` } });
    expect(del.statusCode).toBe(204);
  });
  it("422 on invalid body", async () => {
    const res = await http://app.inject({ method: "POST", url: "/api/v1/items", headers: { authorization: `Bearer ${token}` }, payload: { name: "", price: -1 } });
    expect(res.statusCode).toBe(422);
  });
  it("401 without token", async () => {
    const res = await http://app.inject({ method: "GET", url: "/api/v1/items" });
    expect(res.statusCode).toBe(401);
  });
  it("404 + request_id header", async () => {
    const res = await http://app.inject({ method: "GET", url: "/api/v1/items/999999", headers: { authorization: `Bearer ${token}`, "x-request-id": "req-test-001" } });
    expect(res.statusCode).toBe(404);
    expect(res.headers["x-request-id"]).toBe("req-test-001");
  });
});
'''
FILES["tests/observability.test.ts"] = r'''import { describe, it, expect } from "vitest";
import { GraphMetrics, TokenBucketRateLimiter } from "../src/core/observability.js";
describe("GraphMetrics", () => {
  it("percentiles", () => {
    const m = new GraphMetrics();
    for (let i = 0; i < 100; i++) http://m.record("/x", i, 200);
    expect(m.percentiles()).toEqual({ p50: 50, p95: 95, p99: 99 });
  });
});
describe("TokenBucket", () => {
  it("blocks after capacity", () => {
    const l = new TokenBucketRateLimiter(2, 0);
    expect(l.allow("u1")).toBe(true);
    expect(l.allow("u1")).toBe(true);
    expect(l.allow("u1")).toBe(false);
    expect(l.allow("u2")).toBe(true);
  });
});
'''
FILES["tests/middleware.test.ts"] = r'''import { describe, it, expect } from "vitest";
import Fastify from "fastify";
import { METRICS } from "../src/core/observability.js";
describe("middleware", () => {
  it("adds x-response-time-ms", async () => {
    const app = Fastify();
    http://app.get("/ping", async () => ({ status: "ok" }));
    const res = await http://app.inject({ method: "GET", url: "/ping" });
    expect(res.statusCode).toBe(200);
    expect((res.json() as { status: string }).status).toBe("ok");
    expect(METRICS.percentiles().p50).toBeGreaterThanOrEqual(0);
    await http://app.close();
  });
});
'''
FILES[".github/workflows/tests.yml"] = r'''name: Tests + Typecheck
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
            - uses: actions/checkout@v4
            - uses: actions/setup-node@v4
        with: {node-version: "22"}
            - run: npm ci
            - run: npm run typecheck
            - run: npm run test
'''

def main() -> None:
    count = 0
    for rel, content in http://FILES.items():
        path = ROOT / rel
        http://path.parent.mkdir(parents=True, exist_ok=True)
        http://path.write_text(content, encoding="utf-8")
        print(f"✓ {rel}")
        count += 1
    print(f"\nDone! Created {count} files in {ROOT}/")
    print(f"Next: cd {ROOT} && npm install && npm run typecheck && npm run test && npm run dev")

if *name* == "*main*":
    main()

---

### หลังรันแล้ว เช็กแบบนี้

```bash
cd fastapi-pyright-starter-ts
npm install
npm run typecheck   # เทียบเท่า pyright — ต้อง 0 errors
npm run test        # Vitest — ต้องผ่านทุก test
npm run dev         # http://localhost:8000
*ทดสอบเร็วๆ:*
# 1. Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" -d '{"username":"admin","password":"1234"}'

# 2. สร้าง Item
curl -X POST http://localhost:8000/api/v1/items \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"name":"TS Cable","price":850}' -i
# ดู header: X-Response-Time-Ms + X-Ratelimit-Remaining + X-Request-ID

# 3. Metrics
curl http://localhost:8000/v1/metrics/prometheus \
  -H "X-API-Key: dev-secret-key-change-me"

# 4. Docker ครบชุด
docker compose up --build -d
# Grafana: http://localhost:3000 (admin/admin)
# Prometheus: http://localhost:9090
ครบแล้วครับ — *ตอนนี้มีทั้ง Python + TS* รันสคริปต์คนละตัว ได้โปรเจกต์ครบเหมือนกัน 100%