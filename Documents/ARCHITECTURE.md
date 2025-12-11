# System Architecture Diagram

## Complete RAG System Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         SHREE CEMENT RAG SYSTEM                              │
└─────────────────────────────────────────────────────────────────────────────┘

╔═══════════════════════════════════════════════════════════════════════════╗
║                          PHASE 1: DATA COLLECTION                          ║
╚═══════════════════════════════════════════════════════════════════════════╝

┌──────────────────┐
│  Scrapper.py     │
└────────┬─────────┘
         │
         ├─► Load sitemap.xml
         │   └─► Extract all URLs
         │
         ├─► Concurrent Crawling (5 workers)
         │   ├─► Playwright Browser
         │   ├─► Auto-scroll pages
         │   └─► Extract clean text
         │
         ├─► Keyword Extraction
         │   └─► Top 10 frequent words
         │
         └─► Export CSV
             │
             ▼
    ┌──────────────────────┐
    │ website_scrape.csv   │
    │ ─────────────────    │
    │ URL                  │
    │ Title                │
    │ Text                 │
    │ Keywords             │
    └──────────────────────┘

╔═══════════════════════════════════════════════════════════════════════════╗
║                      PHASE 2: EMBEDDING GENERATION                         ║
╚═══════════════════════════════════════════════════════════════════════════╝

┌──────────────────┐
│  DataBase.py     │
└────────┬─────────┘
         │
         ├─► Load CSV (185 records)
         │
         ├─► For each record:
         │   │
         │   ├─► Combine: Title + Keywords + Text
         │   │
         │   ├─► Call Gemini API
         │   │   ┌─────────────────────────┐
         │   │   │ Google Gemini API       │
         │   │   │ text-embedding-004      │
         │   │   └───────────┬─────────────┘
         │   │               │
         │   │               ▼
         │   │   ┌─────────────────────────┐
         │   │   │ 768-dimensional vector  │
         │   │   │ [0.02, -0.08, 0.12,...] │
         │   │   └───────────┬─────────────┘
         │   │               │
         │   └───────────────┘
         │
         └─► Store in PostgreSQL
             │
             ▼
    ┌──────────────────────────────┐
    │ PostgreSQL Database          │
    │ ──────────────────────       │
    │ Table: website_scrape        │
    │ ┌──────────────────────────┐ │
    │ │ id         UUID          │ │
    │ │ title      TEXT          │ │
    │ │ keywords   TEXT          │ │
    │ │ content    TEXT          │ │
    │ │ embedding  vector(768)   │ │
    │ └──────────────────────────┘ │
    └──────────────────────────────┘

╔═══════════════════════════════════════════════════════════════════════════╗
║                    PHASE 3: QUERY & ANSWER (RAG)                           ║
╚═══════════════════════════════════════════════════════════════════════════╝

