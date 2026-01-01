# Research Document: Website Ingestion, Embedding Generation, and Vector Storage

## Research Findings

### Python Web Scraping Libraries

**Decision**: Use `requests` + `BeautifulSoup4` for content extraction
**Rationale**: These are mature, well-documented libraries with good performance for web scraping. They provide fine-grained control over the scraping process and work well with Docusaurus-generated HTML.
**Alternatives considered**:
- `scrapy`: More complex for this simple use case
- `selenium`/`playwright`: Overkill for static Docusaurus sites, adds complexity with browser automation

### Cohere Integration

**Decision**: Use `cohere` Python package with multilingual embedding model
**Rationale**: Cohere provides high-quality embeddings with good API support. The multilingual model supports content in multiple languages which is important for diverse documentation sites.
**Required Setup**:
- Install: `pip install cohere`
- API key needed from Cohere dashboard
- Rate limits: Free tier allows 1000 requests/day
- Model: `embed-multilingual-v2.0` or latest equivalent

### Qdrant Cloud Setup

**Decision**: Use `qdrant-client` package with Qdrant Cloud
**Rationale**: Qdrant is optimized for similarity search with good Python support and has a free tier suitable for development.
**Required Setup**:
- Install: `pip install qdrant-client`
- Create account at qdrant.tech or cloud.qdrant.io
- Get API key and cluster URL
- Free tier provides 100K vectors, 2 collections

### Text Chunking Strategy

**Decision**: Use semantic-aware chunking with 512-token chunks and 64-token overlap
**Rationale**: Balances context preservation with retrieval efficiency. 512 tokens is a good size for embedding models while 64-token overlap maintains semantic context across chunks.
**Implementation approach**: Use recursive character text splitter or sentence-aware chunking to maintain semantic boundaries.

## Additional Research: uv Package Manager

**Decision**: Use `uv` for fast Python package management
**Rationale**: `uv` is a new, extremely fast Python package manager written in Rust. It's much faster than pip/pipenv/poetry.
**Setup**:
- Install: `pip install uv` or use standalone binary
- Initialize project: `uv init` or `uv pip install`
- Manage dependencies: `uv pip install <package>`

## Deployment Link Analysis

The provided deployment link https://spec-kit-hackathon-1.vercel.app/ appears to be the Docusaurus site to be ingested. This site will be used as the primary target for the ingestion pipeline.