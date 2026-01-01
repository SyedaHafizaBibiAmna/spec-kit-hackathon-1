# Quickstart Guide: Website Ingestion, Embedding Generation, and Vector Storage

## Prerequisites

- Python 3.11 or higher
- `uv` package manager installed
- Cohere API key
- Qdrant Cloud account and API key

## Setup

1. **Create the backend directory:**
   ```bash
   mkdir backend
   cd backend
   ```

2. **Initialize the project with uv:**
   ```bash
   # Create pyproject.toml
   uv init
   ```

3. **Install required dependencies:**
   ```bash
   uv pip install requests beautifulsoup4 cohere qdrant-client python-dotenv
   ```

4. **Set up environment variables:**
   Create a `.env` file with:
   ```
   COHERE_API_KEY=your_cohere_api_key_here
   QDRANT_API_KEY=your_qdrant_api_key_here
   QDRANT_URL=your_qdrant_cluster_url
   ```

## Usage

1. **Create the main.py file** with the implementation functions

2. **Run the ingestion pipeline:**
   ```bash
   python main.py
   ```

## Configuration

- Adjust chunk size and overlap in the `chunk_text` function
- Modify the target URL in the main function
- Change the collection name if needed

## Environment Variables

- `COHERE_API_KEY`: Your Cohere API key for embedding generation
- `QDRANT_API_KEY`: Your Qdrant Cloud API key
- `QDRANT_URL`: Your Qdrant Cloud cluster URL
- `CHUNK_SIZE`: Size of text chunks (default: 512)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 64)