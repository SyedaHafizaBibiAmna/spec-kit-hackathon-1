"""
Website Ingestion, Embedding Generation, and Vector Storage

This script implements a complete RAG pipeline:
1. Collects all public URLs from a Docusaurus website
2. Extracts and cleans text content from each URL
3. Chunks the text for RAG ingestion
4. Generates embeddings using Cohere
5. Stores vectors and metadata in Qdrant Cloud
"""

import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Tuple, Optional
import cohere
from qdrant_client import QdrantClient
from qdrant_client.http import models
from dotenv import load_dotenv
import time
import logging
import re

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', '512'))
CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', '64'))
COHERE_MODEL = os.getenv('COHERE_MODEL', 'multilingual-22-12')
QDRANT_COLLECTION_NAME = os.getenv('QDRANT_COLLECTION_NAME', 'rag_embeddings')
MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
RETRY_DELAY = int(os.getenv('RETRY_DELAY', '1'))

def validate_url(url: str) -> bool:
    """
    Validate if the provided URL is properly formatted.
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def clean_text(text: str) -> str:
    """
    Clean and normalize extracted text content.
    """
    if not text:
        return ""

    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)

    # Remove special characters while preserving basic punctuation
    text = re.sub(r'[^\w\s\.\!\?\,\;\:\-\(\)\'\"]', ' ', text)

    # Remove extra spaces around punctuation
    text = re.sub(r'\s+([.!?])', r'\1 ', text)
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


def should_include_url(url: str, include_patterns: List[str] = None, exclude_patterns: List[str] = None) -> bool:
    """
    Determine if a URL should be included based on include/exclude patterns.
    """
    include_patterns = include_patterns or []
    exclude_patterns = exclude_patterns or []

    # Check exclude patterns first
    for pattern in exclude_patterns:
        if pattern.lower() in url.lower():
            return False

    # If no include patterns are specified, include all URLs that passed exclude filter
    if not include_patterns:
        return True

    # Check include patterns
    for pattern in include_patterns:
        if pattern.lower() in url.lower():
            return True

    return False


def get_all_urls(base_url: str, include_patterns: List[str] = None, exclude_patterns: List[str] = None) -> List[str]:
    """
    Collect all public URLs from a Docusaurus website with optional filtering.
    """
    urls = set()
    visited = set()

    # First, try to get URLs from sitemap
    sitemap_url = urljoin(base_url, 'sitemap.xml')
    sitemap_urls = get_urls_from_sitemap(sitemap_url)
    if sitemap_urls:
        # Apply filtering to sitemap URLs
        for url in sitemap_urls:
            if should_include_url(url, include_patterns, exclude_patterns):
                urls.add(url)
        logger.info(f"Found {len(sitemap_urls)} URLs from sitemap, {len(urls)} after filtering")
    else:
        # Fallback to crawling if sitemap is not available
        crawled_urls = crawl_site(base_url)
        for url in crawled_urls:
            if should_include_url(url, include_patterns, exclude_patterns):
                urls.add(url)
        logger.info(f"Crawled {len(crawled_urls)} URLs, {len(urls)} after filtering")

    return list(urls)


def get_urls_from_sitemap(sitemap_url: str) -> List[str]:
    """
    Extract URLs from a sitemap.xml file.
    """
    try:
        response = requests.get(sitemap_url)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'xml')  # Use xml parser for sitemaps
        loc_tags = soup.find_all('loc')
        urls = [loc.text.strip() for loc in loc_tags if loc and loc.text.strip()]

        # Filter URLs that belong to the same domain
        base_domain = urlparse(sitemap_url).netloc
        filtered_urls = []
        for url in urls:
            if urlparse(url).netloc == base_domain:
                filtered_urls.append(url)

        return filtered_urls
    except Exception as e:
        logger.warning(f"Could not fetch sitemap from {sitemap_url}: {e}")
        return []


def crawl_site(base_url: str, max_urls: int = 50) -> List[str]:
    """
    Crawl the site to find all URLs if sitemap is not available.
    """
    urls = set()
    visited = set()

    def extract_links_from_page(url: str) -> List[str]:
        """Extract all links from a single page"""
        try:
            response = requests.get(url)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Find all links on the page
            links = []
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(url, href)

                # Only include URLs from the same domain
                if urlparse(full_url).netloc == urlparse(base_url).netloc:
                    links.append(full_url)

            return links
        except Exception as e:
            logger.error(f"Error extracting links from {url}: {e}")
            return []

    # Start with the base URL
    to_visit = [base_url]

    while to_visit and len(urls) < max_urls:
        current_url = to_visit.pop(0)

        if current_url in visited:
            continue

        visited.add(current_url)
        urls.add(current_url)

        # Extract links from current page
        links = extract_links_from_page(current_url)

        # Add new URLs to visit
        for link in links:
            if link not in visited and link not in to_visit and len(urls) < max_urls:
                to_visit.append(link)

    return list(urls)


def add_content_validation(text: str, min_length: int = 50) -> bool:
    """
    Validate extracted content meets minimum requirements.
    """
    if not text or len(text.strip()) < min_length:
        return False
    return True


def extract_text_from_url(url: str) -> str:
    """
    Extract and clean text content from a given URL.
    Focuses on main content areas typical in Docusaurus sites.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Try to find main content area (Docusaurus-specific selectors)
        content_selectors = [
            'main article',  # Common for articles
            '.markdown',     # Docusaurus markdown content
            '.theme-doc-markdown',  # Docusaurus specific class
            'main',          # General main content
            '.container',    # General container
        ]

        text_content = ""
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                for element in elements:
                    text_content += element.get_text(separator=' ', strip=True) + "\n\n"
                break

        # If no specific content found, get all text
        if not text_content.strip():
            text_content = soup.get_text(separator=' ', strip=True)

        # Clean up the text
        lines = [line.strip() for line in text_content.splitlines()]
        text_content = '\n'.join([line for line in lines if line])

        return text_content
    except Exception as e:
        logger.error(f"Error extracting text from {url}: {e}")
        return ""


