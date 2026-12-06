// services/cache.js
const { LRUCache } = require('lru-cache');
const Redis = require('ioredis');

class CacheService {
  constructor() {
    // Layer 1: In-process LRU
    this.localCache = new LRUCache({
      max: 500,
      ttl: 1000 * 30, // 30s
    });

    // Layer 2: Redis
    this.redis = new Redis(process.env.REDIS_URL);
    
    // TTL Configuration
    this.TTL = {
      USER_PROFILE: 300,
      PRODUCT: 3600,
      SEARCH: 30,
    };
  }

  async get(key, fetchFn, options = {}) {
    const { ttl = 300, tags = [], useLocal = true } = options;

    // 1. Check local cache
    if (useLocal) {
      const local = this.localCache.get(key);
      if (local) return local;
    }

    // 2. Check Redis
    const redisValue = await this.redis.get(key);
    if (redisValue) {
      const parsed = JSON.parse(redisValue);
      if (useLocal) this.localCache.set(key, parsed);
      return parsed;
    }

    // 3. Fetch from source
    const value = await fetchFn();
    if (value !== null && value !== undefined) {
      // Store in Redis
      const pipeline = this.redis.pipeline();
      pipeline.setex(key, ttl, JSON.stringify(value));
      
      // Add tags
      for (const tag of tags) {
        pipeline.sadd(`tag:${tag}`, key);
      }
      await pipeline.exec();

      // Store in local cache
      if (useLocal) this.localCache.set(key, value);
    }

    return value;
  }

  async invalidate(key) {
    this.localCache.delete(key);
    await this.redis.del(key);
  }

  async invalidateByTag(tag) {
    const keys = await this.redis.smembers(`tag:${tag}`);
    if (keys.length > 0) {
      // Clear local cache
      keys.forEach(k => this.localCache.delete(k));
      // Clear Redis
      await this.redis.del(...keys);
      await this.redis.del(`tag:${tag}`);
    }
  }

  async getWithLock(key, fetchFn, options = {}) {
    const { ttl = 300, lockTimeout = 5 } = options;

    // Try cache first
    const cached = await this.redis.get(key);
    if (cached) return JSON.parse(cached);

    // Acquire lock
    const lockKey = `lock:${key}`;
    const lock = await this.redis.set(lockKey, '1', 'NX', 'EX', lockTimeout);
    
    if (!lock) {
      await new Promise(r => setTimeout(r, 50));
      return this.getWithLock(key, fetchFn, options);
    }

    try {
      const value = await fetchFn();
      if (value !== null) {
        await this.redis.setex(key, ttl, JSON.stringify(value));
      }
      return value;
    } finally {
      await this.redis.del(lockKey);
    }
  }
}

module.exports = new CacheService();
