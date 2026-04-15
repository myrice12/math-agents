"""BibTeX generation utilities."""

from __future__ import annotations

import re

from app.research.workspace.models import ReferenceRecord


class BibtexAdapter:
    """Generate minimal BibTeX entries."""

    def build(self, reference: ReferenceRecord) -> str:
        """Generate a BibTeX entry for a reference."""

        first_author = reference.authors[0] if reference.authors else "unknown"
        key_root = re.sub(r"[^a-zA-Z0-9]+", "", first_author.split(" ")[-1].lower())
        year = reference.publication_year or 0
        key = f"{key_root}{year}"
        fields = [
            f"  title = {{{reference.title}}}",
            f"  author = {{{' and '.join(reference.authors)}}}",
            f"  year = {{{year}}}",
        ]
        if reference.doi:
            fields.append(f"  doi = {{{reference.doi}}}")
        if reference.url:
            fields.append(f"  url = {{{reference.url}}}")
        return "@article{%s,\n%s\n}" % (key, ",\n".join(fields))

