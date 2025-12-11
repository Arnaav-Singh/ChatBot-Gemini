import os
import sys
import time
import psycopg2
import google.generativeai as genai
from dotenv import load_dotenv
from cache_manager import CacheManager

load_dotenv()

# Initialize cache manager
cache = CacheManager(host='localhost', port=6379, db=0)

# Rate limiting configuration
RATE_LIMIT_DELAY = 2  
MAX_RETRIES = 3
INITIAL_BACKOFF = 5 

# RAG configuration
TOP_K_DOCUMENTS = 10  # Number of documents to retrieve for context synthesis
                      # Higher = more context but slower and more expensive
                      # Recommended: 5-15 for good synthesis 

def show_status(message):
    print(f"\n{message}")
    sys.stdout.flush()
    time.sleep(0.3)

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def gemini_answer(prompt):
    """Generate answer with rate limiting and retry logic."""
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    for attempt in range(MAX_RETRIES):
        try:
            # Add delay to respect rate limits
            if attempt > 0:
                backoff_time = INITIAL_BACKOFF * (2 ** attempt)
                print(f"Retrying in {backoff_time} seconds... (attempt {attempt + 1}/{MAX_RETRIES})")
                time.sleep(backoff_time)
            
            response = model.generate_content(prompt)
            
            # Add delay after successful call to avoid rate limits
            time.sleep(RATE_LIMIT_DELAY)
            
            return response.text
            
        except Exception as e:
            error_msg = str(e)
            
   
            if "429" in error_msg or "quota" in error_msg.lower():
                if attempt < MAX_RETRIES - 1:
                    print(f"Rate limit hit.")
                    continue
                else:
                    return f"[Rate Limit Error] Please try again later. The API quota has been exceeded."
            
           
            elif "exceeded" in error_msg.lower():
                return f"[Quota Error] Daily quota exceeded."
            
    
            else:
                if attempt < MAX_RETRIES - 1:
                    print(f"Error occurred: {error_msg}.")
                    continue
                else:
                    return f"[Error from Gemini] {error_msg}"
    
    return "[Error] Maximum retries exceeded."


show_status("Connecting to PostgreSQL...")

