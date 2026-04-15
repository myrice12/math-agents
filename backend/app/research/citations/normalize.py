"""Normalization helpers for references and citations."""

from __future__ import annotations

import re


def normalize_text(value: str) -> str:
    """Normalize free text for comparison."""

    cleaned = re.sub(r"\s+", " ", value or "").strip().lower()
    return re.sub(r"[^a-z0-9\u4e00-\u9fff ]+", "", cleaned)


def extract_reference_keys(markdown_text: str) -> list[str]:
    """Extract reference-like keys from markdown footnote citations."""

    return re.findall(r"\[\^([^\]]+)\]", markdown_text or "")


def extract_reference_definitions(markdown_text: str) -> dict[str, str]:
    """Extract footnote-style reference definitions."""

    matches = re.findall(
        r"\[\^([^\]]+)\]:\s*(.+?)(?=\n\[\^|\Z)",
        markdown_text or "",
        re.DOTALL,
    )
    return {key: value.strip() for key, value in matches}
