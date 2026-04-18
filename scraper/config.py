"""Configuration constants for the scraper."""
import os

# Search configuration
SEARCH_QUERY = "computer architecture"
TARGET_PAPERS = 50
PAPERS_PER_PAGE = 10

# API configuration
API_BASE_URL = "https://api.semanticscholar.org/graph/v1"
PAPERS_SEARCH_URL = f"{API_BASE_URL}/paper/search"
AUTHORS_URL = f"{API_BASE_URL}/author"

# Request configuration
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 3
RETRY_DELAY = 1  # seconds
BACKOFF_FACTOR = 1.5

# Search-specific configuration (more aggressive retrying)
SEARCH_MAX_RETRIES = 10
SEARCH_RETRY_DELAY = 3  # seconds, longer for search API
SEARCH_PAGE_DELAY = 8  # seconds between pages to avoid rate limits

# Concurrency control (for parallel requests)
MAX_CONCURRENT_REQUESTS = 5

# Output configuration
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")

# Logging
LOG_LEVEL = "INFO"
