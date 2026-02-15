import os
import asyncio
from azure.cosmos.aio import CosmosClient
from openai import AsyncAzureOpenAI
from dotenv import load_dotenv
import tiktoken
import re

from mock_db_data import RECORD_01, RECORD_02, RECORD_03

load_dotenv()

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")
DB_CONTAINER_NAME = "grants"

EMBEDDING_MODEL = os.environ['EMBEDDING_MODEL']
EMBEDDING_MAX_TOKENS = 8192


class AsyncVectorSearch:
    """
    Asynchronous vector search class for searching multiple embeddings in parallel.
    Uses asyncio instead of concurrent.futures for parallel execution.
    """
    
    def __init__(self, db_url, db_key, db_name, container_name):
        """
        Initialize the async vector search with database connection parameters.
        
        Args:
            db_url: Azure Cosmos DB endpoint URL
            db_key: Azure Cosmos DB access key
            db_name: Database name
            container_name: Container name
        """
        self.db_url = db_url
        self.db_key = db_key
        self.db_name = db_name
        self.container_name = container_name
        self.client = None
        self.database = None
        self.container = None
    
    async def __aenter__(self):
        """Async context manager entry - initialize connections."""
        self.client = CosmosClient(self.db_url, credential=self.db_key)
        self.database = self.client.get_database_client(self.db_name)
        self.container = self.database.get_container_client(self.container_name)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - cleanup connections."""
        if self.client:
            await self.client.close()
    
    async def vector_search(self, query_embedding, top_k=5):
        """
        Performs a pure vector search (ANN) using the DiskANN index.
        
        Args:
            query_embedding: The embedding vector to search for
            top_k: Number of top results to return
            
        Returns:
            List of search results
        """
        search_query = {
            "query": f"""
                SELECT TOP {top_k} c.id, c.title, c.abstract, c.source_name, 
                VectorDistance(c.embedding, @embedding) AS SimilarityScore
                FROM c
                ORDER BY VectorDistance(c.embedding, @embedding)
            """,
            "parameters": [
                {"name": "@embedding", "value": query_embedding}
            ]
        }

        try:
            results = self.container.query_items(
                query=search_query["query"],
                parameters=search_query["parameters"],
                enable_cross_partition_query=True
            )
            
            # Async iteration over results
            return [item async for item in results]

        except Exception as e:
            print(f"Vector search failed: {e}")
            return []
    
    async def vector_search_source_ids(self, query_embedding, source_ids, top_k=5):
        """
        Performs a vector search filtered by a specific list of source_ids.
        
        Args:
            query_embedding: The embedding vector to search for
            source_ids: List of source IDs to filter by
            top_k: Number of top results to return
            
        Returns:
            List of search results filtered by source_ids
        """
        # The WHERE clause filters the space before/during the vector ranking
        search_query = {
            "query": f"""
                SELECT TOP {top_k} c.id, c.title, c.abstract, c.source_name, 
                VectorDistance(c.embedding, @embedding) AS SimilarityScore
                FROM c
                WHERE c.source_id IN ({','.join(['@id' + str(i) for i in range(len(source_ids))])})
                ORDER BY VectorDistance(c.embedding, @embedding)
            """,
            "parameters": [
                {"name": "@embedding", "value": query_embedding}
            ]
        }

        # Dynamically add each source_id to the parameters list
        for i, sid in enumerate(source_ids):
            search_query["parameters"].append({"name": f"@id{i}", "value": sid})

        try:
            results = self.container.query_items(
                query=search_query["query"],
                parameters=search_query["parameters"]
            )
            
            # Async iteration over results
            return [item async for item in results]

        except Exception as e:
            print(f"Vector search failed: {e}")
            return []
    
    async def search_all_embeddings(self, query_embeddings, source_ids, top_k=5):
        """
        Performs parallel asynchronous vector searches for multiple query embeddings.
        
        Args:
            query_embeddings: List of embedding vectors to search for
            source_ids: List of source IDs to filter by
            top_k: Number of top results to return per embedding
            
        Returns:
            List of search results, one list per embedding
        """
        # Create async tasks for all searches
        tasks = [
            self.vector_search_source_ids(embed, source_ids, top_k)
            for embed in query_embeddings
        ]
        
        # Execute all searches in parallel and gather results
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions that occurred during searches
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"Parallel search failed for embedding index {i}: {result}")
                processed_results.append([])
            else:
                processed_results.append(result)
        
        return processed_results


class AsyncEmbeddingGenerator:
    """
    Asynchronous embedding generator using Azure OpenAI.
    """
    
    def __init__(self, api_version, azure_endpoint, api_key, model):
        """
        Initialize the async embedding generator.
        
        Args:
            api_version: Azure OpenAI API version
            azure_endpoint: Azure OpenAI endpoint URL
            api_key: Azure OpenAI API key
            model: Embedding model name
        """
        self.client = AsyncAzureOpenAI(
            api_version=api_version,
            azure_endpoint=azure_endpoint,
            api_key=api_key,
        )
        self.model = model
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - cleanup connections."""
        await self.client.close()
    
    @staticmethod
    def clean_html_string(raw_html):
        """Remove HTML tags and clean whitespace from string."""
        tag_re = re.compile(r'<[^>]+>')
        no_tags = tag_re.sub('', raw_html)
        cleaned = re.sub(r'\s+', ' ', no_tags).strip()
        return cleaned
    
    @staticmethod
    def count_tokens(text_list, model_encoding="cl100k_base"):
        """Count tokens in a list of text strings."""
        encoding = tiktoken.get_encoding(model_encoding)
        
        counts = []
        for text in text_list:
            tokens = encoding.encode(text)
            counts.append(len(tokens))
            
        return counts
    
    async def embedding(self, text_to_embed):
        """
        Create embedding for a single text.
        
        Args:
            text_to_embed: Text to embed
            
        Returns:
            Embedding vector
        """
        response = await self.client.embeddings.create(
            input=text_to_embed,
            model=self.model
        )
        return response.data[0].embedding
    
    async def get_embedding(self, title, abstract):
        """
        Generate embedding from title and abstract.
        
        Args:
            title: Title text
            abstract: Abstract text
            
        Returns:
            Embedding vector
        """
        text = self.clean_html_string(title) + " " + self.clean_html_string(abstract)
        
        ntk = self.count_tokens([text])
        print(ntk, text)
        query_vector = await self.embedding(text)
        
        return query_vector
    
    async def embeddings(self, data, max_tokens=8192):
        """
        Generate embeddings for multiple records in batch.
        
        Args:
            data: List of records with 'title' and 'summary' fields
            max_tokens: Maximum token count allowed per text
            
        Returns:
            Tuple of (success: bool, embeddings: list or None)
        """
        embeddings = None
        texts = []

        for d in data:
            title = self.clean_html_string(d['title'])
            abstract = self.clean_html_string(d['summary'])
            text = title + " " + abstract
            texts.append(text)

        counts = self.count_tokens(texts)

        if max(counts) > max_tokens:
            return False, embeddings

        response = await self.client.embeddings.create(
            input=texts,
            model=self.model
        )
        embeddings = [item.embedding for item in response.data]

        return True, embeddings