┌──────────────────┐
│    main.py       │
└────────┬─────────┘
         │
         ├─► User Input
         │   "What is Shree Cement?"
         │
         ├─► Generate Query Embedding
         │   │
         │   ├─► Call Gemini API
         │   │   ┌─────────────────────────┐
         │   │   │ Google Gemini API       │
         │   │   │ text-embedding-004      │
         │   │   └───────────┬─────────────┘
         │   │               │
         │   │               ▼
         │   │   ┌─────────────────────────┐
         │   │   │ Query Vector            │
         │   │   │ [0.03, -0.07, 0.11,...] │
         │   │   └───────────┬─────────────┘
         │   │               │
         │   └───────────────┘
         │
         ├─► Vector Similarity Search
         │   │
         │   ├─► PostgreSQL pgvector
         │   │   ┌─────────────────────────────────┐
         │   │   │ SELECT * FROM website_scrape    │
         │   │   │ ORDER BY embedding <-> query    │
         │   │   │ LIMIT 3                         │
         │   │   └───────────┬─────────────────────┘
         │   │               │
         │   │               ▼
         │   │   ┌─────────────────────────┐
         │   │   │ Top 3 Similar Docs      │
         │   │   │ ─────────────────       │
         │   │   │ Doc 1 (distance: 0.12)  │
         │   │   │ Doc 2 (distance: 0.18)  │
         │   │   │ Doc 3 (distance: 0.23)  │
         │   │   └───────────┬─────────────┘
         │   │               │
         │   └───────────────┘
         │
         ├─► Build Context
         │   │
         │   ├─► Combine retrieved documents
         │   │   ┌─────────────────────────┐
         │   │   │ Context:                │
         │   │   │ ───────                 │
         │   │   │ Title: About Shree...   │
         │   │   │ Content: Shree Cement...│
         │   │   │ ───────                 │
         │   │   │ Title: Products...      │
         │   │   │ Content: We produce...  │
         │   │   │ ───────                 │
         │   │   │ Title: History...       │
         │   │   │ Content: Founded in...  │
         │   │   └───────────┬─────────────┘
         │   │               │
         │   └───────────────┘
         │
         ├─► Generate Answer
         │   │
         │   ├─► Build Prompt
         │   │   ┌─────────────────────────────────┐
         │   │   │ You are a RAG assistant...      │
         │   │   │                                 │
         │   │   │ User Query: What is Shree...    │
         │   │   │                                 │
         │   │   │ Context: [retrieved docs]       │
         │   │   │                                 │
         │   │   │ Provide answer based on...      │
         │   │   └───────────┬─────────────────────┘
         │   │               │
         │   ├─► Call Gemini API
         │   │   ┌─────────────────────────┐
         │   │   │ Google Gemini API       │
         │   │   │ gemini-2.5-flash        │
         │   │   └───────────┬─────────────┘
         │   │               │
         │   │               ▼
         │   │   ┌─────────────────────────────────┐
         │   │   │ Generated Answer                │
         │   │   │ ───────────────                 │
         │   │   │ Shree Cement Limited is India's │
         │   │   │ third largest cement manu...    │
         │   │   │                                 │
         │   │   │ Key highlights:                 │
         │   │   │ - Third largest producer        │
         │   │   │ - Focus on sustainability       │
         │   │   │ - Multiple product lines        │
         │   │   └───────────┬─────────────────────┘
         │   │               │
         │   └───────────────┘
         │
         └─► Display to User
             │
             ▼
    ┌──────────────────────────────┐
    │ Answer                       │
    │ ════════════════════════════ │
    │ Shree Cement Limited is...   │
    │                              │
    │ (Source: PostgreSQL + Gemini)│
    └──────────────────────────────┘

╔═══════════════════════════════════════════════════════════════════════════╗
║                           KEY COMPONENTS                                   ║
╚═══════════════════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────────────────┐
│ TECHNOLOGIES                                                             │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  Web Scraping:                                                           │
│  ├─ Playwright (Browser Automation)                                     │
│  ├─ BeautifulSoup4 (HTML Parsing)                                       │
│  ├─ Readability (Text Extraction)                                       │
│  └─ pypdf (PDF Processing)                                              │
│                                                                          │
│  Vector Database:                                                        │
│  ├─ PostgreSQL 14+                                                      │
│  └─ pgvector Extension                                                  │
│                                                                          │
│  AI/ML:                                                                  │
│  ├─ Google Gemini API                                                   │
│  │  ├─ text-embedding-004 (Embeddings)                                 │
│  │  └─ gemini-2.5-flash (Text Generation)                              │
│  └─ Vector Similarity Search (Cosine Distance)                          │
│                                                                          │
│  Data Processing:                                                        │
│  ├─ pandas (CSV Operations)                                             │
│  ├─ asyncio (Concurrent Processing)                                     │
│  └─ python-dotenv (Configuration)                                       │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘

╔═══════════════════════════════════════════════════════════════════════════╗
║                          DATA FLOW SUMMARY                                 ║
╚═══════════════════════════════════════════════════════════════════════════╝

Website → Scrapper.py → CSV → DataBase.py → PostgreSQL → main.py → User
  │           │          │         │            │          │         │
  │           │          │         │            │          │         │
  └─HTML──────┴─Text─────┴─Gemini──┴─Vectors────┴─Search───┴─Answer──┘

╔═══════════════════════════════════════════════════════════════════════════╗
║                         RATE LIMITING FLOW                                 ║
╚═══════════════════════════════════════════════════════════════════════════╝

API Call
   │
   ├─► Attempt 1
   │   ├─ Success → Wait 2s → Continue
   │   └─ Fail → Wait 5s → Retry
   │
   ├─► Attempt 2
   │   ├─ Success → Wait 2s → Continue
   │   └─ Fail → Wait 10s → Retry
   │
   └─► Attempt 3
       ├─ Success → Wait 2s → Continue
       └─ Fail → Error Message

Exponential Backoff: 5s → 10s → 20s
Rate Limit Delay: 2s between all calls

╔═══════════════════════════════════════════════════════════════════════════╗
║                        VECTOR SEARCH EXPLAINED                             ║
╚═══════════════════════════════════════════════════════════════════════════╝

