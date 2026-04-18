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

## Known Limitations

- API may rate-limit requests; adjust `MAX_CONCURRENT_REQUESTS` or add delays if needed
- Some authors may not have citation counts available
- Citation counts are captured at the time of scraping

## Troubleshooting

### No papers extracted
- Check your internet connection
- Verify Semantic Scholar API is accessible
- Check logs for API error messages

### Missing citation counts
- Some authors may not have public profiles
- API rate limiting may prevent fetching all authors
- Check the console logs for warnings about specific authors
