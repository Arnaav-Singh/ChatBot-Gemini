#!/usr/bin/env python3
"""
Automated RAG Pipeline
======================
Automates the complete workflow:
1. Scrape website
2. Generate embeddings
3. Start chatbot

Usage:
    python3 pipeline.py --url https://www.shreecement.com
    python3 pipeline.py --skip-scrape  # Use existing CSV
    python3 pipeline.py --skip-embed   # Use existing embeddings
"""

import sys
import os
import subprocess
import argparse
import time
from pathlib import Path

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(message):
    """Print formatted header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{message.center(70)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.ENDC}\n")


def print_step(step_num, message):
    """Print step information."""
    print(f"{Colors.OKCYAN}{Colors.BOLD}[Step {step_num}]{Colors.ENDC} {message}")


def print_success(message):
    """Print success message."""
    print(f"{Colors.OKGREEN}✓ {message}{Colors.ENDC}")


def print_error(message):
    """Print error message."""
    print(f"{Colors.FAIL}✗ {message}{Colors.ENDC}")


def print_warning(message):
    """Print warning message."""
    print(f"{Colors.WARNING}⚠ {message}{Colors.ENDC}")


def check_prerequisites():
    """Check if all prerequisites are met."""
    print_step(0, "Checking prerequisites...")
    
    issues = []
    
    # Check Python version
    if sys.version_info < (3, 9):
        issues.append("Python 3.9+ required")
    else:
        print_success(f"Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Check virtual environment
    venv_path = Path("prod/bin/activate")
    if not venv_path.exists():
        issues.append("Virtual environment 'prod' not found")
    else:
        print_success("Virtual environment found")
    
    # Check required files
    required_files = ["Scrapper.py", "DataBase.py", "main.py", ".env"]
    for file in required_files:
        if not Path(file).exists():
            issues.append(f"Missing file: {file}")
        else:
            print_success(f"Found {file}")
    
    # Check PostgreSQL
    try:
        result = subprocess.run(
            ["psql", "-U", "arnaav", "-d", "postgres", "-c", "SELECT 1;"],
            capture_output=True,
            timeout=5,
            env={**os.environ, "PGPASSWORD": "Welcome2023"}
        )
        if result.returncode == 0:
            print_success("PostgreSQL connection OK")
        else:
            issues.append("Cannot connect to PostgreSQL")
    except Exception as e:
        issues.append(f"PostgreSQL check failed: {e}")
    
    # Check Redis
    try:
        result = subprocess.run(
            ["redis-cli", "ping"],
            capture_output=True,
            timeout=5
        )
        if result.returncode == 0 and b"PONG" in result.stdout:
            print_success("Redis connection OK")
        else:
            print_warning("Redis not available (cache will be disabled)")
    except Exception:
        print_warning("Redis not available (cache will be disabled)")
    
    if issues:
        print_error("Prerequisites check failed:")
        for issue in issues:
            print(f"  • {issue}")
        return False
    
    print_success("All prerequisites met!")
    return True


def run_scraper(url):
    """Run the web scraper."""
    print_step(1, "Running web scraper...")
    print(f"Target URL: {url}\n")
    
    try:
        # Run scraper with URL input (uses current Python interpreter)
        process = subprocess.Popen(
            [sys.executable, "Scrapper.py"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Send URL to scraper
        stdout, stderr = process.communicate(input=url + "\n", timeout=600)
        
        print(stdout)
        
        if process.returncode == 0:
            # Check if CSV was created
            if Path("website_scrape.csv").exists():
                print_success("Scraping completed successfully!")
                
                # Show CSV stats
                import pandas as pd
                df = pd.read_csv("website_scrape.csv")
                print(f"  • Scraped {len(df)} pages")
                return True
            else:
                print_error("CSV file not created")
                return False
        else:
            print_error("Scraper failed")
            print(stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print_error("Scraper timed out (10 minutes)")
        return False
    except Exception as e:
        print_error(f"Scraper error: {e}")
        return False


def run_embeddings():
    """Generate embeddings and store in database."""
    print_step(2, "Generating embeddings...")
    
    # Check if CSV exists
    if not Path("website_scrape.csv").exists():
        print_error("website_scrape.csv not found")
        return False
    
    try:
        # Run embedding generator (uses current Python interpreter)
        process = subprocess.Popen(
            [sys.executable, "DataBase.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Stream output
        for line in process.stdout:
            print(line, end='')
        
        process.wait()
        
        if process.returncode == 0:
            print_success("Embeddings generated successfully!")
            return True
        else:
            stderr = process.stderr.read()
            print_error("Embedding generation failed")
            print(stderr)
            return False
            
    except Exception as e:
        print_error(f"Embedding error: {e}")
        return False


def start_chatbot(mode="interactive"):
    """Start the chatbot."""
    print_step(3, "Starting chatbot...")
    
    if mode == "interactive":
        print("\n" + "="*70)
        print("Chatbot is now running!")
        print("Type your questions or 'exit' to quit")
        print("="*70 + "\n")
        
        try:
            # Run chatbot interactively (uses current Python interpreter)
            subprocess.run([sys.executable, "main.py"])
        except KeyboardInterrupt:
            print("\n\nChatbot stopped by user")
    
    elif mode == "mcp":
        print("\n" + "="*70)
        print("MCP Server is now running!")
        print("Connect from Claude Desktop or other MCP clients")
        print("Press Ctrl+C to stop")
        print("="*70 + "\n")
        
        try:
            # Run MCP server (uses current Python interpreter)
            subprocess.run([sys.executable, "mcp_server.py"])
        except KeyboardInterrupt:
            print("\n\nMCP Server stopped by user")


def show_summary(scrape_time, embed_time):
    """Show pipeline summary."""
    print_header("PIPELINE SUMMARY")
    
    print(f"Total time: {scrape_time + embed_time:.1f} seconds")
    print(f"  • Scraping: {scrape_time:.1f}s")
    print(f"  • Embedding: {embed_time:.1f}s")
    
    # Show database stats
    try:
        import psycopg2
        conn = psycopg2.connect(
            dbname="postgres",
            user="arnaav",
            password="Welcome2023",
            host="localhost",
            port="5432"
        )
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM website_scrape")
        count = cursor.fetchone()[0]
        print(f"\nDatabase: {count} documents with embeddings")
        cursor.close()
        conn.close()
    except:
        pass
    
    print(f"\n{Colors.OKGREEN}✓ Pipeline completed successfully!{Colors.ENDC}\n")


def main():
    """Main pipeline execution."""
    parser = argparse.ArgumentParser(
        description="Automated RAG Pipeline: Scrape → Embed → Chat",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full pipeline with URL
  python3 pipeline.py --url https://www.shreecement.com
  
  # Skip scraping, use existing CSV
  python3 pipeline.py --skip-scrape
  
  # Skip embedding, use existing database
  python3 pipeline.py --skip-scrape --skip-embed
  
  # Start MCP server instead of interactive chatbot
  python3 pipeline.py --skip-scrape --skip-embed --mode mcp
        """
    )
    
    parser.add_argument(
        "--url",
        type=str,
        help="Website URL to scrape (required unless --skip-scrape)"
    )
    
    parser.add_argument(
        "--skip-scrape",
        action="store_true",
        help="Skip scraping, use existing website_scrape.csv"
    )
    
    parser.add_argument(
        "--skip-embed",
        action="store_true",
        help="Skip embedding generation, use existing database"
    )
    
    parser.add_argument(
        "--mode",
        choices=["interactive", "mcp"],
        default="interactive",
        help="Chatbot mode: interactive (terminal) or mcp (server)"
    )
    
    parser.add_argument(
        "--no-chat",
        action="store_true",
        help="Don't start chatbot after pipeline"
    )
    
    args = parser.parse_args()
    
    # Get URL interactively if not provided and scraping is needed
    if not args.skip_scrape and not args.url:
        print_header("WEBSITE URL REQUIRED")
        print("Please enter the website URL you want to scrape:")
        print("Example: https://www.shreecement.com\n")
        
        while True:
            url_input = input("URL: ").strip()
            
            if not url_input:
                print_error("URL cannot be empty. Please try again.")
                continue
            
            # Basic URL validation
            if not url_input.startswith(('http://', 'https://')):
                print_warning("URL should start with http:// or https://")
                confirm = input("Continue anyway? (y/n): ").strip().lower()
                if confirm != 'y':
                    continue
            
            # Confirm URL
            print(f"\nYou entered: {url_input}")
            confirm = input("Is this correct? (y/n): ").strip().lower()
            
            if confirm == 'y':
                args.url = url_input
                break
            else:
                print("Let's try again.\n")
    
    # Print banner
    print_header("AUTOMATED RAG PIPELINE")
    print(f"Mode: {args.mode}")
    print(f"Skip scraping: {args.skip_scrape}")
    print(f"Skip embedding: {args.skip_embed}")
    
    # Check prerequisites
    if not check_prerequisites():
        sys.exit(1)
    
    scrape_time = 0
    embed_time = 0
    
    # Step 1: Scraping
    if not args.skip_scrape:
        start_time = time.time()
        if not run_scraper(args.url):
            print_error("Pipeline failed at scraping stage")
            sys.exit(1)
        scrape_time = time.time() - start_time
    else:
        print_step(1, "Skipping scraping (using existing CSV)")
        if not Path("website_scrape.csv").exists():
            print_error("website_scrape.csv not found!")
            sys.exit(1)
    
    # Step 2: Embedding
    if not args.skip_embed:
        start_time = time.time()
        if not run_embeddings():
            print_error("Pipeline failed at embedding stage")
            sys.exit(1)
        embed_time = time.time() - start_time
    else:
        print_step(2, "Skipping embedding (using existing database)")
    
    # Show summary
    if not args.skip_scrape or not args.skip_embed:
        show_summary(scrape_time, embed_time)
    
    # Step 3: Start chatbot
    if not args.no_chat:
        start_chatbot(mode=args.mode)
    else:
        print_step(3, "Skipping chatbot (--no-chat specified)")
        print("\nTo start chatbot manually:")
        print("  Interactive: python3 main.py")
        print("  MCP Server:  python3 mcp_server.py")


if __name__ == "__main__":
    main()
