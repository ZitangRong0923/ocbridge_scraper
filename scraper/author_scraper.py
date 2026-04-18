"""Scraper for author profiles and citation counts using the Semantic Scholar API."""
import logging
import time
from typing import List
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from .config import (
    AUTHORS_URL,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    RETRY_DELAY,
    BACKOFF_FACTOR,
    MAX_CONCURRENT_REQUESTS,
)
from .models import Author

logger = logging.getLogger(__name__)

# User agent to identify requests
USER_AGENT = "Semantic Scholar Scraper (https://github.com/user/ocbridge_scraper)"
HEADERS = {
    "User-Agent": USER_AGENT,
}


def scrape_single_author(author: Author) -> Author:
    """
    Scrape citation count for a single author from the API.

    Args:
        author: Author object with author_id populated

    Returns:
        Updated Author object with citation_count populated
    """
    if not author.author_id:
        logger.debug(f"Skipping author {author.author_name} - no author ID")
        return author

    retry_count = 0
    while retry_count < MAX_RETRIES:
        try:
            url = f"{AUTHORS_URL}/{author.author_id}"
            params = {"fields": "citationCount"}

            response = requests.get(
                url,
                params=params,
                headers=HEADERS,
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()

            data = response.json()
            citation_count = data.get("citationCount")

            if citation_count is not None:
                author.citation_count = citation_count
                logger.debug(f"{author.author_name}: {citation_count} citations")
            else:
                logger.warning(f"No citation count for {author.author_name}")

            return author

        except requests.exceptions.RequestException as e:
            retry_count += 1
            if retry_count >= MAX_RETRIES:
                logger.warning(f"Failed to fetch author {author.author_name} after {MAX_RETRIES} retries: {e}")
                return author
            delay = RETRY_DELAY * (BACKOFF_FACTOR ** (retry_count - 1))
            logger.debug(f"Retry {retry_count}/{MAX_RETRIES} for {author.author_name}, waiting {delay}s")
            time.sleep(delay)

    return author


def scrape_author_citations(authors: List[Author]) -> List[Author]:
    """
    Scrape citation counts for authors from the API using concurrent requests.

    Args:
        authors: List of Author objects with author_id populated

    Returns:
        Updated list of Author objects with citation_count populated
    """
    logger.info(f"Scraping citations for {len(authors)} authors (concurrency={MAX_CONCURRENT_REQUESTS})")

    updated_authors = []

    with ThreadPoolExecutor(max_workers=MAX_CONCURRENT_REQUESTS) as executor:
        futures = {}
        for idx, author in enumerate(authors):
            # Add small delay between submissions to spread requests
            if idx > 0 and idx % MAX_CONCURRENT_REQUESTS == 0:
                time.sleep(0.5)
            futures[executor.submit(scrape_single_author, author)] = author

        for future in as_completed(futures):
            try:
                updated_author = future.result()
                updated_authors.append(updated_author)
            except Exception as e:
                author = futures[future]
                logger.error(f"Error fetching author {author.author_name}: {e}")
                updated_authors.append(author)

    authors_with_citations = sum(1 for a in updated_authors if a.citation_count is not None)
    logger.info(f"Successfully fetched citation counts for {authors_with_citations}/{len(updated_authors)} authors")

    return updated_authors
