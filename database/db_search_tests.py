#Todo


def hybrid_search(container, query_text, query_embedding, top_k=5):
    """
    Performs a hybrid search combining Vector Search and Full-Text Search 
    using Reciprocal Rank Fusion (RRF).
    """
    
    # The query uses RRF to combine the scores of vector distance and text relevance
    search_query = f"""
    SELECT TOP {top_k} c.title, c.abstract
    FROM c
    ORDER BY RANK RRF(
        FullTextScore(c.title, c.abstract),
        VectorDistance(c.embedding, {query_embedding})
    )
    """

    try:
        results = container.query_items(
            query=search_query,
            enable_cross_partition_query=True
        )
        
        return list(results)

    except Exception as e:
        print(f"An error occurred during hybrid search: {e}")
        return []
    
def search_cancer_drug(container):
    """
    Executes a fuzzy full-text search for 'red' and 'bycycle' (typo-tolerant).
    """
    
    # Defining the query exactly as requested
    query = """
    SELECT TOP 10 c.title
    FROM c
    WHERE FullTextContains(c.title, {"term": "cancer", "distance": 1}) 
      AND FullTextContains(c.title, {"term": "drug", "distance": 2})
    """

    # Executing the query
    # enable_cross_partition_query is usually required for global searches
    items = container.query_items(
        query=query,
        enable_cross_partition_query=True
    )

    # Convert the resulting proxy object to a list
    results = list(items)
    
    return results

def get_top_ranked_medical_results(container):
    """
    Executes a ranked full-text search for 'drug' and 'cancer' in the title.
    """
    
    # The query uses the RANK keyword to sort by the relevance score
    # produced by the FullTextScore function.
    query = """
    SELECT TOP 10 c.id,c.title,c.abstract
    FROM c
    ORDER BY RANK FullTextScore(c.abstract, "drug", "cancer")
    """

    # execute_query returns a proxy object that we convert to a list
    items = container.query_items(
        query=query,
        enable_cross_partition_query=True
    )

    results = list(items)
    
    return results

def search_with_scores(container, term1="drug", term2="cancer"):
    """
    Executes a ranked full-text search and returns the relevance score for each item.
    """
    
    # We include FullTextScore in the SELECT statement to see the value
    query = """
    SELECT TOP 10 
        c.id, 
        c.title,
        c.source_name
    FROM c
    ORDER BY RANK FullTextScore(c.title, @t1, @t2)
    """

    parameters = [
        {"name": "@t1", "value": term1},
        {"name": "@t2", "value": term2}
    ]

    items = container.query_items(
        query=query,
        parameters=parameters,
        enable_cross_partition_query=True
    )

    return list(items)