def chunk_text(text: str, chunk_size: int = 512, overlap: int = 64) -> List[Dict]:
    """
    Chunk text into smaller pieces for RAG ingestion.
    Uses a simple approach to split text while maintaining overlap.
    """
    if not text:
        return []

    # Split text into sentences to maintain semantic boundaries
    import re
    sentences = re.split(r'[.!?]+', text)

    chunks = []
    current_chunk = ""
    chunk_id = 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        # If adding this sentence would exceed chunk size
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            # Save current chunk
            chunks.append({
                'id': chunk_id,  # Use integer ID for Qdrant compatibility
                'text': current_chunk.strip(),
                'chunk_id': chunk_id
            })

            # Start new chunk with overlap
            if overlap > 0:
                # Get the last few sentences from current chunk to use as overlap
                overlap_text = current_chunk.split('.')[-max(2, overlap//100):]
                current_chunk = '.'.join(overlap_text) + ' ' + sentence
            else:
                current_chunk = sentence
            chunk_id += 1
        else:
            current_chunk += " " + sentence

    # Add the final chunk if it has content
    if current_chunk.strip():
        chunks.append({
            'id': chunk_id,  # Use integer ID for Qdrant compatibility
            'text': current_chunk.strip(),
            'chunk_id': chunk_id
        })

    return chunks


def embed(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for a list of texts using Cohere with retry logic.
    """
    cohere_api_key = os.getenv('COHERE_API_KEY')
    if not cohere_api_key:
        raise ValueError("COHERE_API_KEY environment variable is not set")

    co = cohere.Client(cohere_api_key)

    # Validate input
    if not texts:
        return []

    # Validate individual texts
    validated_texts = []
    for text in texts:
        if not text or len(text.strip()) == 0:
            validated_texts.append(" ")  # Cohere requires non-empty strings
        elif len(text) > 4096:  # Cohere's limit
            # Truncate to max length while preserving sentence boundaries
            validated_texts.append(text[:4096])
        else:
            validated_texts.append(text)

    for attempt in range(MAX_RETRIES):
        try:
            response = co.embed(
                texts=validated_texts,
                model=COHERE_MODEL
            )

            # Validate embeddings
            embeddings = response.embeddings
            if not embeddings or len(embeddings) != len(validated_texts):
                raise ValueError(f"Embedding count mismatch: expected {len(validated_texts)}, got {len(embeddings) if embeddings else 0}")

            # Validate embedding dimensions
            if embeddings and len(embeddings[0]) != 768:  # Cohere's embedding dimension
                logger.warning(f"Unexpected embedding dimension: {len(embeddings[0]) if embeddings and embeddings[0] else 'N/A'}")

            return embeddings
        except Exception as e:
            logger.error(f"Attempt {attempt + 1} failed to generate embeddings: {e}")
            if attempt == MAX_RETRIES - 1:  # Last attempt
                logger.error(f"Failed to generate embeddings after {MAX_RETRIES} attempts")
                return [[] for _ in validated_texts]

            # Wait before retry
            time.sleep(RETRY_DELAY * (2 ** attempt))  # Exponential backoff

    return [[] for _ in validated_texts]


def create_collection(collection_name: str):
    """
    Create a collection in Qdrant Cloud for storing embeddings.
    """
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_api_key = os.getenv('QDRANT_API_KEY')

    if not qdrant_url or not qdrant_api_key:
        raise ValueError("QDRANT_URL and QDRANT_API_KEY environment variables must be set")

    client = QdrantClient(
        url=qdrant_url,
        api_key=qdrant_api_key,
        timeout=10  # Add timeout
    )

    try:
        # Check if collection already exists
        collections = client.get_collections()
        collection_exists = any(col.name == collection_name for col in collections.collections)

        if not collection_exists:
            # Create collection with 768 dimensions (for Cohere embeddings)
            client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(size=768, distance=models.Distance.COSINE),
            )
            logger.info(f"Created collection: {collection_name}")
        else:
            logger.info(f"Collection {collection_name} already exists")
    except Exception as e:
        logger.error(f"Error creating collection: {e}")
        raise


def check_duplicate(client: QdrantClient, text: str, collection_name: str) -> bool:
    """
    Check if a similar chunk already exists in the collection to avoid duplicates.
    """
    try:
        # Simple text-based duplicate check by searching for similar content
        # This is a basic implementation - could be enhanced with semantic search
        search_result = client.scroll(
            collection_name=collection_name,
            scroll_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="text",
                        match=models.MatchText(text=text[:100])  # Compare first 100 chars
                    )
                ]
            ),
            limit=1
        )

        # If we found a similar entry, it might be a duplicate
        return len(search_result[0]) > 0 if search_result[0] else False
    except:
        # If there's an error checking for duplicates, continue anyway
        return False


def save_chunk_to_qdrant(chunk: Dict, embedding: List[float], collection_name: str = QDRANT_COLLECTION_NAME):
    """
    Save a text chunk with its embedding to Qdrant Cloud with duplicate detection.
    """
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_api_key = os.getenv('QDRANT_API_KEY')

    if not qdrant_url or not qdrant_api_key:
        raise ValueError("QDRANT_URL and QDRANT_API_KEY environment variables must be set")

    client = QdrantClient(
        url=qdrant_url,
        api_key=qdrant_api_key,
        timeout=10  # Add timeout
    )

    try:
        # Check for duplicates before saving
        if check_duplicate(client, chunk['text'], collection_name):
            logger.info(f"Duplicate chunk {chunk['id']} detected, skipping")
            return False

        # Validate embedding
        if not embedding or len(embedding) != 768:  # Cohere embedding size
            logger.error(f"Invalid embedding for chunk {chunk['id']}: {len(embedding) if embedding else 0} dimensions")
            return False

        # Prepare the point to be inserted
        point = models.PointStruct(
            id=chunk['id'],
            vector=embedding,
            payload={
                "text": chunk['text'],
                "url": chunk.get('source_url', ''),
                "chunk_id": chunk['chunk_id'],
                "created_at": time.time(),
                "source_hash": hash(chunk['text'])  # Add hash for duplicate detection
            }
        )

        # Insert the point into the collection
        client.upsert(
            collection_name=collection_name,
            points=[point]
        )

        logger.info(f"Saved chunk {chunk['id']} to Qdrant")
        return True
    except Exception as e:
        logger.error(f"Error saving chunk to Qdrant: {e}")
        raise


def main():
    """
    Main function that orchestrates the entire RAG pipeline.
    """
    logger.info("Starting RAG pipeline...")

    # Initialize statistics
    stats = {
        'total_urls_found': 0,
        'urls_processed': 0,
        'total_chunks_created': 0,
        'chunks_embedded': 0,
        'chunks_stored': 0,
        'errors': 0
    }

    try:
        # Configuration from environment variables
        base_url = os.getenv('BASE_URL', 'https://spec-kit-hackathon-1.vercel.app/')  # Provided deployment link
        collection_name = os.getenv('QDRANT_COLLECTION_NAME', 'rag_embeddings')

        # URL filtering patterns
        include_patterns = os.getenv('INCLUDE_PATTERNS', '').split(',') if os.getenv('INCLUDE_PATTERNS') else None
        exclude_patterns = os.getenv('EXCLUDE_PATTERNS', '').split(',') if os.getenv('EXCLUDE_PATTERNS') else None

        # Validate base URL
        if not validate_url(base_url):
            raise ValueError(f"Invalid base URL: {base_url}")

        # Step 1: Get all URLs from the website with filtering
        logger.info(f"Collecting URLs from {base_url}")
        urls = get_all_urls(base_url, include_patterns, exclude_patterns)
        stats['total_urls_found'] = len(urls)
        logger.info(f"Found {len(urls)} URLs after filtering")

        # Process only a limited number of URLs based on configuration
        max_urls = int(os.getenv('MAX_URLS', '5'))
        urls = urls[:max_urls]
        logger.info(f"Processing first {len(urls)} URLs of {max_urls} maximum")

        # Create the collection if it doesn't exist
        create_collection(collection_name)

        # Step 2: Process each URL
        for i, url in enumerate(urls):
            logger.info(f"Processing URL {i+1}/{len(urls)}: {url}")

            try:
                # Extract text from URL
                text = extract_text_from_url(url)
                if not text.strip():
                    logger.warning(f"No text extracted from {url}")
                    continue

                # Validate content
                if not add_content_validation(text):
                    logger.warning(f"Content from {url} does not meet minimum requirements")
                    continue

                # Chunk the text
                chunks = chunk_text(text)
                stats['total_chunks_created'] += len(chunks)
                logger.info(f"Created {len(chunks)} chunks from {url}")

                # Process chunks in batches to respect API limits
                batch_size = int(os.getenv('BATCH_SIZE', '10'))  # Cohere batch limit

                for j in range(0, len(chunks), batch_size):
                    batch = chunks[j:j+batch_size]

                    # Extract just the text for embedding
                    texts_for_embedding = [chunk['text'] for chunk in batch]

                    # Generate embeddings
                    try:
                        embeddings = embed(texts_for_embedding)
                        stats['chunks_embedded'] += len(embeddings)
                    except Exception as e:
                        logger.error(f"Failed to generate embeddings for batch: {e}")
                        stats['errors'] += 1
                        continue

                    # Save each chunk with its embedding
                    for chunk, embedding in zip(batch, embeddings):
                        # Add source URL to chunk
                        chunk['source_url'] = url

                        try:
                            success = save_chunk_to_qdrant(chunk, embedding, collection_name)
                            if success:
                                stats['chunks_stored'] += 1
                            else:
                                logger.warning(f"Failed to save chunk {chunk['id']} to Qdrant (possibly duplicate)")
                        except Exception as e:
                            logger.error(f"Failed to save chunk {chunk['id']} to Qdrant: {e}")
                            stats['errors'] += 1
                            continue

                stats['urls_processed'] += 1
            except Exception as e:
                logger.error(f"Error processing URL {url}: {e}")
                stats['errors'] += 1
                continue

    except KeyboardInterrupt:
        logger.info("Pipeline interrupted by user")
    except Exception as e:
        logger.error(f"Critical error in pipeline: {e}")
        stats['errors'] += 1
    finally:
        # Print execution summary
        logger.info("=== RAG Pipeline Execution Summary ===")
        logger.info(f"Total URLs found: {stats['total_urls_found']}")
        logger.info(f"URLs processed: {stats['urls_processed']}")
        logger.info(f"Total chunks created: {stats['total_chunks_created']}")
        logger.info(f"Chunks embedded: {stats['chunks_embedded']}")
        logger.info(f"Chunks stored: {stats['chunks_stored']}")
        logger.info(f"Total errors: {stats['errors']}")
        logger.info("=====================================")

    logger.info("RAG pipeline completed!")


def parse_arguments():
    """
    Parse command-line arguments for the RAG pipeline.
    """
    import argparse

    parser = argparse.ArgumentParser(description='Website Ingestion, Embedding Generation, and Vector Storage')
    parser.add_argument('--base-url', type=str, default=os.getenv('BASE_URL', 'https://spec-kit-hackathon-1.vercel.app/'),
                        help='Base URL of the website to ingest (default: https://spec-kit-hackathon-1.vercel.app/)')
    parser.add_argument('--collection-name', type=str, default=os.getenv('QDRANT_COLLECTION_NAME', 'rag_embeddings'),
                        help='Name of the Qdrant collection (default: rag_embeddings)')
    parser.add_argument('--max-urls', type=int, default=int(os.getenv('MAX_URLS', '5')),
                        help='Maximum number of URLs to process (default: 5)')
    parser.add_argument('--chunk-size', type=int, default=int(os.getenv('CHUNK_SIZE', '512')),
                        help='Size of text chunks (default: 512)')
    parser.add_argument('--chunk-overlap', type=int, default=int(os.getenv('CHUNK_OVERLAP', '64')),
                        help='Overlap between chunks (default: 64)')
    parser.add_argument('--include-patterns', type=str, default=os.getenv('INCLUDE_PATTERNS', ''),
                        help='Comma-separated patterns to include (default: empty)')
    parser.add_argument('--exclude-patterns', type=str, default=os.getenv('EXCLUDE_PATTERNS', ''),
                        help='Comma-separated patterns to exclude (default: empty)')
    parser.add_argument('--verbose', action='store_true',
                        help='Enable verbose logging')

    args = parser.parse_args()

    # Update environment variables based on arguments
    os.environ['BASE_URL'] = args.base_url
    os.environ['QDRANT_COLLECTION_NAME'] = args.collection_name
    os.environ['MAX_URLS'] = str(args.max_urls)
    os.environ['CHUNK_SIZE'] = str(args.chunk_size)
    os.environ['CHUNK_OVERLAP'] = str(args.chunk_overlap)

    if args.include_patterns:
        os.environ['INCLUDE_PATTERNS'] = args.include_patterns
    if args.exclude_patterns:
        os.environ['EXCLUDE_PATTERNS'] = args.exclude_patterns

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    return args


if __name__ == "__main__":
    # Parse command line arguments
    args = parse_arguments()
    main()