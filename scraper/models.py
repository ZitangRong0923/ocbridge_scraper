"""Data models for papers, authors, and their relationships."""
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class Paper:
    """Represents a paper on Semantic Scholar."""
    paper_id: str
    paper_title: str
    paper_url: str
    authors: List[str] = field(default_factory=list)

    def __hash__(self):
        return hash(self.paper_id)

    def __eq__(self, other):
        if not isinstance(other, Paper):
            return False
        return self.paper_id == other.paper_id


@dataclass
class Author:
    """Represents an author with their citation count."""
    author_id: str
    author_name: str
    author_profile_url: Optional[str] = None
    citation_count: Optional[int] = None

    def __hash__(self):
        return hash(self.author_id)

    def __eq__(self, other):
        if not isinstance(other, Author):
            return False
        return self.author_id == other.author_id


@dataclass
class PaperAuthorLink:
    """Represents the relationship between a paper and an author."""
    paper_id: str
    author_id: str
    author_order: int
