# Redis Caching Implementation Guide

## Overview

Redis caching has been integrated into the RAG chatbot system to significantly improve performance and reduce API costs by caching:
1. **Query responses** (complete answers)
2. **Embeddings** (768-dimensional vectors)

## Architecture

```
User Query
    │
    ├─► Check Redis Cache
    │   ├─► Cache HIT → Return cached answer (instant)
    │   └─► Cache MISS → Continue to RAG pipeline
    │
    ├─► Check Embedding Cache
    │   ├─► Cache HIT → Use cached embedding
    │   └─► Cache MISS → Generate embedding via Gemini
    │
    ├─► Vector Search (PostgreSQL)
    ├─► Generate Answer (Gemini)
    └─► Store in Cache for future use
```

## Installation

### 1. Install Redis

**macOS:**
```bash
brew install redis
brew services start redis
```

**Linux:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis
sudo systemctl enable redis
```

**Verify Installation:**
```bash
redis-cli ping
# Should return: PONG
```

### 2. Install Python Package

```bash
source prod/bin/activate
pip install redis>=5.0.0
```

## Cache Strategy

### Query Response Caching

| Metric | Value | Reason |
|--------|-------|--------|
| **Default TTL** | 24 hours | Balance between freshness and performance |
| **Popular Query TTL** | 7 days | Frequently asked questions (>5 hits) |
| **Storage** | Full answer + metadata | Complete response for instant retrieval |

### Embedding Caching

| Metric | Value | Reason |
|--------|-------|--------|
| **TTL** | 7 days | Embeddings are stable and expensive to generate |
| **Storage** | 768-dim vector | Reusable across similar queries |

## Intelligent TTL Management

The system automatically adjusts cache TTL based on query popularity:

```python
# Initial cache: 24 hours
cache.cache_response(query, answer, documents, ttl_hours=24)

# After 5+ hits: Automatically extended to 7 days
if hit_count > 5:
    redis.expire(key, 7 * 24 * 60 * 60)  # 7 days
```

### Why This Strategy?

1. **Frequently Asked Questions** get longer cache life
2. **One-time queries** expire quickly to save memory
3. **Automatic optimization** without manual intervention

## Cache Keys Structure

### Query Response Keys
```
Format: rag:query:<md5_hash>
Example: rag:query:a3f5d8e9c2b1a4f6e8d7c9b2a1f5e8d3

Stores:
{
    "query": "What is Shree Cement?",
    "answer": "Shree Cement Limited is...",
    "documents": [...],
    "timestamp": "2025-12-11T14:30:00",
    "ttl_hours": 24
}
```

### Embedding Keys
```
Format: rag:embedding:<md5_hash>
Example: rag:embedding:b4e6f9d1c3a2b5e7f9d8c1a3b6e9f2d4

Stores:
[0.0234, -0.0891, 0.1234, ..., 0.0456]  # 768 floats
```

### Hit Counter Keys
```
Format: rag:query:<md5_hash>:hits
Example: rag:query:a3f5d8e9c2b1a4f6e8d7c9b2a1f5e8d3:hits

Stores: Integer count of cache hits
```

## Usage

### Basic Usage

The caching is **completely automatic**. Just run the chatbot:

```bash
source prod/bin/activate
python3 main.py
```

### Special Commands

#### View Cache Statistics
```
You: cache stats

📊 Cache Statistics
============================================================
enabled: True
total_keys: 45
query_cache_count: 20
embedding_cache_count: 15
memory_used: 2.5M
hit_rate: 3.2

------------------------------------------------------------
```

#### Clear Cache
```
You: cache clear

🗑️  Cleared 45 cache entries
```

## Performance Benefits

### Without Cache
```
Query: "What is Shree Cement?"
├─ Generate embedding: ~2-3 seconds
├─ Vector search: ~0.1 seconds
├─ Generate answer: ~2-3 seconds
└─ Total: ~5-6 seconds
```

### With Cache (Hit)
```
Query: "What is Shree Cement?"
├─ Check cache: ~0.01 seconds
└─ Total: ~0.01 seconds (500x faster!)
```

### API Cost Savings

| Scenario | API Calls | Cost Savings |
|----------|-----------|--------------|
| First query | 2 calls | 0% (cache miss) |
| Repeat query | 0 calls | 100% (cache hit) |
| 100 repeat queries | 0 calls | Saved 200 API calls |

## Cache Hit Indicators

### Cache Hit
```
✅ Cache HIT (hits: 3)
📦 Returning cached response (saved 3 API calls)

Answer
============================================================
Shree Cement Limited is India's third largest...

(Source: PostgreSQL + Gemini RAG - Cached)
```

### Cache Miss
```
❌ Cache MISS

Generating Gemini embedding for query...

Searching PostgreSQL for similar documents...

Generating final answer from Gemini...
✅ Cached response (TTL: 24h)

Answer
============================================================
Shree Cement Limited is India's third largest...

(Source: PostgreSQL + Gemini RAG)
```

## Configuration

### Default Configuration

```python
# In cache_manager.py
TTL_CONFIG = {
    'query_response': 24,      # 24 hours
    'popular_query': 168,      # 7 days
    'embedding': 168,          # 7 days
    'temporary': 1,            # 1 hour
}
```

### Custom Configuration

Modify in `cache_manager.py`:

```python
# Longer cache for all queries
cache.cache_response(query, answer, docs, ttl_hours=48)  # 2 days

