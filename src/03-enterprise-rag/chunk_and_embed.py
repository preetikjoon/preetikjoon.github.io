# Vector search chunking & embedding pipeline
"""
Case Study 3: Enterprise RAG / AI Knowledge Assistant
File: src/03-enterprise-rag/chunk_and_embed.py
Purpose: Structure-aware document chunker that splits enterprise runbooks and
         policy Markdown files along section headers while preserving ACL metadata
         for Databricks Vector Search indexing.
"""

from dataclasses import asdict, dataclass
import hashlib
import re


@dataclass
class DocumentChunk:
    chunk_id: str
    doc_id: str
    doc_title: str
    section_header: str
    department_acl: str
    chunk_index: int
    token_estimate: int
    content: str


def split_markdown_by_headers(
    markdown_text: str,
    doc_id: str,
    doc_title: str,
    department_acl: str,
    max_words: int = 350,
    overlap_words: int = 50,
) -> list[DocumentChunk]:
    """
    Splits Markdown documents on H1-H3 headers first to preserve semantic context,
    then applies sliding-window word chunking only if a section exceeds max_words.
    """
    sections = re.split(r"(?m)^(#{1,3}\s+.+)$", markdown_text.strip())
    chunks: list[DocumentChunk] = []
    current_header = "Introduction"
    chunk_counter = 0

    for block in sections:
        block = block.strip()
        if not block:
            continue
        if re.match(r"^#{1,3}\s+", block):
            current_header = block.lstrip("#").strip()
            continue

        words = block.split()
        step = max(1, max_words - overlap_words)

        for start in range(0, len(words), step):
            window = words[start : start + max_words]
            chunk_text = f"[{doc_title} | {current_header}]\n" + " ".join(window)
            digest = hashlib.sha256(f"{doc_id}:{chunk_counter}:{chunk_text}".encode()).hexdigest()[:16]

            chunks.append(
                DocumentChunk(
                    chunk_id=digest,
                    doc_id=doc_id,
                    doc_title=doc_title,
                    section_header=current_header,
                    department_acl=department_acl,
                    chunk_index=chunk_counter,
                    token_estimate=int(len(window) * 1.3),
                    content=chunk_text,
                )
            )
            chunk_counter += 1

            if start + max_words >= len(words):
                break

    return chunks


if __name__ == "__main__":
    sample_policy = """
    # Unity Catalog Governance Standard
    All production Gold tables must reside in the enterprise_finance catalog and enforce
    explicit column comments and data classification tags prior to BI promotion.

    ## Row-Level Security Requirements
    Regional financial tables must attach attribute-based row filter UDFs mapped to approved
    identity provider groups. Direct table grants to individual user emails are prohibited.
    """

    parsed_chunks = split_markdown_by_headers(
        markdown_text=sample_policy,
        doc_id="POL-UC-001",
        doc_title="Unity Catalog Governance Standard",
        department_acl="DATA_GOVERNANCE",
    )

    for item in parsed_chunks:
        print(asdict(item))
