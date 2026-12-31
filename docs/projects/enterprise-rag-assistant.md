---
title: Enterprise RAG/Knowledge Assistant
hide:
  - navigation
  - toc
---

<div class="hero" markdown="0">
  <p class="eyebrow">Applied AI</p>
  <h1>Enterprise Knowledge Assistant</h1>
  <p class="pitch">Citation-backed retrieval-augmented generation for internal documentation.</p>
  <div class="actions">
    <a class="primary" href="../">← All case studies</a>
    <a href="../erp-lakehouse-migration/">Next: ERP Migration →</a>
  </div>
</div>

**Role:** Technical AI Product Owner & Solutions Architect  
**Tech Stack:** Databricks Vector Search, Python, PyTorch, Foundation Model APIs, Unity Catalog, MLflow  

## Executive Summary & Business Problem

Internal engineering, compliance, and operations teams spent hours searching across thousands of fragmented policy PDFs, architecture standards, and runbooks. Generic LLM chat tools hallucinated internal procedures and lacked role-based access controls, making them unusable for governed enterprise workflows.

- Product Vision: Build an internal Retrieval-Augmented Generation (RAG) Knowledge Assistant grounded strictly in approved enterprise documentation, returning cited answers in under 3 seconds while respecting document-level permissions.
- Target Users: Solutions Architects, Platform Engineers, and Compliance Reviewers.

## Product Requirements & Evaluation Framework (PO Lens)

| Priority | Epic / Capability | User Story | Acceptance Criteria |
| --- | --- | --- | --- |
| P0 (MVP) | Automated Document Ingestion & Chunking | As a Platform Engineer, I need policy PDFs and Markdown runbooks parsed, chunked, and indexed automatically when updated so the assistant never cites outdated guidance. | Incremental Delta table pipeline updates vector embeddings within 15 minutes of document change. |
| P0 (MVP) | Citation-Backed Responses | As a Compliance Reviewer, I need every AI response to include direct source document titles and section links so I can audit answers immediately. | 100% of grounded answers render inline citations; queries lacking high-confidence context return a safe fallback message. |
| P1 | Automated RAG Evaluation Suite | As a Technical Product Owner, I need quantitative retrieval and faithfulness benchmarks before promoting prompt or chunking changes to production. | MLflow evaluation pipeline scores Precision@5, groundedness, and p95 latency across a 100-question golden dataset. |
| P2 | Metadata & Role Filtering | As a Security Lead, I need vector queries filtered by user department metadata so restricted runbooks are only retrieved for authorized groups. | Pre-filtering in Vector Search enforces department ACLs prior to LLM context injection. |

## Key Architectural & Product Trade-Offs

- Hybrid Search (Dense + Keyword) vs. Pure Vector Search: Standard semantic embeddings struggled with exact enterprise acronyms, error codes, and table names. Enabling hybrid search improved exact-term recall by 28% with negligible latency impact.
- Recursive Structure-Aware Chunking vs. Fixed Token Windows: Splitting documents along Markdown/PDF section headers (512 tokens with 15% overlap) preserved table and procedure context far better than arbitrary character splits, raising answer faithfulness scores from 74% to 92%.

## System Architecture (Solutions Architect Lens)

```mermaid
flowchart TD
    A[Approved PDFs & Runbooks] --> B[Python Document Parser & Header Chunker]
    B --> C[(Delta Table: Chunked Text + Metadata)]
    C -->|Auto-Sync| D[(Databricks Vector Search Index)]
    E[User Question + Role Metadata] --> D
    D -->|Top-K Hybrid Retrieval| F[LLM Prompt Assembly & Guardrails]
    F --> G[Cited Response + Source Links]
    H[MLflow Golden Dataset Eval] -.->|Quality Gate| F
```

## Measurable Outcomes

- Retrieval Quality: Achieved 92% answer faithfulness and 89% Precision@5 on internal technical benchmarks.
- Response Latency: Maintained 2.4-second p95 end-to-end latency using managed vector indexing and concise prompt context windows.
- Productivity Impact: Reduced average internal policy and runbook lookup time from 18 minutes to under 30 seconds.