# Shorter cache for volatile data
cache.cache_response(query, answer, docs, ttl_hours=6)   # 6 hours

# Longer embedding cache
cache.cache_embedding(text, emb, ttl_days=14)  # 2 weeks
```

## Monitoring

### Check Redis Status

```bash
# Check if Redis is running
redis-cli ping

# Monitor Redis in real-time
redis-cli monitor

# Check memory usage
redis-cli info memory

# Count keys
redis-cli DBSIZE
```

### View All Cache Keys

```bash
# List all RAG cache keys
redis-cli KEYS "rag:*"

# Count query caches
redis-cli KEYS "rag:query:*" | wc -l

# Count embedding caches
redis-cli KEYS "rag:embedding:*" | wc -l
```

### Inspect Specific Key

```bash
# Get TTL (time to live)
redis-cli TTL "rag:query:a3f5d8e9c2b1a4f6e8d7c9b2a1f5e8d3"

# Get value
redis-cli GET "rag:query:a3f5d8e9c2b1a4f6e8d7c9b2a1f5e8d3"

# Get hit count
redis-cli GET "rag:query:a3f5d8e9c2b1a4f6e8d7c9b2a1f5e8d3:hits"
```

## Troubleshooting

### Redis Not Available

**Symptom:**
```
⚠️  Redis not available: Connection refused
   Continuing without cache...
```

**Solution:**
```bash
# Start Redis
brew services start redis  # macOS
sudo systemctl start redis  # Linux

# Verify
redis-cli ping
```

### Cache Not Working

**Check Connection:**
```python
# In Python
import redis
r = redis.Redis(host='localhost', port=6379, db=0)
r.ping()  # Should return True
```

**Check Keys:**
```bash
redis-cli KEYS "rag:*"
```

### Memory Issues

**Check Memory Usage:**
```bash
redis-cli info memory
```

**Clear Old Caches:**
```bash
# Clear all RAG caches
redis-cli FLUSHDB

# Or use the chatbot command
You: cache clear
```

### High Memory Usage

**Set Max Memory:**
```bash
# Edit redis.conf
maxmemory 256mb
maxmemory-policy allkeys-lru  # Evict least recently used
```

## Best Practices

### 1. Monitor Cache Hit Rate

```python
stats = cache.get_cache_stats()
print(f"Hit rate: {stats['hit_rate']}")

# Target: >50% hit rate for good performance
```

### 2. Regular Cleanup

```bash
# Weekly cleanup of old caches
redis-cli --scan --pattern "rag:*" | xargs redis-cli DEL
```

### 3. Backup Important Caches

```bash
# Save Redis snapshot
redis-cli SAVE

# Backup file location
/var/lib/redis/dump.rdb
```

### 4. Production Deployment

```python
# Use Redis with authentication
cache = CacheManager(
    host='redis.example.com',
    port=6379,
    password='your_redis_password',
    db=0
)
```

## Performance Metrics

### Expected Performance

| Metric | Without Cache | With Cache (Hit) | Improvement |
|--------|--------------|------------------|-------------|
| Response Time | 5-6 seconds | 0.01 seconds | 500x faster |
| API Calls | 2 per query | 0 per query | 100% saved |
| Cost | $0.002/query | $0/query | 100% saved |

### Cache Hit Rate Targets

| Hit Rate | Performance | Recommendation |
|----------|-------------|----------------|
| <20% | Poor | Increase TTL or check query patterns |
| 20-50% | Fair | Normal for diverse queries |
| 50-80% | Good | Well-optimized |
| >80% | Excellent | High query repetition |

## Advanced Features

### 1. Cache Warming

Pre-populate cache with common queries:

```python
common_queries = [
    "What is Shree Cement?",
    "Tell me about sustainability",
    "What products do you offer?"
]

for query in common_queries:
    coordinator.handle(query)  # Populates cache
```

### 2. Selective Caching

```python
# Don't cache certain queries
if "real-time" in query.lower():
    # Skip cache, always fetch fresh
    pass
```

### 3. Cache Invalidation

```python
# Invalidate specific query
cache.redis_client.delete(cache._generate_key(query, "query"))

# Invalidate all queries about a topic
pattern = "rag:query:*sustainability*"
keys = cache.redis_client.keys(pattern)
if keys:
    cache.redis_client.delete(*keys)
```

## Security Considerations

### 1. Sensitive Data

```python
# Don't cache sensitive queries
if is_sensitive(query):
    # Process without caching
    pass
```

### 2. Redis Authentication

```bash
# In redis.conf
requirepass your_strong_password
```

```python
# In code
cache = CacheManager(
    host='localhost',
    port=6379,
    password='your_strong_password'
)
```

### 3. Network Security

```bash
# Bind to localhost only
bind 127.0.0.1

# Or use firewall rules
sudo ufw allow from 192.168.1.0/24 to any port 6379
```

## Conclusion

Redis caching provides:
- ✅ **500x faster** response times for cached queries
- ✅ **100% API cost savings** on cache hits
- ✅ **Intelligent TTL** management for popular queries
- ✅ **Automatic optimization** without manual intervention
- ✅ **Graceful degradation** if Redis is unavailable

The system continues to work perfectly even if Redis is not available, making it production-ready and fault-tolerant.

---

**For more information, see:**
- [README.md](README.md) - Complete system documentation
- [cache_manager.py](cache_manager.py) - Cache implementation
- [main.py](main.py) - Integration code
