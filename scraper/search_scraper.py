"""Scraper for Semantic Scholar search results using the public API."""
import logging
import time
from typing import List, Tuple

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import (
    PAPERS_SEARCH_URL,
    SEARCH_QUERY,
    TARGET_PAPERS,
    PAPERS_PER_PAGE,
    REQUEST_TIMEOUT,
    SEARCH_MAX_RETRIES,
    SEARCH_RETRY_DELAY,
    SEARCH_PAGE_DELAY,
    BACKOFF_FACTOR,
)
from .models import Paper, Author

logger = logging.getLogger(__name__)

# User agent to identify requests
USER_AGENT = "Semantic Scholar Scraper (https://github.com/user/ocbridge_scraper)"
HEADERS = {
    "User-Agent": USER_AGENT,
}


def create_session():
    """Create a requests session with retry logic and backoff."""
    session = requests.Session()
    retry_strategy = Retry(
        total=0,  # We handle retries ourselves
        connect=0,
        read=0,
        allowed_methods=["GET"],
        status_forcelist=[],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def scrape_papers() -> Tuple[List[Paper], List[Author]]:
    """
    Scrape papers from Semantic Scholar API with aggressive pagination.

    Returns:
        Tuple of (papers, authors) lists with unique items
    """
    papers_dict = {}
    authors_dict = {}
    papers_count = 0

    session = create_session()

    try:
        pages_needed = (TARGET_PAPERS + PAPERS_PER_PAGE - 1) // PAPERS_PER_PAGE

        logger.info(f"Target: Fetch {pages_needed} pages to collect up to {TARGET_PAPERS} papers")
        logger.info("Initializing - waiting 3 seconds before first request...")
        time.sleep(3)

        for page_num in range(pages_needed):
            if papers_count >= TARGET_PAPERS:
                logger.info(f"Reached target of {TARGET_PAPERS} papers")
                break

            offset = page_num * PAPERS_PER_PAGE
            logger.info(
                f"Page {page_num + 1}/{pages_needed}: offset={offset}, "
                f"collected={papers_count}/{TARGET_PAPERS}"
            )

            # Retry logic for API call - persist through rate limits
            retry_count = 0
            papers_on_page = []
            success = False

            while retry_count < SEARCH_MAX_RETRIES and not success:
                try:
                    params = {
                        "query": SEARCH_QUERY,
                        "offset": offset,
                        "limit": PAPERS_PER_PAGE,
                        "fields": "paperId,title,url,authors",
                    }

                    response = session.get(
                        PAPERS_SEARCH_URL,
                        params=params,
                        headers=HEADERS,
                        timeout=REQUEST_TIMEOUT,
                    )
                    response.raise_for_status()

                    data = response.json()
                    papers_on_page = data.get("data", [])

                    if not papers_on_page:
                        logger.info("No more papers available from API")
                        success = True
                        break

                    logger.info(f"✓ Got {len(papers_on_page)} papers on page {page_num + 1}")
                    success = True
                    break

                except requests.exceptions.RequestException as e:
                    retry_count += 1

                    if retry_count >= SEARCH_MAX_RETRIES:
                        logger.error(f"Failed after {SEARCH_MAX_RETRIES} retries: {e}")
                        raise

                    # For 429 rate limit errors, use exponential backoff
                    if "429" in str(e):
                        delay = SEARCH_RETRY_DELAY * (BACKOFF_FACTOR ** (retry_count - 1))
                        logger.warning(
                            f"Rate limited (retry {retry_count}/{SEARCH_MAX_RETRIES}), "
                            f"waiting {delay}s before retry..."
                        )
                    else:
                        delay = SEARCH_RETRY_DELAY * (BACKOFF_FACTOR ** (retry_count - 1))
                        logger.warning(f"Request failed (retry {retry_count}/{SEARCH_MAX_RETRIES}): {e}")

                    time.sleep(delay)

            if not success:
                logger.error("Failed to fetch page after retries")
                raise Exception(f"Unable to fetch page {page_num + 1} after {SEARCH_MAX_RETRIES} retries")

            # Process papers from this page
            for paper_data in papers_on_page:
                if papers_count >= TARGET_PAPERS:
                    break

                paper_id = paper_data.get("paperId", "")
                if not paper_id or paper_id in papers_dict:
                    continue

                paper = Paper(
                    paper_id=paper_id,
                    paper_title=paper_data.get("title", ""),
                    paper_url=paper_data.get("url", ""),
                    authors=[a.get("name", "") for a in paper_data.get("authors", [])],
                )
                papers_dict[paper_id] = paper
                papers_count += 1

                # Collect unique authors
                for idx, author_data in enumerate(paper_data.get("authors", [])):
                    author_id = author_data.get("authorId", "")
                    if author_id and author_id not in authors_dict:
                        author = Author(
                            author_id=author_id,
                            author_name=author_data.get("name", ""),
                        )
                        authors_dict[author_id] = author

            # Rate limiting between pages (don't hammer the API)
            if page_num < pages_needed - 1 and papers_count < TARGET_PAPERS:
                logger.info(f"Rate limiting - waiting {SEARCH_PAGE_DELAY}s before next page...")
                time.sleep(SEARCH_PAGE_DELAY)

    except Exception as e:
        logger.error(f"Error scraping papers: {e}", exc_info=True)
        raise
    finally:
        session.close()

    logger.info(f"Completed: {papers_count} papers, {len(authors_dict)} unique authors")
    return list(papers_dict.values()), list(authors_dict.values())
