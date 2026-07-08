# Technical Specification: Local Markdown Optimizer for BAAI/bge-small-en-v1.5> **Document Context:** This specification defines the architecture, requirements, and programmatic workflow for building a local web dashboard that reformats and metadata-tags Markdown files to achieve peak indexing accuracy with the `BAAI/bge-small-en-v1.5` embedding model.

---## 1. System Objective & Overview
The goal of this system is to bridge the gap between raw, messy documentation and high-performance vector retrieval (RAG). Local embedding models, specifically `bge-small-en-v1.5`, are highly sensitive to document structure, noise, and token lengths.

This tool automates the ingestion, sanitization, segmentation, and metadata tagging of markdown text through a localized Python web form.

### Key Performance Benefits\* **Zero Vector Distortion:** Eliminates hidden formatting characters (e.g., trailing tabs, improper spaces) that pollute embedding vectors.\* **Semantic Proximity:** Groups documentation into cohesive chunks based on header hierarchies.\* **Advanced Metadata Isolation:** Separates keyword tags into non-indexed zones to allow pure semantic encoding while preserving database filtering capabilities.

---## 2. Core Constraints for BAAI/bge-small-en-v1.5
To optimize files correctly, the system must strictly adhere to the mathematical and structural constraints of the BGE v1.5 architecture:

### A. The 512-Token Hard Ceiling\* **Constraint:** The model has a strict context limit of 512 tokens. * **System Action:** Text sections must be segmented into chunks averaging 100 to 250 words. Chunks exceeding 400 words must trigger a structural warning before database injection to prevent data truncation.

### B. Asymmetric Retrieval Strategy (v1.5 Rule)\* **Ingestion (Passages):** Raw text blocks stored in the database should **not** include a `"passage: "` prefix. The v1.5 model relies on clean text inputs for vector calculation.

- **Querying (Searches):** Only the real-time user query must be prefixed with the instruction: `Represent this sentence for searching relevant passages:`.
  ---## 3. Structural Specification of Output Files
  Every file processed by the system must be reorganized into the following strict sequential structure:

```markdown
<!-- 
======================================================================
METADATA ZONE: Non-indexed structural tags for vector database filters
======================================================================
Tags: [extracted_keyword_1, extracted_keyword_2, extracted_keyword_3]
Category: Auto-Generated-Import
Document-ID: DOC-YYYY-UUID
-->

# Main Document Title

> **Context Summary Prefix:** [Auto-generated abstraction or static baseline describing the structural optimization layout.]

---

## 1. Core Overview / Section Name

[Cleaned, formatted paragraph block 1...]

---

## 2. Technical Details / Section Name

[Cleaned, formatted paragraph block 2...]

---

## Pre-Indexing Validation Checklist
* [x] **Trailing Spaces Fixed:** Automatically stripped.
* [x] **Metadata Zone Prepared:** Clean HTML comment block generated.
* [x] **Semantic Proximity:** Document split into logical chunks.
```

---## 4. Programmatic Workflow Architecture
The application operates as a sequential pipeline processing the input file through five distinct phases:

[Uploaded MD File]
│
▼
┌────────────────────────────────────────────────────────┐
│ Phase 1: Ingestion & Form Handling │
│ - Accepts .md files via localized Streamlit UI │
└────────────────────────────────────────────────────────┘
│
▼
┌────────────────────────────────────────────────────────┐
│ Phase 2: AST Sanitization (mdformat) │
│ - Strips irregular whitespace, validates code blocks │
└────────────────────────────────────────────────────────┘
│
▼
┌────────────────────────────────────────────────────────┐
│ Phase 3: Linguistic Analysis & Tag Extraction │
│ - Filters English stop-words, tallies key frequencies │
└────────────────────────────────────────────────────────┘
│
▼
┌────────────────────────────────────────────────────────┐
│ Phase 4: Semantic Chunking │
│ - Splits data on '##' headers into independent nodes │
└────────────────────────────────────────────────────────┘
│
▼
┌────────────────────────────────────────────────────────┐
│ Phase 5: Re-compilation & Delivery │
│ - Generates download payload with Metadata Comment zone│
└────────────────────────────────────────────────────────┘
│
▼
[BGE-v1.5 Optimized File]

______________________________________________________________________

## 5. UI and Frontend Requirements

The user interface must be local, lightweight, and split into three specific diagnostic tabs to help the user identify mistakes and evaluate changes:

1. **Tab 1: Metadata & Report**
   - Displays the generated `Document-ID` and extracted search tags.
   - Runs a validation routine checking for known RAG pitfalls (e.g., presence of unresolved `TODO` tokens, text blocks that are too short to generate meaningful embeddings).
1. **Tab 2: BGE-v1.5 Ready Code**
   - Houses a raw text-area block displaying the compiled markdown code ready for copy-pasting.
1. **Tab 3: Live Markdown Preview**
   - Renders the finalized document visually using standard GitHub-flavored markdown styling.
