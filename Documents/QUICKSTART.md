# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Setup Environment (1 min)

```bash
# Navigate to project
cd /Users/arnaav/Documents/Qnovate/Dev

# Activate virtual environment
source prod/bin/activate

# Install dependencies (if not already done)
pip install -r requirements.txt
playwright install chromium
```

### Step 2: Configure API Key (1 min)

Create `.env` file:
```bash
echo 'GOOGLE_API_KEY=your_api_key_here' > .env
```

Get your API key from: https://aistudio.google.com/app/apikey

### Step 3: Verify PostgreSQL (1 min)

```bash
# Check if PostgreSQL is running
brew services list | grep postgresql

# If not running, start it
brew services start postgresql

# Test connection
psql -U arnaav -d postgres -c "SELECT 1;"
```

### Step 4: Run the System (2 min)

#### Option A: Use Existing Data (Fastest)

If you already have `website_scrape.csv` and the database populated:

```bash
# Just run the chatbot
python3 main.py
```

#### Option B: Start from Scratch

```bash
# 1. Scrape website (takes 5-10 minutes)
python3 Scrapper.py
# Enter: https://www.shreecement.com

# 2. Generate embeddings (takes 10-15 minutes)
python3 DataBase.py

# 3. Run chatbot
python3 main.py
```

### Step 5: Ask Questions!

```
You: What is Shree Cement?
You: Tell me about sustainability initiatives
You: What are the different types of cement?
You: exit
```

---

## 🎯 Common Commands

### Activate Environment
```bash
source prod/bin/activate
```

### Run Scraper
```bash
python3 Scrapper.py
```

### Generate Embeddings
```bash
python3 DataBase.py
```

### Start Chatbot
```bash
python3 main.py
```

### Check Database
```bash
PGPASSWORD=Welcome2023 psql -U arnaav -d postgres -c "SELECT COUNT(*) FROM website_scrape;"
```

### View Sample Records
```bash
PGPASSWORD=Welcome2023 psql -U arnaav -d postgres -c "SELECT title FROM website_scrape LIMIT 5;"
```

---

## ⚠️ Troubleshooting Quick Fixes

### API Key Not Working
```bash
# Check .env file
cat .env

# Reload environment
source prod/bin/activate
```

### PostgreSQL Not Running
```bash
brew services start postgresql
```

### Rate Limit Hit
```bash
# Wait 1 minute, then try again
# Or increase delay in code:
# RATE_LIMIT_DELAY = 4
```

### Module Not Found
```bash
pip install -r requirements.txt
```

---

## 📊 Expected Timings

| Task | Time | Notes |
|------|------|-------|
| Scrape 200 pages | ~5 min | Depends on website |
| Generate 200 embeddings | ~10 min | With rate limiting |
| Answer 1 question | ~5 sec | Including search |

---

## 🎓 Example Questions to Try

### About the Company
- "What is Shree Cement?"
- "Where are the manufacturing plants located?"
- "What is the company's vision?"

### Products
- "What types of cement do they produce?"
- "Tell me about PPC cement"
- "What is the difference between OPC and PPC?"

### Sustainability
- "What are their sustainability initiatives?"
- "Tell me about carbon reduction targets"
- "What renewable energy projects do they have?"

### Financial
- "What were the financial results?"
- "Tell me about revenue growth"

### Innovation
- "What innovations has the company made?"
- "Tell me about R&D activities"

---

## 🔄 Workflow Summary

```
1. Scrapper.py
   └─> website_scrape.csv (185 records)

2. DataBase.py
   └─> PostgreSQL database with vectors

3. main.py
   └─> Interactive Q&A
```

---

## 💡 Pro Tips

1. **First Time Setup**: Run all three scripts in order
2. **Daily Use**: Just run `main.py`
3. **Update Data**: Re-run `Scrapper.py` and `DataBase.py`
4. **Save API Calls**: Don't re-run `DataBase.py` unless data changed
5. **Monitor Quota**: Check usage at https://ai.dev/usage

---

**Need help? Check the full [README.md](README.md) for detailed documentation.**
