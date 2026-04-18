"""Orchestration pipeline for the scraper."""
import logging
from typing import List, Set

from .search_scraper import scrape_papers
from .author_scraper import scrape_author_citations
from .exporter import export_data
from .models import Paper, Author

logger = logging.getLogger(__name__)


def run_pipeline() -> None:
    """Run the complete scraping pipeline."""
    logger.info("Starting Semantic Scholar scraping pipeline")

    # Step 1: Scrape papers
    logger.info("Step 1: Scraping papers from Semantic Scholar API")
    papers, authors = scrape_papers()
    logger.info(f"Step 1 complete: {len(papers)} papers, {len(authors)} unique authors")

    # Step 2: Deduplicate authors by author_id
    logger.info("Step 2: Deduplicating authors")
    authors_dict = {a.author_id: a for a in authors}
    authors = list(authors_dict.values())
    logger.info(f"Step 2 complete: {len(authors)} unique authors after deduplication")

    # Step 3: Scrape author citations
    logger.info("Step 3: Scraping author citation counts")
    authors = scrape_author_citations(authors)
    logger.info("Step 3 complete: Author citation counts retrieved")

    # Step 4: Export data
    logger.info("Step 4: Exporting data to CSV files")
    export_data(papers, authors)
    logger.info("Step 4 complete: Data exported successfully")

    logger.info("Pipeline complete!")
