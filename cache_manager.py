import redis
import json
import hashlib
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

class CacheManager:
   
    
    def __init__(self, host='localhost', port=6379, db=0):
       
        try:
            self.redis_client = redis.Redis(
                host=host,
                port=port,
                db=db,
                decode_responses=True,
                socket_connect_timeout=5
            )
            # Test connection
            self.redis_client.ping()
            self.enabled = True
            print("Redis cache connected successfully")
        except (redis.ConnectionError, redis.TimeoutError) as e:
            print(f"Redis not available: {e}")
            print("   Continuing without cache...")
            self.enabled = False
            self.redis_client = None
    
    def _generate_key(self, query: str, prefix: str = "query") -> str:
        """Generate a unique cache key from query text."""
        # Create hash of query for consistent key generation
        query_hash = hashlib.md5(query.lower().strip().encode()).hexdigest()
        return f"rag:{prefix}:{query_hash}"
    
    def get_cached_response(self, query: str) -> Optional[Dict[str, Any]]:
     
        if not self.enabled:
            return None
        
        try:
            key = self._generate_key(query, "query")
            cached_data = self.redis_client.get(key)
            
            if cached_data:
                # Increment hit counter
                hit_key = f"{key}:hits"
                self.redis_client.incr(hit_key)
                
                # Extend TTL for popular queries
                hit_count = int(self.redis_client.get(hit_key) or 0)
                if hit_count > 5:
                    # Popular query - extend to 7 days
                    self.redis_client.expire(key, 7 * 24 * 60 * 60)
                    self.redis_client.expire(hit_key, 7 * 24 * 60 * 60)
                
                data = json.loads(cached_data)
                data['cache_hit'] = True
                data['hit_count'] = hit_count
                
                print(f"✅ Cache HIT (hits: {hit_count})")
                return data
            
            print("Cache MISS")
            return None
            
        except Exception as e:
            print(f"Cache retrieval error: {e}")
            return None
    
    def cache_response(
        self, 
        query: str, 
        answer: str, 
        documents: list,
        ttl_hours: int = 24
    ) -> bool:
     
        if not self.enabled:
            return False
        
        try:
            key = self._generate_key(query, "query")
            
            cache_data = {
                'query': query,
                'answer': answer,
                'documents': documents,
                'timestamp': datetime.now().isoformat(),
                'ttl_hours': ttl_hours
            }
            
            # Store with TTL
            ttl_seconds = ttl_hours * 60 * 60
            self.redis_client.setex(
                key,
                ttl_seconds,
                json.dumps(cache_data)
            )
            
            # Initialize hit counter
            hit_key = f"{key}:hits"
            self.redis_client.setex(hit_key, ttl_seconds, 0)
            
            print(f"Cached response (TTL: {ttl_hours}h)")
            return True
            
        except Exception as e:
            print(f"Cache storage error: {e}")
            return False
    
    def get_cached_embedding(self, text: str) -> Optional[list]:
        
        if not self.enabled:
            return None
        
        try:
            key = self._generate_key(text, "embedding")
            cached_embedding = self.redis_client.get(key)
            
            if cached_embedding:
                print("Embedding cache HIT")
                return json.loads(cached_embedding)
            
            return None
            
        except Exception as e:
            print(f"Embedding cache retrieval error: {e}")
            return None
    
    def cache_embedding(self, text: str, embedding: list, ttl_days: int = 7) -> bool:
       
    
        if not self.enabled:
            return False
        
        try:
            key = self._generate_key(text, "embedding")
            ttl_seconds = ttl_days * 24 * 60 * 60
            
            self.redis_client.setex(
                key,
                ttl_seconds,
                json.dumps(embedding)
            )
            
            print(f"Cached embedding (TTL: {ttl_days}d)")
            return True
            
        except Exception as e:
            print(f"Embedding cache storage error: {e}")
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
     
        if not self.enabled:
            return {'enabled': False}
        
        try:
            info = self.redis_client.info()
            
            # Count keys by type
            query_keys = len(self.redis_client.keys("rag:query:*"))
            embedding_keys = len(self.redis_client.keys("rag:embedding:*"))
            
            return {
                'enabled': True,
                'total_keys': info.get('db0', {}).get('keys', 0),
                'query_cache_count': query_keys,
                'embedding_cache_count': embedding_keys,
                'memory_used': info.get('used_memory_human', 'N/A'),
                'hit_rate': self._calculate_hit_rate()
            }
        except Exception as e:
            return {'enabled': True, 'error': str(e)}
    
    def _calculate_hit_rate(self) -> float:
        """Calculate cache hit rate from hit counters."""
        try:
            hit_keys = self.redis_client.keys("rag:query:*:hits")
            if not hit_keys:
                return 0.0
            
            total_hits = sum(
                int(self.redis_client.get(key) or 0) 
                for key in hit_keys
            )
            
            # Approximate hit rate (hits / total queries)
            return round(total_hits / len(hit_keys), 2) if hit_keys else 0.0
        except:
            return 0.0
    
    def clear_cache(self, pattern: str = "rag:*") -> int:
        if not self.enabled:
            return 0
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                deleted = self.redis_client.delete(*keys)
                print(f"Cleared {deleted} cache entries")
                return deleted
            return 0
        except Exception as e:
            print(f"Cache clear error: {e}")
            return 0
    
    def close(self):
        """Close Redis connection."""
        if self.enabled and self.redis_client:
            self.redis_client.close()
            print("Redis connection closed")


# Recommended TTL values based on use case
TTL_CONFIG = {
    'query_response': 24,     
    'popular_query': 168,     
    'embedding': 168,         
    'temporary': 1,           
}
