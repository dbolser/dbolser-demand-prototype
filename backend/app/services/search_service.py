"""
Async Vector Search Service for Portfolio Analysis

This service performs asynchronous vector searches using Azure Cosmos DB
to find relevant funding opportunities for portfolio records.
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
from azure.cosmos.aio import CosmosClient
from openai import AsyncAzureOpenAI
import tiktoken
import re


class AsyncVectorSearchService:
    """
    Asynchronous vector search service for searching multiple embeddings in parallel.
    """
    
    def __init__(self, cosmos_client, database_name: str, container_name: str = "grants"):
        """
        Initialize the async vector search service.
        
        Args:
            cosmos_client: Azure Cosmos async client instance
            database_name: Database name
            container_name: Container name (default: "grants")
        """
        self.client = cosmos_client
        self.database_name = database_name
        self.container_name = container_name
        self.database = None
        self.container = None
    
    async def __aenter__(self):
        """Async context manager entry - initialize connections."""
        self.database = self.client.get_database_client(self.database_name)
        self.container = self.database.get_container_client(self.container_name)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - cleanup connections."""
        pass  # Client cleanup handled externally
    
    async def vector_search_source_ids(self, query_embedding: List[float], source_ids: List[str], top_k: int = 5) -> List[Dict[str, Any]]:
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
                SELECT TOP {top_k} c.id, c.title, c.abstract, c.source_name, c.source_id, 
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
    
    async def search_all_embeddings(self, query_embeddings: List[List[float]], source_ids: List[str], top_k: int = 5) -> List[List[Dict[str, Any]]]:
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


class AsyncEmbeddingService:
    """
    Asynchronous embedding service using Azure OpenAI.
    """
    
    def __init__(self, api_version: str, azure_endpoint: str, api_key: str, model: str):
        """
        Initialize the async embedding service.
        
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
    def clean_html_string(raw_html: str) -> str:
        """Remove HTML tags and clean whitespace from string."""
        tag_re = re.compile(r'<[^>]+>')
        no_tags = tag_re.sub('', raw_html)
        cleaned = re.sub(r'\s+', ' ', no_tags).strip()
        return cleaned
    
    @staticmethod
    def count_tokens(text_list: List[str], model_encoding: str = "cl100k_base") -> List[int]:
        """Count tokens in a list of text strings."""
        encoding = tiktoken.get_encoding(model_encoding)
        
        counts = []
        for text in text_list:
            tokens = encoding.encode(text)
            counts.append(len(tokens))
            
        return counts
    
    async def embeddings(self, data: List[Dict[str, Any]], max_tokens: int = 8192) -> tuple[bool, Optional[List[List[float]]]]:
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
            title = self.clean_html_string(d.get('title', ''))
            summary = self.clean_html_string(d.get('summary', ''))
            text = title + " " + summary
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


def generate_analysis_results(records_data: List[Dict[str, Any]], 
                              search_results_list: List[List[Dict[str, Any]]], 
                              default_scores: Optional[Dict[str, float]] = None) -> List[Dict[str, Any]]:
    """
    Generate analysis results in the format of ANALYIS_RESULTS_01 and ANALYIS_RESULTS_02.
    
    Args:
        records_data: List of record dictionaries with 'title' and 'summary' fields
        search_results_list: List of search results from search_all_embeddings, one per record
        default_scores: Optional dict with default score values (total, market, competitive, funding)
    
    Returns:
        List of formatted analysis result objects matching the mock_db_data structure
    """
    if default_scores is None:
        default_scores = {"total": 0.0, "market": 0.0, "competitive": 0.0, "funding": 0.0}
    
    analysis_results = []
    
    for record_idx, (record, search_results) in enumerate(zip(records_data, search_results_list)):
        # Extract record UUID/ID
        record_uuid = record.get('uuid') or record.get('id', f"record-{record_idx}")
        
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


async def run_portfolio_analysis(analysis_id: str, 
                                 portfolio_records: List[Dict[str, Any]], 
                                 sources: List[str], 
                                 top_k: int = 10) -> List[Dict[str, Any]]:
    """
    Run complete portfolio analysis workflow.
    
    Args:
        analysis_id: UUID of the analysis
        portfolio_records: List of portfolio record documents
        sources: List of source UUIDs to search against
        top_k: Number of top results to return per record
        
    Returns:
        List of analysis results ready to be saved to database
    """
    # Get environment variables
    db_url = os.environ.get("AZURE_COSMOS_ENDPOINT")
    db_key = os.environ.get("AZURE_COSMOS_KEY")
    db_name = os.environ.get("AZURE_COMOS_DATABASE_NAME")
    
    api_version = os.environ.get("API_VERSION")
    model_endpoint = os.environ.get("MODEL_ENDPOINT")
    api_key = os.environ.get("KEY")
    embedding_model = os.environ.get("EMBEDDING_MODEL")
    
    # Initialize Cosmos client
    cosmos_client = CosmosClient(db_url, credential=db_key)
    
    try:
        # Generate embeddings
        async with AsyncEmbeddingService(
            api_version=api_version,
            azure_endpoint=model_endpoint,
            api_key=api_key,
            model=embedding_model
        ) as embedding_service:
            
            status, embeddings = await embedding_service.embeddings(portfolio_records)
            
            if not status:
                raise Exception("Failed to generate embeddings - token limit exceeded")
        
        # Perform vector searches
        async with AsyncVectorSearchService(cosmos_client, db_name) as search_service:
            all_results = await search_service.search_all_embeddings(embeddings, sources, top_k=top_k)
        
        # Format results
        analysis_results = generate_analysis_results(portfolio_records, all_results)
        
        return analysis_results
        
    finally:
        # Cleanup cosmos client
        await cosmos_client.close()


# EOF
