"""Export scraped data to CSV files."""
import logging
import csv
import os
from typing import List

from .config import OUTPUT_DIR
from .models import Paper, Author, PaperAuthorLink

logger = logging.getLogger(__name__)


def export_data(papers: List[Paper], authors: List[Author]) -> None:
    """
    Export papers and authors to CSV files.

    Args:
        papers: List of Paper objects
        authors: List of Author objects with citation counts
    """
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    logger.info(f"Exporting data to {OUTPUT_DIR}")

    # Build paper-author relationships
    paper_author_links: List[PaperAuthorLink] = []
    author_map = {a.author_id: a for a in authors}

    # Export papers.csv
    papers_csv = os.path.join(OUTPUT_DIR, "papers.csv")
    with open(papers_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["paper_id", "paper_title", "paper_url", "authors"])

        for paper in papers:
            authors_str = ";".join(paper.authors)
            writer.writerow([paper.paper_id, paper.paper_title, paper.paper_url, authors_str])

    logger.info(f"Exported {len(papers)} papers to {papers_csv}")

    # Export authors.csv
    authors_csv = os.path.join(OUTPUT_DIR, "authors.csv")
    with open(authors_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["author_id", "author_name", "author_profile_url", "citation_count"])

        for author in authors:
            writer.writerow([
                author.author_id,
                author.author_name,
                author.author_profile_url or "",
                author.citation_count if author.citation_count is not None else ""
            ])

    logger.info(f"Exported {len(authors)} authors to {authors_csv}")

    # Build and export paper_authors.csv
    for paper in papers:
        for author_name in paper.authors:
            # Find matching author by name
            for author in authors:
                if author.author_name == author_name:
                    author_order = paper.authors.index(author_name)
                    link = PaperAuthorLink(
                        paper_id=paper.paper_id,
                        author_id=author.author_id,
                        author_order=author_order
                    )
                    paper_author_links.append(link)
                    break

    paper_authors_csv = os.path.join(OUTPUT_DIR, "paper_authors.csv")
    with open(paper_authors_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["paper_id", "author_id", "author_order"])

        for link in paper_author_links:
            writer.writerow([link.paper_id, link.author_id, link.author_order])

    logger.info(f"Exported {len(paper_author_links)} paper-author links to {paper_authors_csv}")