conn = psycopg2.connect(
    dbname="postgres",
    user="arnaav",
    password="Welcome2023",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

print("Connected to PostgreSQL.\n")



def search_pg_vectors(query_text, top_k=TOP_K_DOCUMENTS):
    """
    1. Check embedding cache
    2. Generate Gemini embedding for query with rate limiting (if not cached)
    3. Cache the embedding
    4. Run pgvector similarity search
    """

    show_status("Generating Gemini embedding for query...")

    # Check embedding cache first
    emb = cache.get_cached_embedding(query_text)
    
    if emb is None:
        # Retry logic for embedding generation
        for attempt in range(MAX_RETRIES):
            try:
                # Add delay to respect rate limits
                if attempt > 0:
                    backoff_time = INITIAL_BACKOFF * (2 ** attempt)
                    print(f"Retrying embedding in {backoff_time} seconds... (attempt {attempt + 1}/{MAX_RETRIES})")
                    time.sleep(backoff_time)
                
                emb = genai.embed_content(
                    model="models/text-embedding-004",
                    content=query_text
                )["embedding"]
                
                # Cache the embedding for future use (7 days TTL)
                cache.cache_embedding(query_text, emb, ttl_days=7)
                
                # Add delay after successful call
                time.sleep(RATE_LIMIT_DELAY)
                break
                
            except Exception as e:
                error_msg = str(e)
                
                if "429" in error_msg or "quota" in error_msg.lower() or "exceeded" in error_msg.lower():
                    if attempt < MAX_RETRIES - 1:
                        print(f"Rate limit hit during embedding. Waiting before retry...")
                        continue
                    else:
                        return [], f"[Embedding Rate Limit Error] API quota exceeded. Please try again later."
                else:
                    if attempt < MAX_RETRIES - 1:
                        print(f"Embedding error: {error_msg}. Retrying...")
                        continue
                    else:
                        return [], f"[Embedding Error] {error_msg}"
        else:
            return [], "[Embedding Error] Maximum retries exceeded."

    emb_str = "'" + str(emb) + "'::vector"

    show_status("Searching PostgreSQL for similar documents...")

    cursor.execute(f"""
        SELECT id, title, keywords, content,
               embedding <-> {emb_str} AS distance
        FROM website_scrape
        ORDER BY distance ASC
        LIMIT {top_k};
    """)

    rows = cursor.fetchall()

    docs = []
    for r in rows:
        doc = {
            "id": r[0],
            "title": r[1],
            "keywords": r[2],
            "content": r[3],
            "distance": r[4]
        }
        docs.append(doc)

    return docs, None



class PGGeminiCoordinator:
    def handle(self, user_query: str) -> str:
        print(f"\nHandling query: {user_query}")

        # Check cache first
        cached_response = cache.get_cached_response(user_query)
        if cached_response:
            print(f"📦 Returning cached response (saved {cached_response.get('hit_count', 0)} API calls)")
            return cached_response['answer']

        # Cache miss - proceed with normal RAG pipeline
        docs, error = search_pg_vectors(user_query)

        if error:
            return f"Error during embedding/search: {error}"

        if not docs:
            return "No relevant documents found in PostgreSQL."

        # Build context with document numbers for better synthesis
        context = ""
        for idx, d in enumerate(docs, 1):
            context += f"\n--- Document {idx} ---\nTitle: {d['title']}\nRelevance Score: {d['distance']:.4f}\nContent:\n{d['content']}\n"

        prompt = f"""
You are a friendly AI assistant helping users with questions about the company.
You have been provided with {len(docs)} relevant documents from the knowledge base.

**IMPORTANT - Chat App Formatting Rules:**

1. **Conversational Tone**:
   - Write like you're texting a colleague
   - Use natural, friendly language
   - Keep it concise but informative
   - Use emojis sparingly for emphasis (✅ ❌ 💡 📊 🎯)

2. **Mobile-Friendly Formatting**:
   - Short paragraphs (2-3 lines max)
   - Use line breaks between points
   - Use bullet points (•) or numbered lists for multiple items
   - Bold key terms using **text**
   - Avoid long walls of text

3. **Structure**:
   - Start with a direct answer (1-2 sentences)
   - Then provide supporting details
   - End with a helpful summary or next step if relevant

4. **Information Synthesis**:
   - Combine information from ALL provided documents
   - Don't cite document numbers (not user-friendly)
   - Present information naturally as if you know it
   - Connect related facts from multiple sources

5. **Out of Scope Handling**:
   - If you can't answer: briefly explain why
   - Suggest related information you DO have
   - Keep it friendly and helpful

6. **Examples of Good Chat Responses**:

   ❌ BAD (too formal):
   "According to Document 1 and Document 3, Shree Cement Limited is India's third largest cement manufacturer by capacity. The company operates with values of trust and innovation as mentioned in Document 2."

   ✅ GOOD (chat-friendly):
   "Shree Cement is India's **third largest cement manufacturer**! 🏭

   Here's what makes them stand out:
   • Focus on operational efficiency and sustainability
   • Strong commitment to innovation and trust
   • Multiple manufacturing plants across India
   • Produce various cement types including PPC and OPC

   They differentiate themselves through environmental stewardship and a culture of continuous improvement."

User Query:
"{user_query}"

Context from knowledge base ({len(docs)} documents):
{context}

Now provide a chat-friendly answer that's easy to read on mobile.
"""


        show_status("Generating final answer from Gemini...")
        answer = gemini_answer(prompt)

        # Cache the response for future queries (24 hours TTL)
        # Popular queries (>5 hits) will automatically get extended to 7 days
        cache.cache_response(
            query=user_query,
            answer=answer,
            documents=[{
                'title': d['title'],
                'distance': d['distance']
            } for d in docs],
            ttl_hours=24
        )

        return answer



def get_coordinator():
    return PGGeminiCoordinator()


if __name__ == "__main__":
    print("🤖 Shree Cement AI Assistant")
    print("=" * 60)
    print("Ask me anything about the company!")
    print("\nCommands: 'help' for options, 'exit' to quit\n")

    coordinator = get_coordinator()

    try:
        while True:
            user_input = input("You: ")
            
            if user_input.lower() in ["exit", "quit"]:
                print("\nExiting chatbot...")
                break
            
            # Special commands - check before processing as query
            user_input_lower = user_input.lower().strip()
            
            if user_input_lower in ["cache stats", "stats", "cache info"]:
                stats = cache.get_cache_stats()
                print("\n📊 Cache Statistics")
                print("=" * 60)
                for key, value in stats.items():
                    print(f"{key}: {value}")
                print("\n" + "-" * 60 + "\n")
                continue
            
            if user_input_lower in ["cache clear", "clear cache", "clear", "reset cache"]:
                deleted = cache.clear_cache()
                print(f"\n🗑️  Cleared {deleted} cache entries\n")
                continue
            
            if user_input_lower in ["help", "commands", "?"]:
                print("\n📖 Available Commands:")
                print("=" * 60)
                print("• cache stats    - View cache statistics")
                print("• cache clear    - Clear all cached responses")
                print("• help           - Show this help message")
                print("• exit           - Exit the chatbot")
                print("\nOr just ask any question about the company!")
                print("\n" + "-" * 60 + "\n")
                continue

            response = coordinator.handle(user_input)
            
            # Chat-friendly output (no heavy separators)
            print(f"\n🤖 Assistant:\n{response}\n")
    
    finally:
        # Cleanup
        cache.close()
        cursor.close()
        conn.close()
        print("✅ Connections closed successfully")
