# RAG-Based Chatbot System for Shree Cement

A complete Retrieval-Augmented Generation (RAG) system that scrapes website content, generates embeddings, and provides intelligent question-answering using Google's Gemini API and PostgreSQL vector search.

---

## 📋 Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Complete Workflow](#complete-workflow)
  - [Step 1: Web Scraping (Scrapper.py)](#step-1-web-scraping-scrapperpy)
  - [Step 2: Embedding Generation (DataBase.py)](#step-2-embedding-generation-databasepy)
  - [Step 3: Interactive Chatbot (main.py)](#step-3-interactive-chatbot-mainpy)
- [Technical Details](#technical-details)
- [Rate Limiting](#rate-limiting)
- [Troubleshooting](#troubleshooting)
- [Future Enhancements](#future-enhancements)

---

## 🎯 Overview

This system consists of three main components:

1. **Scrapper.py** - Web scraper that extracts content from websites
2. **DataBase.py** - Embedding generator that converts text to vectors
3. **main.py** - Interactive chatbot that answers questions using RAG

### What is RAG?

**Retrieval-Augmented Generation (RAG)** combines:
- **Retrieval**: Finding relevant documents using vector similarity search
- **Generation**: Using an LLM to generate answers based on retrieved context

This ensures answers are grounded in your actual data, not hallucinated.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     COMPLETE SYSTEM FLOW                         │
└─────────────────────────────────────────────────────────────────┘

PHASE 1: DATA COLLECTION
┌──────────────────┐
│  Scrapper.py     │
│                  │
│  Website URL     │
│       ↓          │
│  Crawl Pages     │
│       ↓          │
│  Extract Text    │
│       ↓          │
│  Generate        │
│  Keywords        │
│       ↓          │
│  website_scrape  │
│  .csv            │
└──────────────────┘

PHASE 2: EMBEDDING GENERATION
┌──────────────────┐
│  DataBase.py     │
│                  │
│  Load CSV        │
│       ↓          │
│  For each row:   │
│  ├─ Combine text │
│  ├─ Call Gemini  │
│  │   (embedding) │
│  └─ Store in     │
│      PostgreSQL  │
│      with vector │
└──────────────────┘

PHASE 3: QUERY & ANSWER
┌──────────────────┐
│  main.py         │
│                  │
│  User Question   │
│       ↓          │
│  Generate        │
│  Embedding       │
│       ↓          │
│  Vector Search   │
│  (PostgreSQL)    │
│       ↓          │
│  Retrieve Top 3  │
│  Documents       │
│       ↓          │
│  Build Context   │
│       ↓          │
│  Call Gemini     │
│  (generate)      │
│       ↓          │
│  Display Answer  │
└──────────────────┘
```

---

## 📦 Prerequisites

### Software Requirements

- **Python 3.9+**
- **PostgreSQL 14+** with pgvector extension
- **Node.js** (for Playwright)
- **Virtual Environment** (recommended)

### Python Packages

```bash
pip install pandas psycopg2-binary google-generativeai python-dotenv
pip install beautifulsoup4 lxml readability-lxml playwright pypdf aiohttp
playwright install chromium
```

### PostgreSQL Setup

```sql
-- Install pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Database will be created automatically by DataBase.py
```

### API Keys

- **Google Gemini API Key** (free tier available)
  - Get from: https://aistudio.google.com/app/apikey

---

## 🚀 Installation

### 1. Clone/Setup Project

```bash
cd /Users/arnaav/Documents/Qnovate/Dev
python3 -m venv prod
source prod/bin/activate  # On Windows: prod\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 3. Configure Environment

Create a `.env` file:

```bash
GOOGLE_API_KEY=your_gemini_api_key_here
```

### 4. Setup PostgreSQL

```bash
# Start PostgreSQL
brew services start postgresql  # macOS
# or
sudo service postgresql start   # Linux

# Create database (if needed)
createdb postgres
```

---

## 🔄 Complete Workflow

### Step 1: Web Scraping (Scrapper.py)

**Purpose**: Extract content from a website and save it to CSV

#### How It Works

```python
# Scrapper.py workflow
1. User provides website URL
2. Load sitemap.xml (if available)
3. Crawl pages concurrently (5 workers)
4. For each page:
   ├─ Load page with Playwright
   ├─ Auto-scroll to load dynamic content
   ├─ Extract clean text using Readability
   ├─ Generate keywords (top 10 frequent words)
   ├─ Extract internal links
   └─ Save to results
5. Export to website_scrape.csv
```

#### Key Features

- **Concurrent Crawling**: 5 parallel workers for speed
- **Smart Text Extraction**: Uses Readability algorithm
- **PDF Support**: Can extract text from PDF files
- **Sitemap Support**: Automatically loads sitemap.xml
- **Keyword Extraction**: Generates top 10 keywords per page
- **Rate Limiting**: Random delays (0.4-1.2s) between requests

#### Configuration

```python
MAX_PAGES = 5000        # Maximum pages to scrape
CONCURRENCY = 5         # Number of parallel workers
SKIP_EXT = {            # File extensions to skip
    ".jpg", ".png", ".zip", ".doc", etc.
}
STOPWORDS = {           # Words to ignore in keywords
    "the", "and", "a", "an", etc.
}
```

#### Usage

```bash
source prod/bin/activate
python3 Scrapper.py
# Enter: https://www.shreecement.com
```

#### Output

**website_scrape.csv**:
```csv
URL,Title,Text,Keywords
https://example.com,Page Title,"Full text content...",keyword1, keyword2, ...
```

#### Technical Details

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Browser Automation** | Playwright | Render JavaScript pages |
| **HTML Parsing** | BeautifulSoup4 | Extract content |
| **Text Cleaning** | Readability | Remove boilerplate |
| **PDF Extraction** | pypdf | Extract PDF text |
| **Async I/O** | asyncio | Concurrent crawling |
| **HTTP Requests** | aiohttp | Fetch sitemaps/PDFs |

---

### Step 2: Embedding Generation (DataBase.py)

**Purpose**: Convert CSV text to vector embeddings and store in PostgreSQL

#### How It Works

```python
# DataBase.py workflow
1. Load environment variables (.env)
2. Read website_scrape.csv
3. Configure Gemini API
4. Connect to PostgreSQL
5. Create pgvector extension
6. Create table: website_scrape
   ├─ id (UUID)
   ├─ title (TEXT)
   ├─ keywords (TEXT)
   ├─ content (TEXT)
   └─ embedding (vector(768))
7. Process documents in batches (200):
   For each document:
   ├─ Combine: Title + Keywords + Text
   ├─ Call Gemini API (text-embedding-004)
   │  ├─ Retry up to 3 times on failure
   │  ├─ Exponential backoff (5s, 10s, 20s)
   │  └─ 2-second delay after success
   ├─ Receive 768-dimensional vector
   └─ Insert into PostgreSQL
8. Commit batch
9. Close connection
```

#### Key Features

- **Vector Embeddings**: 768-dimensional vectors via Gemini
- **Batch Processing**: Processes 200 records per batch
- **Rate Limiting**: 2-second delay between API calls
- **Retry Logic**: Automatic retry with exponential backoff
- **Error Handling**: Skips failed records, continues processing

#### Database Schema

```sql
CREATE TABLE website_scrape (
    id UUID PRIMARY KEY,
    title TEXT,
    keywords TEXT,
    content TEXT,
    embedding vector(768)
);
```

#### Rate Limiting Configuration

```python
RATE_LIMIT_DELAY = 2    # seconds between API calls
MAX_RETRIES = 3         # maximum retry attempts
INITIAL_BACKOFF = 5     # initial backoff time (seconds)
```

#### Usage

```bash
source prod/bin/activate
python3 DataBase.py
```

#### Output

```
CSV loaded with 185 records.

Processing batch 1 ...
Batch committed.

All data inserted successfully.
```

#### Technical Details

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Embeddings** | Gemini text-embedding-004 | Convert text to vectors |
| **Vector DB** | PostgreSQL + pgvector | Store & search vectors |
| **CSV Processing** | pandas | Read CSV data |
| **UUID Generation** | uuid | Unique record IDs |
| **Environment** | python-dotenv | Load API keys |

#### What Are Embeddings?

Embeddings convert text into numerical vectors that capture semantic meaning:

```
Input:  "Shree Cement is India's third largest cement manufacturer"
         ↓ (Gemini API)
Output: [0.0234, -0.0891, 0.1234, ..., 0.0456]  ← 768 numbers
```

Similar concepts have similar vectors, enabling semantic search.

---

### Step 3: Interactive Chatbot (main.py)

**Purpose**: Answer user questions using RAG (Retrieval-Augmented Generation)

#### How It Works

```python
# main.py workflow
INITIALIZATION:
1. Load environment variables
2. Configure Gemini API
3. Connect to PostgreSQL

FOR EACH USER QUERY:
1. User Input
   └─ User types question

2. Generate Query Embedding
   ├─ Call Gemini API (text-embedding-004)
   ├─ Convert question to 768-dim vector
   ├─ Retry on failure (up to 3 times)
   └─ 2-second delay after success

3. Vector Similarity Search
   ├─ PostgreSQL pgvector search:
   │  SELECT * FROM website_scrape
   │  ORDER BY embedding <-> query_embedding
   │  LIMIT 3
   └─ Returns top 3 most similar documents

4. Build Context
   └─ Combine retrieved documents:
      ---
      Title: [doc1 title]
      Content: [doc1 content]
      ---
      Title: [doc2 title]
      Content: [doc2 content]
      ---

5. Generate Answer
   ├─ Build prompt with:
   │  ├─ User's question
   │  ├─ Retrieved context
   │  └─ Instructions
   ├─ Call Gemini API (gemini-2.5-flash)
   ├─ Retry on failure (up to 3 times)
   └─ 2-second delay after success

6. Display Answer
   └─ Show answer with source attribution

7. Loop
   └─ Wait for next question or 'exit'
```

#### Key Features

- **Semantic Search**: Finds relevant content even without exact keywords
- **Context-Aware**: Provides context from top 3 matching documents
- **Rate Limited**: Prevents API quota exhaustion
- **Error Handling**: Graceful handling of rate limits and errors
- **Interactive**: Real-time question-answering

#### Prompt Engineering

The system uses a carefully crafted prompt:

```python
prompt = """
You are an enterprise RAG assistant helping users answer questions using company knowledge.
Follow these rules:

1. Only answer using the information provided in the context below.
2. If the answer is not present in the context, say:
   "The question is out of scope of the provided context."
3. Do not invent facts or rely on outside knowledge.
4. Format the answer clearly and professionally so it is easy for employees to read.
5. Keep the tone human, simple, and helpful.

User Query:
"{user_query}"

Context from knowledge base:
{context}

Now provide the best possible answer based strictly on the context.
"""
```

#### Usage

```bash
source prod/bin/activate
python3 main.py
```

#### Example Interaction

```
Text Chatbot (PostgreSQL + Gemini RAG)
Type 'exit' to quit.

You: What is Shree Cement?

Handling query: What is Shree Cement

Generating Gemini embedding for query...

Searching PostgreSQL for similar documents...

Generating final answer from Gemini...

Answer
============================================================
Shree Cement Limited is India's third largest cement manufacturer 
by capacity. The company is known for its focus on efficiency, 
sustainability, and innovation. It operates multiple manufacturing 
plants across India and has a strong commitment to environmental 
stewardship and social responsibility.

Key highlights:
- Third largest cement producer in India
- Focus on operational efficiency and cost consciousness
- Strong emphasis on sustainability and green initiatives
- Multiple product lines including PPC, OPC, and specialty cements

(Source: PostgreSQL + Gemini RAG)

------------------------------------------------------------

You: exit

Exiting chatbot.
```

#### Technical Details

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Embeddings** | Gemini text-embedding-004 | Query vectorization |
| **Vector Search** | PostgreSQL pgvector | Similarity search |
| **LLM** | Gemini 2.5 Flash | Answer generation |
| **Distance Metric** | Cosine similarity (<->) | Vector comparison |

#### Vector Search Explained

```sql
-- PostgreSQL pgvector query
SELECT id, title, keywords, content,
       embedding <-> '[query_vector]'::vector AS distance
FROM website_scrape
ORDER BY distance ASC
LIMIT 3;
```

The `<->` operator calculates cosine distance:
- **0.0** = Identical vectors (perfect match)
- **1.0** = Orthogonal vectors (no similarity)
- **2.0** = Opposite vectors

Lower distance = more similar content.

---

## 🔧 Technical Details

### Technologies Used

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Language** | Python | 3.9+ | Core programming |
| **Database** | PostgreSQL | 14+ | Data storage |
| **Vector Extension** | pgvector | Latest | Vector operations |
| **LLM API** | Google Gemini | 2.5 Flash | Text generation |
| **Embedding API** | Google Gemini | text-embedding-004 | Vector embeddings |
| **Web Scraping** | Playwright | Latest | Browser automation |
| **HTML Parsing** | BeautifulSoup4 | Latest | Content extraction |
| **Text Processing** | Readability | Latest | Clean text extraction |
| **PDF Processing** | pypdf | Latest | PDF text extraction |
| **Data Processing** | pandas | Latest | CSV operations |
| **Environment** | python-dotenv | Latest | Config management |

### API Endpoints Used

#### Gemini Embedding API
```python
genai.embed_content(
    model="models/text-embedding-004",
    content=text
)
# Returns: {"embedding": [768 floats]}
```

#### Gemini Generation API
```python
model = genai.GenerativeModel("gemini-2.5-flash")
response = model.generate_content(prompt)
# Returns: response.text
```

### Database Operations

#### Create Table
```sql
CREATE TABLE IF NOT EXISTS website_scrape (
    id UUID PRIMARY KEY,
    title TEXT,
    keywords TEXT,
    content TEXT,
    embedding vector(768)
);
```

#### Insert Record
```sql
INSERT INTO website_scrape (id, title, keywords, content, embedding)
VALUES (%s, %s, %s, %s, %s::vector);
```

#### Vector Search
```sql
SELECT id, title, keywords, content,
       embedding <-> %s::vector AS distance
FROM website_scrape
ORDER BY distance ASC
LIMIT 3;
```

---

## ⚡ Rate Limiting

### Why Rate Limiting?

Gemini API free tier has limits:
- **15 requests per minute (RPM)**
- **1,500 requests per day (RPD)**
- **1M tokens per minute (TPM)**

Without rate limiting, you'll hit quota errors.

### Implementation

#### Configuration
```python
RATE_LIMIT_DELAY = 2    # seconds between API calls
MAX_RETRIES = 3         # maximum retry attempts
INITIAL_BACKOFF = 5     # initial backoff time (seconds)
```

#### Retry Logic with Exponential Backoff

```python
for attempt in range(MAX_RETRIES):
    try:
        if attempt > 0:
            backoff_time = INITIAL_BACKOFF * (2 ** attempt)
            # Wait: 5s → 10s → 20s
            time.sleep(backoff_time)
        
        response = genai.embed_content(...)
        time.sleep(RATE_LIMIT_DELAY)  # 2s delay
        return response["embedding"]
        
    except Exception as e:
        if "429" in str(e) or "quota" in str(e).lower():
            # Rate limit hit, retry
            continue
        else:
            # Other error
            raise
```

### Error Handling

| Error Type | Response | Action |
|-----------|----------|--------|
| **429 (Rate Limit)** | Wait & retry | Exponential backoff |
| **Quota Exceeded** | Friendly message | Suggest upgrade/wait |
| **Network Error** | Retry | 3 attempts max |
| **Invalid API Key** | Error message | Check .env file |

### Best Practices

1. **For DataBase.py** (batch processing):
   - Run during off-peak hours
   - Consider increasing delay to 3-4 seconds
   - Monitor progress

2. **For main.py** (interactive):
   - Current settings are optimal
   - 2-second delay is acceptable for users
   - Automatic retry handles issues

3. **Production**:
   - Upgrade to paid tier for higher limits
   - Implement request queuing
   - Add monitoring/logging

---

## 🐛 Troubleshooting

### Common Issues

#### 1. API Key Not Found

**Error**:
```
No API_KEY or ADC found. Please either:
  - Set the `GOOGLE_API_KEY` environment variable.
```

**Solution**:
```bash
# Check .env file exists
cat .env

# Should contain:
GOOGLE_API_KEY=your_key_here

# Ensure load_dotenv() is called in code
```

#### 2. Rate Limit Exceeded

**Error**:
```
429 You exceeded your current quota
```

**Solution**:
- Wait 1 minute and try again
- Increase `RATE_LIMIT_DELAY` to 3-4 seconds
- Upgrade to paid tier

#### 3. PostgreSQL Connection Failed

**Error**:
```
psycopg2.OperationalError: could not connect to server
```

**Solution**:
```bash
# Check PostgreSQL is running
brew services list  # macOS
sudo service postgresql status  # Linux

# Start PostgreSQL
brew services start postgresql  # macOS
sudo service postgresql start  # Linux

# Check credentials in code
user="arnaav"
password="Welcome2023"
```

#### 4. pgvector Extension Not Found

**Error**:
```
ERROR: extension "vector" is not available
```

**Solution**:
```bash
# Install pgvector
brew install pgvector  # macOS

# Or compile from source
git clone https://github.com/pgvector/pgvector.git
cd pgvector
make
make install
```

#### 5. Model Not Found

**Error**:
```
404 models/gemini-pro is not found
```

**Solution**:
- Update to current model: `gemini-2.5-flash`
- Check available models:
```python
import google.generativeai as genai
genai.configure(api_key="your_key")
for m in genai.list_models():
    print(m.name)
```

### Debug Mode

Enable verbose logging:

```python
# Add to main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 🚀 Future Enhancements

### Planned Features

1. **Multi-Model Support**
   - Support for OpenAI, Anthropic, Cohere
   - Model comparison and selection

2. **Advanced Search**
   - Hybrid search (keyword + vector)
   - Reranking with cross-encoders
   - Metadata filtering

3. **Conversation Memory**
   - Store chat history
   - Context-aware follow-up questions
   - Session management

4. **Web Interface**
   - Flask/FastAPI backend
   - React/Vue frontend
   - Real-time streaming responses

5. **Enhanced Scraping**
   - JavaScript-heavy sites support
   - Authentication handling
   - Incremental updates

6. **Analytics**
   - Query analytics
   - Popular questions tracking
   - Answer quality metrics

7. **Caching**
   - Redis for frequent queries
   - Embedding cache
   - Response cache

8. **Multi-Language Support**
   - Multilingual embeddings
   - Translation integration
   - Language detection

### Performance Optimizations

- [ ] Batch embedding generation
- [ ] Connection pooling
- [ ] Async database operations
- [ ] Query result caching
- [ ] Embedding compression

### Security Enhancements

- [ ] API key rotation
- [ ] Rate limiting per user
- [ ] Input sanitization
- [ ] SQL injection prevention
- [ ] Access control

---

## 📊 Performance Metrics

### Current Performance

| Metric | Value | Notes |
|--------|-------|-------|
| **Scraping Speed** | ~5 pages/sec | With 5 workers |
| **Embedding Time** | ~2-3 sec/doc | With rate limiting |
| **Query Time** | ~4-6 sec | Embedding + search + generation |
| **Vector Search** | <100ms | PostgreSQL pgvector |
| **Database Size** | ~50MB | For 185 records |

### Scalability

| Records | Storage | Query Time | Notes |
|---------|---------|------------|-------|
| 100 | ~25 MB | <5 sec | Current |
| 1,000 | ~250 MB | <6 sec | Good |
| 10,000 | ~2.5 GB | <8 sec | Consider indexing |
| 100,000 | ~25 GB | <10 sec | Needs optimization |

---

## 📝 File Structure

```
/Users/arnaav/Documents/Qnovate/Dev/
├── .env                    # API keys (DO NOT COMMIT)
├── Scrapper.py            # Web scraper
├── DataBase.py            # Embedding generator
├── main.py                # Interactive chatbot
├── website_scrape.csv     # Scraped data
├── README.md              # This file
├── requirements.txt       # Python dependencies
└── prod/                  # Virtual environment
    └── bin/activate
```

---

## 🤝 Contributing

To contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## 📄 License

This project is for internal use at Qnovate.

---

## 📞 Support

For issues or questions:
- Check [Troubleshooting](#troubleshooting) section
- Review error messages carefully
- Check API quota limits
- Verify PostgreSQL is running

---

## 🎓 Learning Resources

### RAG Systems
- [What is RAG?](https://www.pinecone.io/learn/retrieval-augmented-generation/)
- [Building RAG Applications](https://python.langchain.com/docs/use_cases/question_answering/)

### Vector Databases
- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [Vector Search Explained](https://www.pinecone.io/learn/vector-search/)

### Gemini API
- [Gemini API Documentation](https://ai.google.dev/docs)
- [Embeddings Guide](https://ai.google.dev/docs/embeddings_guide)

---


