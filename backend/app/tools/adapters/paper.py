"""Paper search adapters."""

from __future__ import annotations

from app.tools.adapters.base import BasePaperSearchAdapter, SearchHit, SearchResult, ToolCapability
from app.tools.openalex_scholar import OpenAlexScholar


class OpenAlexPaperSearchAdapter(BasePaperSearchAdapter):
    """Paper search adapter backed by OpenAlex."""

    name = "openalex_paper_search"
    capability = ToolCapability(
        name="paper_search", description="OpenAlex-backed paper search"
    )

    def __init__(self, scholar: OpenAlexScholar):
        self.scholar = scholar

    def describe(self) -> ToolCapability:
        return self.capability

    async def search(self, query: str, limit: int = 5) -> SearchResult:
        papers = await self.scholar.search_papers(query, limit=limit)
        hits = []
        for paper in papers:
            hits.append(
                SearchHit(
                    title=paper.get("title", ""),
                    snippet=paper.get("abstract", ""),
                    url=paper.get("doi", "") or paper.get("url", ""),
                    metadata={
                        "authors": [author.get("name") for author in paper.get("authors", []) if author.get("name")],
                        "publication_year": paper.get("publication_year"),
                        "doi": paper.get("doi"),
                        "citation_format": paper.get("citation_format", ""),
                    },
                )
            )
        return SearchResult(query=query, hits=hits)
