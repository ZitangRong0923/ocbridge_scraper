"""Test script to validate the pipeline with mock data."""
import logging
from scraper.models import Paper, Author
from scraper.exporter import export_data
from scraper.config import LOG_LEVEL

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Create sample data to test the export pipeline
sample_papers = [
    Paper(
        paper_id="paper1",
        paper_title="The Design and Implementation of RISC-V: An Open ISA for Computer Architecture",
        paper_url="https://example.com/paper1",
        authors=["Andrew Waterman", "David Patterson"],
    ),
    Paper(
        paper_id="paper2",
        paper_title="Modern CPU Design Principles and Practice",
        paper_url="https://example.com/paper2",
        authors=["David Patterson", "John Hennessy"],
    ),
]

sample_authors = [
    Author(
        author_id="author1",
        author_name="Andrew Waterman",
        citation_count=1250,
    ),
    Author(
        author_id="author2",
        author_name="David Patterson",
        citation_count=15430,
    ),
    Author(
        author_id="author3",
        author_name="John Hennessy",
        citation_count=18900,
    ),
]

if __name__ == "__main__":
    logger.info("Testing pipeline with sample data...")
    logger.info(f"Exporting {len(sample_papers)} papers and {len(sample_authors)} authors")

    export_data(sample_papers, sample_authors)

    logger.info("Test complete! Check the output/ directory for CSV files.")
