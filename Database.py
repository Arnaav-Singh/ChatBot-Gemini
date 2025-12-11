import os
import pandas as pd
import psycopg2
import uuid
import google.generativeai as genai
import time
from dotenv import load_dotenv
load_dotenv()


RATE_LIMIT_DELAY = 2  
MAX_RETRIES = 3
INITIAL_BACKOFF = 5  

csv_path = "website_scrape.csv"
df = pd.read_csv(csv_path)
print("CSV loaded with", len(df), "records.")
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def gemini_embed(text):
    """Generate a 768-dim embedding using Gemini text-embedding-004 with rate limiting."""
    for attempt in range(MAX_RETRIES):
        try:
            # Add delay before retry
            if attempt > 0:
                backoff_time = INITIAL_BACKOFF * (2 ** attempt)
                print(f"  Retrying in {backoff_time} seconds... (attempt {attempt + 1}/{MAX_RETRIES})")
                time.sleep(backoff_time)
            
            response = genai.embed_content(
                model="models/text-embedding-004",
                content=text
            )
            
            # Add delay after successful call to respect rate limits
            time.sleep(RATE_LIMIT_DELAY)
            
            return response["embedding"]
            
        except Exception as e:
            error_msg = str(e)
            print(f"Embedding failed (attempt {attempt+1}): {error_msg[:100]}...")
            
            # Check if it's a rate limit or quota error
            if "429" in error_msg or "quota" in error_msg.lower() or "exceeded" in error_msg.lower():
                if attempt < MAX_RETRIES - 1:
                    print("    Rate limit")
                    continue
                else:
                    print(" Rate limit exceeded.")
                    return None
            
            # For other errors, wait a bit and retry
            if attempt < MAX_RETRIES - 1:
                time.sleep(2)
                continue
                
    print("Failed after all attempts. Skipping.")
    return None


conn = psycopg2.connect(
    dbname="postgres",
    user="arnaav",
    password="Welcome2023",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()


cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")


cursor.execute("""
CREATE TABLE IF NOT EXISTS website_scrape (
    id UUID PRIMARY KEY,
    title TEXT,
    keywords TEXT,
    content TEXT,
    embedding vector(768)
);
""")
conn.commit()

documents = (
    df["Title"].astype(str) + " " +
    df["Keywords"].astype(str) + " " +
    df["Text"].astype(str)
).tolist()

titles = df["Title"].astype(str).tolist()
keywords = df["Keywords"].astype(str).tolist()
batch_size = 200  
for i in range(0, len(documents), batch_size):
    batch_docs = documents[i:i + batch_size]
    batch_titles = titles[i:i + batch_size]
    batch_keywords = keywords[i:i + batch_size]

    print(f"\nProcessing batch {i//batch_size + 1} ...")

    for j, doc_text in enumerate(batch_docs):
        emb = gemini_embed(doc_text)

        if emb is None:
            print("Skipping due to no embedding.")
            continue

        cursor.execute("""
            INSERT INTO website_scrape (id, title, keywords, content, embedding)
            VALUES (%s, %s, %s, %s, %s::vector);
        """, (
            str(uuid.uuid4()),
            batch_titles[j],
            batch_keywords[j],
            batch_docs[j],
            str(emb)
        ))

    conn.commit()
    print("Batch committed.")

print("\nAll data inserted successfully.")
cursor.close()
conn.close()
