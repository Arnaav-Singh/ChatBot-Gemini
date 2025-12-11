# 🤖 Automated RAG Pipeline Guide

## Overview

I've created **two automation scripts** that handle the complete workflow:
1. **Scrape** website → 2. **Generate** embeddings → 3. **Start** chatbot

No more running scripts manually!

---

## 🚀 Quick Start

### Option 1: Python Script (Recommended)

```bash
# Full pipeline
python3 pipeline.py --url https://www.shreecement.com

# Skip scraping (use existing CSV)
python3 pipeline.py --skip-scrape

# Start MCP server instead of chatbot
python3 pipeline.py --url https://www.shreecement.com --mode mcp
```

### Option 2: Bash Script (Simple)

```bash
# Interactive chatbot
./run_pipeline.sh https://www.shreecement.com

# MCP server
./run_pipeline.sh https://www.shreecement.com mcp
```

---

## 📋 What Each Script Does

### Pipeline Flow

```
┌─────────────────────────────────────────────────────────┐
│                   AUTOMATED PIPELINE                     │
└─────────────────────────────────────────────────────────┘

Step 0: Prerequisites Check
├─ Python version
├─ Virtual environment
├─ Required files
├─ PostgreSQL connection
└─ Redis connection

Step 1: Web Scraping (Scrapper.py)
├─ Crawl website
├─ Extract content
├─ Generate keywords
└─ Save to website_scrape.csv

Step 2: Embedding Generation (DataBase.py)
├─ Load CSV
├─ Generate embeddings via Gemini
├─ Store in PostgreSQL
└─ Cache embeddings in Redis

Step 3: Start Chatbot
├─ Interactive mode (main.py)
└─ OR MCP server mode (mcp_server.py)
```

---

## 🎯 Usage Examples

### Example 1: Complete Fresh Start

```bash
# Scrape new website, generate embeddings, start chatbot
python3 pipeline.py --url https://www.example.com
```

**What happens:**
1. ✓ Checks prerequisites
2. ✓ Scrapes website (~5-10 min)
3. ✓ Generates embeddings (~10-15 min)
4. ✓ Starts interactive chatbot

### Example 2: Update Existing Data

```bash
# Re-scrape and re-embed
python3 pipeline.py --url https://www.shreecement.com
```

**What happens:**
- Overwrites existing CSV
- Regenerates all embeddings
- Fresh start with latest data

### Example 3: Use Existing Data

```bash
# Skip scraping and embedding, just start chatbot
python3 pipeline.py --skip-scrape --skip-embed
```

**What happens:**
- Uses existing `website_scrape.csv`
- Uses existing database embeddings
- Starts chatbot immediately

### Example 4: MCP Server Mode

```bash
# Full pipeline, then start MCP server
python3 pipeline.py --url https://www.shreecement.com --mode mcp
```

**What happens:**
1. Scrapes website
2. Generates embeddings
3. Starts MCP server (for Claude Desktop)

### Example 5: Just Scrape and Embed

```bash
# Don't start chatbot
python3 pipeline.py --url https://www.shreecement.com --no-chat
```