def generate_analysis_results(records_data, search_results_list, source_info=None, default_scores=None):
    """
    Generate analysis results in the format of ANALYIS_RESULTS_01 and ANALYIS_RESULTS_02.
    
    Args:
        records_data: List of record dictionaries with 'title' and 'summary' fields
        search_results_list: List of search results from search_all_embeddings, one per record
        source_info: Optional dict mapping source_uuid to source information
        default_scores: Optional dict with default score values (total, market, competitive, funding)
    
    Returns:
        List of formatted analysis result objects matching the mock_db_data structure
    """
    if default_scores is None:
        default_scores = {"total": 0.0, "market": 0.0, "competitive": 0.0, "funding": 0.0}
    
    analysis_results = []
    
    for record_idx, (record, search_results) in enumerate(zip(records_data, search_results_list)):
        # Extract record UUID if present, otherwise use index-based UUID
        record_uuid = record.get('uuid', f"record-{record_idx}")
        
        # Format references from search results
        references = []
        for result in search_results:
            reference = {
                "uuid": result.get('id', ''),
                "title": result.get('title', ''),
                "summary": {
                    "summary": result.get('abstract', '')
                },
                "date": result.get('date', ''),
                "score": result.get('SimilarityScore', 0.0),
                "source_uuid": result.get('source_id', ''),
                "source_name": result.get('source_name', '')
            }
            references.append(reference)
        
        # Build the analysis result object
        analysis_result = {
            "uuid": record_uuid,
            "scores": record.get('scores', dict(default_scores)),
            "title": record.get('title', ''),
            "summary": record.get('summary', ''),
            "references": references
        }
        
        analysis_results.append(analysis_result)
    
    return analysis_results


async def main():
    """
    Main async function demonstrating the usage of AsyncVectorSearch and AsyncEmbeddingGenerator.
    """
    # Initialize embedding generator
    async with AsyncEmbeddingGenerator(
        api_version=os.environ['API_VERSION'],
        azure_endpoint=os.environ['MODEL_ENDPOINT'],
        api_key=os.environ['KEY'],
        model=EMBEDDING_MODEL
    ) as embedding_gen:
        
        # Generate embeddings for test records
        status, es = await embedding_gen.embeddings([RECORD_01, RECORD_02, RECORD_03])
        
        if not status:
            print("Failed to generate embeddings - token limit exceeded")
            return
    
    # Initialize vector search
    async with AsyncVectorSearch(DB_URL, DB_KEY, DB_NAME, DB_CONTAINER_NAME) as search:
        
        # Define source IDs to filter by
        sources = [
            "efc9689c-b321-400a-bf7a-361f73e718df",
            "e041b127-eff0-4542-a0fe-d3fc19e7165a",
            "ad3b7f15-acaa-48fe-a679-630981b01dbf"
        ]
        
        # Perform parallel asynchronous searches
        all_results = await search.search_all_embeddings(es, sources, top_k=10)

        # Display results
        for i, search_results in enumerate(all_results):
            print(f"\nResults for embedding index {i}:")
            for sr in search_results:
                print("-" * 50)
                print(sr['SimilarityScore'], sr['source_name'], sr['id'], sr['title'])
            print()
        
        # Generate formatted analysis results
        records = [RECORD_01, RECORD_02, RECORD_03]
        analysis_results = generate_analysis_results(records, all_results)
        
        # Print formatted analysis results
        print("\n" + "=" * 80)
        print("FORMATTED ANALYSIS RESULTS")
        print("=" * 80)
        import json
        print(json.dumps(analysis_results, indent=2))
        
        return analysis_results


if __name__ == "__main__":
    asyncio.run(main())
