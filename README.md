# Semantic Scholar Scraper

A Python-based scraper that collects papers matching "computer architecture" from Semantic Scholar using their public API and enriches them with author citation counts.

## Setup

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the scraper:
```bash
python main.py
```

The scraper will:
1. Search the Semantic Scholar API for papers matching "computer architecture"
2. Collect the first 50 papers (across pages with offset-based pagination)
3. Extract paper metadata and author information
4. Fetch each author's citation count from the API
5. Export results to CSV files in the `output/` directory

### Output Files

- **papers.csv**: Paper metadata (id, title, URL, author names)
- **authors.csv**: Author information (id, name, citation count)
- **paper_authors.csv**: Paper-author relationships with author order

## Configuration

Edit `scraper/config.py` to customize:
- `SEARCH_QUERY`: Search term (default: "computer architecture")
- `TARGET_PAPERS`: Number of papers to collect (default: 50)
- `PAPERS_PER_PAGE`: Results per API request (default: 10)
- `MAX_CONCURRENT_REQUESTS`: Concurrent author API requests (default: 5)

## Technical Details

### Architecture

- **search_scraper.py**: Queries the Semantic Scholar paper search API with pagination
- **author_scraper.py**: Concurrently fetches author citation counts from the API
- **exporter.py**: Writes results to CSV files with proper deduplication
- **pipeline.py**: Orchestrates the entire workflow with logging at each step

### Key Features

- Uses public Semantic Scholar API (no authentication required)
- Threaded concurrency for efficient author data fetching
- Retry logic with exponential backoff for resilience
- Graceful error handling for missing data
- Comprehensive logging at INFO level
- Automatic deduplication of papers and authors

## API Endpoints

- Papers search: `https://api.semanticscholar.org/graph/v1/paper/search`
- Author details: `https://api.semanticscholar.org/graph/v1/author/{author_id}`

See [Semantic Scholar API documentation](https://www.semanticscholar.org/product/api) for details.

## Citation Count Methodology

The scraper uses the **total "Citations" field** from author profile pages, not "Highly Influential Citations". This approach provides a comprehensive view of an author's impact across all their work, not just high-impact papers. The distinction is important:

- **Citations**: Total count across all papers (what we use)
- **Highly Influential Citations**: Subset of citations that exceed a threshold

This gives a more complete picture of an author's scholarly contributions.

## Known Limitations & Production Improvements

### Rate Limiting Issues

During testing, the Semantic Scholar public API experienced significant rate limiting (HTTP 429 errors) and occasional server errors (HTTP 400). This is a constraint of their free tier API and affects any unauthenticated scraper hitting the endpoint repeatedly.

**Current Handling:**
- Exponential backoff: Retries with increasing delays (3s → 4.5s → 6.75s → ... → 76s)
- Up to 10 retries per failed request
- Configurable delays between pages (8 seconds default)
- Graceful degradation: exports whatever data was successfully collected

**Production Improvements** to handle rate limiting at scale:

1. **API Key Authentication** (if available)
   - Semantic Scholar may offer higher rate limits with an API key
   - Implement key rotation to distribute requests across multiple accounts

2. **Request Queuing**
   - Use a queue (Redis, RabbitMQ) to batch requests and control throughput
   - Implement sliding window rate limiting to stay within quotas
   - Add request prioritization for critical papers/authors

3. **Caching Layer**
   - Cache API responses in Redis or SQLite to avoid re-fetching
   - Implement TTL-based cache invalidation (e.g., refresh after 7 days)
   - Reduces API load significantly for repeated queries

4. **Distributed Scraping**
   - Run scraper from multiple IP addresses/networks
   - Implement IP rotation or proxy chains
   - Distribute work across multiple machines

5. **Fallback Strategies**
   - Use alternative APIs (Google Scholar, arXiv, CrossRef)
   - Implement data validation and deduplication across sources
   - Store partial results for manual review

6. **Monitoring & Alerting**
   - Track API response times and error rates
   - Alert on rate limit threshold breaches
   - Log all failures with timestamps for analysis

### Other Limitations

- Some authors may not have public citation counts available
- Citation counts are captured at the time of scraping and may not reflect real-time data
- Public API has no SLA; service may be unavailable or change without notice

## Troubleshooting

### No papers extracted
- Check your internet connection
- Verify Semantic Scholar API is accessible from your network
- Check logs for API error messages (look for "429 Client Error" rate limit messages)
- Wait 1-24 hours if you see persistent 429 errors (IP may be temporarily blocked)
- Try from a different IP address or network

### Missing citation counts
- Some authors may not have public profiles on Semantic Scholar
- API rate limiting may prevent fetching all authors
- Check the console logs for warnings about specific authors
- Some author IDs may be invalid or orphaned
