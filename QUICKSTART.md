# 🚀 Quick Start Guide

## Automated Pipeline - Now with Interactive URL Input!

### Option 1: Interactive Mode (Easiest!)

Just run the script and it will ask you for the URL:

```bash
python3 pipeline.py
```

**What happens:**
```
======================================================================
                    WEBSITE URL REQUIRED
======================================================================

Please enter the website URL you want to scrape:
Example: https://www.shreecement.com

URL: https://www.shreecement.com

You entered: https://www.shreecement.com
Is this correct? (y/n): y

[Pipeline starts automatically...]
```

### Option 2: Command Line (Quick)

Provide the URL directly:

```bash
python3 pipeline.py --url https://www.shreecement.com
```

### Option 3: Skip Steps (Development)

Use existing data:

```bash
# Will ask for URL
python3 pipeline.py

# Skip scraping (uses existing CSV)
python3 pipeline.py --skip-scrape

# Skip everything, just start chatbot
python3 pipeline.py --skip-scrape --skip-embed
```

---

## 🎯 Usage Examples

### Example 1: First Time User

```bash
# Just run it!
python3 pipeline.py
```

The script will:
1. ✅ Ask you for the website URL
2. ✅ Validate the URL
3. ✅ Confirm with you
4. ✅ Run the complete pipeline

### Example 2: Power User

```bash
# Provide everything upfront
python3 pipeline.py --url https://www.example.com --mode mcp
```

### Example 3: Development Mode

```bash
# Skip time-consuming steps
python3 pipeline.py --skip-scrape --skip-embed
```

---

## 📋 Interactive URL Input Features

### ✅ URL Validation

```
URL: example.com

⚠ URL should start with http:// or https://
Continue anyway? (y/n): n

URL: https://www.example.com
```

### ✅ Confirmation

```
URL: https://www.shreecement.com

You entered: https://www.shreecement.com
Is this correct? (y/n): y

✓ Proceeding with scraping...
```

### ✅ Error Handling

```
URL: 

✗ URL cannot be empty. Please try again.

URL: https://www.example.com
```

---

## 🎨 Complete Workflow

### Interactive Workflow

```bash
$ python3 pipeline.py

======================================================================
                    WEBSITE URL REQUIRED
======================================================================

Please enter the website URL you want to scrape:
Example: https://www.shreecement.com

URL: https://www.shreecement.com

You entered: https://www.shreecement.com
Is this correct? (y/n): y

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
✓ Redis connection OK
✓ All prerequisites met!

[Step 1] Running web scraper...
Target URL: https://www.shreecement.com

[Scraping in progress...]
✓ Scraping completed successfully!
  • Scraped 185 pages

[Step 2] Generating embeddings...
[Embedding in progress...]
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

---

## 🔧 All Available Options

```bash
# Interactive (asks for URL)
python3 pipeline.py

# With URL argument
python3 pipeline.py --url https://www.example.com

# Skip scraping
python3 pipeline.py --skip-scrape

# Skip embedding
python3 pipeline.py --skip-embed

# MCP server mode
python3 pipeline.py --mode mcp

# Don't start chatbot
python3 pipeline.py --no-chat

# Combine options
python3 pipeline.py --url https://www.example.com --mode mcp --no-chat
```

---

## 💡 Pro Tips

### 1. **First Time? Just Run It!**

```bash
python3 pipeline.py
```

The script will guide you through everything.

### 2. **Testing Different Websites?**

```bash
# Interactive mode makes it easy
python3 pipeline.py
# Enter URL when prompted
```

### 3. **Development Workflow**

```bash
# First time: Full pipeline
python3 pipeline.py

# Subsequent runs: Skip everything
python3 pipeline.py --skip-scrape --skip-embed
```

### 4. **Automation**

```bash
# For cron jobs, use --url argument
0 2 * * * cd /path/to/project && python3 pipeline.py --url https://www.example.com --no-chat
```

---

## 🎯 Quick Reference

| What You Want | Command |
|---------------|---------|
| **Easiest start** | `python3 pipeline.py` |
| **Quick with URL** | `python3 pipeline.py --url URL` |
| **Use existing data** | `python3 pipeline.py --skip-scrape --skip-embed` |
| **MCP server** | `python3 pipeline.py --mode mcp` |
| **Just scrape & embed** | `python3 pipeline.py --no-chat` |

---

## 🚨 Common Scenarios

### Scenario 1: "I'm new, what do I do?"

```bash
python3 pipeline.py
```

Just follow the prompts!

### Scenario 2: "I want to update my data"

```bash
python3 pipeline.py
# Enter the same URL when prompted
```

### Scenario 3: "I just want to test the chatbot"

```bash
python3 pipeline.py --skip-scrape --skip-embed
```

### Scenario 4: "I want to use it with Claude Desktop"

```bash
python3 pipeline.py --mode mcp
# Or if data already exists:
python3 pipeline.py --skip-scrape --skip-embed --mode mcp
```

---

## ✅ Summary

**What Changed:**
- ✅ No more required `--url` argument
- ✅ Interactive prompt if URL not provided
- ✅ URL validation and confirmation
- ✅ Friendlier for new users
- ✅ Still supports command-line arguments

**Best Way to Start:**
```bash
python3 pipeline.py
```

That's it! The script will guide you through the rest. 🚀