**What happens:**
- Completes scraping and embedding
- Shows summary
- Exits (doesn't start chatbot)

---

## 🔧 Command-Line Options

### Python Script (`pipeline.py`)

| Option | Description | Example |
|--------|-------------|---------|
| `--url URL` | Website to scrape | `--url https://example.com` |
| `--skip-scrape` | Use existing CSV | `--skip-scrape` |
| `--skip-embed` | Use existing embeddings | `--skip-embed` |
| `--mode MODE` | Chatbot mode (interactive/mcp) | `--mode mcp` |
| `--no-chat` | Don't start chatbot | `--no-chat` |

### Bash Script (`run_pipeline.sh`)

```bash
./run_pipeline.sh <url> [mode]

# Examples
./run_pipeline.sh https://example.com
./run_pipeline.sh https://example.com mcp
```

---

## 📊 Output Examples

### Successful Run

```
======================================================================
                    AUTOMATED RAG PIPELINE
======================================================================

Mode: interactive
Skip scraping: False
Skip embedding: False

[Step 0] Checking prerequisites...
✓ Python 3.14
✓ Virtual environment found
✓ Found Scrapper.py
✓ Found DataBase.py
✓ Found main.py
✓ Found .env
✓ PostgreSQL connection OK
⚠ Redis not available (cache will be disabled)
✓ All prerequisites met!

[Step 1] Running web scraper...
Target URL: https://www.shreecement.com

CSV loaded with 185 records.
✓ Scraping completed successfully!
  • Scraped 185 pages

[Step 2] Generating embeddings...

Processing batch 1 ...
Batch committed.

All data inserted successfully.
✓ Embeddings generated successfully!

======================================================================
                       PIPELINE SUMMARY
======================================================================

Total time: 892.3 seconds
  • Scraping: 312.1s
  • Embedding: 580.2s

Database: 185 documents with embeddings

✓ Pipeline completed successfully!

[Step 3] Starting chatbot...

======================================================================
Chatbot is now running!
Type your questions or 'exit' to quit
======================================================================

🤖 Shree Cement AI Assistant
============================================================
Ask me anything about the company!

Commands: 'help' for options, 'exit' to quit

You:
```

### With Skipped Steps

```
[Step 1] Skipping scraping (using existing CSV)
[Step 2] Skipping embedding (using existing database)
[Step 3] Starting chatbot...
```

---

## ⏱️ Expected Timings

| Step | Time | Notes |
|------|------|-------|
| Prerequisites | ~5 sec | Quick checks |
| Scraping | 5-15 min | Depends on website size |
| Embedding | 10-20 min | Depends on document count |
| **Total** | **15-35 min** | For ~200 pages |

With `--skip-scrape --skip-embed`: **Instant** (just starts chatbot)

---

## 🛠️ Troubleshooting

### Error: "Prerequisites check failed"

**Problem:** Missing dependencies or services

**Solutions:**
```bash
# Install missing packages
source prod/bin/activate
pip install -r requirements.txt

# Start PostgreSQL
brew services start postgresql

# Start Redis (optional)
brew services start redis
```

### Error: "Scraper failed"

**Problem:** Website blocking or network issues

**Solutions:**
- Check internet connection
- Try different URL
- Check if website allows scraping
- Increase timeout in Scrapper.py

### Error: "Embedding generation failed"

**Problem:** API quota exceeded or connection issues

**Solutions:**
- Wait for quota reset
- Check GOOGLE_API_KEY in .env
- Reduce batch size in DataBase.py
- Try again later

### Error: "CSV file not created"

**Problem:** Scraper didn't complete successfully

**Solutions:**
- Check Scrapper.py output for errors
- Verify URL is accessible
- Check disk space

---

## 🎨 Customization

### Change Scraping Limits

Edit `Scrapper.py`:
```python
MAX_PAGES = 5000  # Change to your desired limit
CONCURRENCY = 5   # Number of parallel workers
```

### Change Embedding Batch Size

Edit `DataBase.py`:
```python
BATCH_SIZE = 200  # Process 200 at a time
```

### Change Chatbot Settings

Edit `main.py`:
```python
TOP_K_DOCUMENTS = 10  # Number of documents to retrieve
```

---

## 📅 Scheduling Automation

### Daily Update (Cron Job)

```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 2 AM)
0 2 * * * cd /Users/arnaav/Documents/Qnovate/Dev && python3 pipeline.py --url https://www.shreecement.com --no-chat >> pipeline.log 2>&1
```

### Weekly Full Refresh

```bash
# Runs every Sunday at 3 AM
0 3 * * 0 cd /Users/arnaav/Documents/Qnovate/Dev && python3 pipeline.py --url https://www.shreecement.com --no-chat
```

---

## 🔄 Update Workflow

### Scenario 1: Website Content Changed

```bash
# Re-scrape and re-embed
python3 pipeline.py --url https://www.shreecement.com
```

### Scenario 2: Just Want Fresh Embeddings

```bash
# Use existing CSV, regenerate embeddings
python3 pipeline.py --skip-scrape
```

### Scenario 3: Quick Test

```bash
# Use everything as-is, just start chatbot
python3 pipeline.py --skip-scrape --skip-embed
```

---

## 📦 What Gets Created

```
/Users/arnaav/Documents/Qnovate/Dev/
├── website_scrape.csv          # Scraped data
├── pipeline.log                # Automation logs (if using cron)
└── PostgreSQL database
    └── website_scrape table    # Embeddings stored here
```

---

## 🎯 Best Practices

### 1. **First Time Setup**

```bash
# Full pipeline
python3 pipeline.py --url https://www.shreecement.com
```

### 2. **Daily Development**

```bash
# Skip time-consuming steps
python3 pipeline.py --skip-scrape --skip-embed
```

### 3. **Weekly Refresh**

```bash
# Update data weekly
python3 pipeline.py --url https://www.shreecement.com --no-chat
```

### 4. **Production Deployment**

```bash
# Use MCP server mode
python3 pipeline.py --url https://www.shreecement.com --mode mcp
```

---

## 🚨 Important Notes

### ⚠️ API Costs

- Scraping: Free
- Embedding: ~$0.02 per 1000 documents
- Chatbot: ~$0.002 per query (cached queries = $0)

### ⚠️ Time Commitment

- First run: 15-35 minutes
- Subsequent runs with `--skip-*`: Seconds

### ⚠️ Data Persistence

- CSV: Overwritten on each scrape
- Database: Overwritten on each embed
- Cache: Persists until cleared

---

## 💡 Pro Tips

1. **Use `--skip-embed` during development** to save API costs
2. **Schedule nightly updates** with cron for fresh data
3. **Monitor `pipeline.log`** for automated runs
4. **Clear cache** after re-embedding for accurate results
5. **Test with `--no-chat`** before production deployment

---

## 📖 Summary

### What You Have Now

✅ **Fully automated pipeline** - One command does everything
✅ **Flexible options** - Skip steps as needed
✅ **Two modes** - Interactive chatbot or MCP server
✅ **Error handling** - Clear messages and recovery
✅ **Progress tracking** - See what's happening
✅ **Time estimates** - Know how long it will take

### Quick Reference

```bash
# Full automation
python3 pipeline.py --url https://www.shreecement.com

# Quick start (existing data)
python3 pipeline.py --skip-scrape --skip-embed

# MCP server
python3 pipeline.py --skip-scrape --skip-embed --mode mcp

# Help
python3 pipeline.py --help
```

---

**Ready to automate!** 🚀

Run your first automated pipeline:
```bash
python3 pipeline.py --url https://www.shreecement.com
```

Then grab a coffee ☕ while it works!
