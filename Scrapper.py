import asyncio
import re
import random
import io
from urllib.parse import urlparse, urljoin

import pandas as pd
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from readability import Document
import aiohttp
import xml.etree.ElementTree as ET
from pypdf import PdfReader

MAX_PAGES = 5000
CONCURRENCY = 5
VISITED = set()
QUEUE = asyncio.Queue()
RESULTS = []

STOPWORDS = {
    "the","and","a","an","to","of","in","is","it","with","for","on","that","this",
    "by","as","at","from","or","are","be","was","were","but","not","have","has","had",
    "you","your","we","our","their","they","he","she","them","will","can","about"
}

SKIP_EXT = {
    ".jpg",".png",".jpeg",".gif",".svg",
    ".zip",".doc",".docx",".ppt",".pptx",
    ".xls",".xlsx"
}

def extract_clean_text(html: str) -> str:
    doc = Document(html)
    readable_html = doc.summary(html_partial=True)
    soup = BeautifulSoup(readable_html, "lxml")
    for tag in soup(["script","style","nav","footer","header","form","aside","button"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    collapsed = "\n".join(lines)
    collapsed = re.sub(r"\n{2,}", "\n", collapsed)
    return collapsed.strip()

def extract_keywords(text: str, max_keywords=10):
    words = re.findall(r"\b[a-zA-Z]{4,}\b", text.lower())
    words = [w for w in words if w not in STOPWORDS]
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    top_keywords = [w for w, c in sorted_words[:max_keywords]]
    return ", ".join(top_keywords)

async def auto_scroll(page):
    prev = None
    while True:
        cur = await page.evaluate("document.body.scrollHeight")
        if prev == cur:
            break
        prev = cur
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(1)

def extract_links(html: str, base_url: str, domain: str):
    soup = BeautifulSoup(html, "lxml")
    result = []
    for tag in soup.find_all("a", href=True):
        link = tag["href"]
        abs_url = urljoin(base_url, link)
        parsed = urlparse(abs_url)
        if parsed.netloc != domain:
            continue
        clean = abs_url.split("#")[0]
        if any(clean.endswith(ext) for ext in SKIP_EXT):
            continue
        result.append(clean)
    return list(set(result))

async def scrape_pdf(url):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=30) as resp:
                if resp.status != 200:
                    return None, []
                data = await resp.read()
        reader = PdfReader(io.BytesIO(data))
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        text = text.strip()
        keywords = extract_keywords(text)
        title = url.split("/")[-1]
        return {"URL": url, "Title": title, "Text": text, "Keywords": keywords}, []
    except:
        return None, []

async def scrape_page(browser, url: str, domain: str):
    if url.lower().endswith(".pdf"):
        return await scrape_pdf(url)

    page = await browser.new_page()
    try:
        await page.goto(url, wait_until="networkidle", timeout=45000)
        await auto_scroll(page)
        html = await page.content()
    except:
        await page.close()
        return None, []

    soup = BeautifulSoup(html, "lxml")
    title = soup.title.string.strip() if soup.title else "No Title"
    text = extract_clean_text(html)
    keywords = extract_keywords(text)

    record = {"URL": url, "Title": title, "Text": text, "Keywords": keywords}
    links = extract_links(html, url, domain)

    await page.close()
    return record, links

async def worker(browser, domain):
    while True:
        url = await QUEUE.get()
        if url is None:
            return
        try:
            if len(VISITED) >= MAX_PAGES:
                return
            if url not in VISITED:
                VISITED.add(url)
                record, links = await scrape_page(browser, url, domain)
                if record:
                    RESULTS.append(record)
                for link in links:
                    if link not in VISITED:
                        await QUEUE.put(link)
                await asyncio.sleep(random.uniform(0.4, 1.2))
        finally:
            QUEUE.task_done()

async def load_sitemap(start_url):
    domain = urlparse(start_url).scheme + "://" + urlparse(start_url).netloc
    sitemap_url = urljoin(domain, "/sitemap.xml")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(sitemap_url, timeout=10) as resp:
                if resp.status != 200:
                    return []
                text = await resp.text()
                root = ET.fromstring(text)
                urls = []
                for loc in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
                    urls.append(loc.text.strip())
                return urls
    except:
        return []

async def crawl(start_url: str):
    parsed = urlparse(start_url)
    domain = parsed.netloc
    sitemap_urls = await load_sitemap(start_url)
    for u in sitemap_urls:
        await QUEUE.put(u)
    await QUEUE.put(start_url)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        tasks = [asyncio.create_task(worker(browser, domain)) for _ in range(CONCURRENCY)]
        await QUEUE.join()
        for _ in tasks:
            await QUEUE.put(None)
        await asyncio.gather(*tasks)
        await browser.close()

def save_csv():
    df = pd.DataFrame(RESULTS)
    df.to_csv("website_scrape.csv", index=False)

async def main():
    url = input("Enter full website URL: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    await crawl(url)
    save_csv()

if __name__ == "__main__":
    asyncio.run(main())