Query: "What is Shree Cement?"
   │
   ├─► Convert to vector: [0.03, -0.07, 0.11, ..., 0.05]
   │
   ├─► Compare with all document vectors in database
   │   │
   │   ├─► Doc 1: [0.04, -0.08, 0.10, ...] → Distance: 0.12 ✓ (Most similar)
   │   ├─► Doc 2: [0.02, -0.06, 0.13, ...] → Distance: 0.18 ✓
   │   ├─► Doc 3: [0.05, -0.09, 0.09, ...] → Distance: 0.23 ✓
   │   ├─► Doc 4: [0.91, 0.45, -0.82, ...] → Distance: 1.87 ✗
   │   └─► Doc 5: [-0.23, 0.67, 0.34, ...] → Distance: 1.92 ✗
   │
   └─► Return top 3 closest matches

Distance Metric: Cosine Similarity (<->)
- 0.0 = Identical (perfect match)
- 1.0 = Orthogonal (no similarity)
- 2.0 = Opposite (completely different)

Lower distance = More similar content

╔═══════════════════════════════════════════════════════════════════════════╗
║                          FILE STRUCTURE                                    ║
╚═══════════════════════════════════════════════════════════════════════════╝

/Users/arnaav/Documents/Qnovate/Dev/
│
├── .env                      # API keys (NEVER commit to git)
│   └── GOOGLE_API_KEY=...
│
├── Scrapper.py              # Web scraper
│   ├── Playwright automation
│   ├── Text extraction
│   └── Keyword generation
│
├── DataBase.py              # Embedding generator
│   ├── CSV reader
│   ├── Gemini API calls
│   └── PostgreSQL writer
│
├── main.py                  # Interactive chatbot
│   ├── Query embedding
│   ├── Vector search
│   └── Answer generation
│
├── website_scrape.csv       # Scraped data (185 records)
│   ├── URL
│   ├── Title
│   ├── Text
│   └── Keywords
│
├── README.md                # Full documentation
├── QUICKSTART.md            # Quick start guide
├── ARCHITECTURE.md          # This file
├── requirements.txt         # Python dependencies
│
└── prod/                    # Virtual environment
    └── bin/activate

╔═══════════════════════════════════════════════════════════════════════════╗
║                        PERFORMANCE METRICS                                 ║
╚═══════════════════════════════════════════════════════════════════════════╝

┌─────────────────────┬──────────────┬─────────────────────────┐
│ Operation           │ Time         │ Notes                   │
├─────────────────────┼──────────────┼─────────────────────────┤
│ Scrape 1 page       │ ~1 sec       │ Depends on page size    │
│ Scrape 200 pages    │ ~5 min       │ With 5 workers          │
│ Generate 1 embed    │ ~2-3 sec     │ With rate limiting      │
│ Generate 200 embeds │ ~10 min      │ With rate limiting      │
│ Vector search       │ <100 ms      │ PostgreSQL pgvector     │
│ Generate answer     │ ~2-3 sec     │ Gemini 2.5 Flash        │
│ Total query time    │ ~5-6 sec     │ Embed + search + answer │
└─────────────────────┴──────────────┴─────────────────────────┘

╔═══════════════════════════════════════════════════════════════════════════╗
║                           API USAGE                                        ║
╚═══════════════════════════════════════════════════════════════════════════╝

Free Tier Limits (Gemini API):
├─ 15 requests per minute (RPM)
├─ 1,500 requests per day (RPD)
└─ 1M tokens per minute (TPM)

With Rate Limiting (2s delay):
├─ Theoretical max: 30 requests/min
├─ Actual safe rate: ~15 requests/min
└─ Daily capacity: ~1,500 requests

API Calls Per Operation:
├─ DataBase.py: 185 calls (one per record)
├─ main.py query: 2 calls (1 embed + 1 generate)
└─ 100 queries: 200 API calls

╔═══════════════════════════════════════════════════════════════════════════╗
║                      SECURITY CONSIDERATIONS                               ║
╚═══════════════════════════════════════════════════════════════════════════╝

✓ API keys stored in .env (not in code)
✓ .env file in .gitignore (never committed)
✓ PostgreSQL password not hardcoded (should use env vars)
✓ Input sanitization for SQL queries
✓ Rate limiting prevents abuse
✓ Error messages don't expose sensitive info

⚠ TODO:
- Move PostgreSQL credentials to .env
- Add user authentication
- Implement access control
- Add request logging
- Set up monitoring

```

---

**For detailed documentation, see [README.md](README.md)**
