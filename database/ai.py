import boto3
import os
import json

from dotenv import load_dotenv
from botocore.exceptions import ClientError

import concurrent.futures

MAX_WORKERS = 10 

load_dotenv()

API_KEY = os.getenv("AWS_BEARER_TOKEN_BEDROCK")
os.environ['AWS_BEARER_TOKEN_BEDROCK'] = API_KEY

BEDROCK_CLIENT = boto3.client(service_name='bedrock-runtime',region_name="us-east-1")

def aws_bedrock(input_text, 
                model_id = "amazon.titan-embed-text-v1"):

    """
    Generate embeddings using AWS BEDROCK.
    """

    try:

        # Create request body.
        body = json.dumps({
            "inputText": input_text,
        })

        accept = "application/json"
        content_type = "application/json"
        response = BEDROCK_CLIENT.invoke_model(
            body=body, modelId=model_id, accept=accept, contentType=content_type
        )
        response_body = json.loads(response.get('body').read())

        embedding = response_body['embedding']

        return embedding

    except ClientError as err:
        message = err.response_body["Error"]["Message"]
        
        return None
    
def aws_bedrock_batch(input_text,id, 
                model_id = "amazon.titan-embed-text-v1"):

    """
    Generate batch embeddings using AWS BEDROCK.
    """

    try:

        # Create request body.
        body = json.dumps({
            "inputText": input_text,
        })

        accept = "application/json"
        content_type = "application/json"
        response = BEDROCK_CLIENT.invoke_model(
            body=body, modelId=model_id, accept=accept, contentType=content_type
        )
        response_body = json.loads(response.get('body').read())

        embedding = response_body['embedding']

        return {
                "id":id,
                "e":embedding
                }

    except ClientError as err:
        message = err.response_body["Error"]["Message"]
        
        return None


def aws_bedrock_multiple(texts,ids):

    results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:

        future_to_text = {
            executor.submit(aws_bedrock_batch, text, id ): text
            for text,id in zip(texts,ids)
        }
        
        # Iterate over the completed futures and collect results
        for future in concurrent.futures.as_completed(future_to_text):
            result = future.result()
            results.append(result)

    return results

def aws_bedrock_multiple_no_ids(texts):

    ids = list(range(0, len(texts)))

    results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:

        future_to_text = {
            executor.submit(aws_bedrock_batch, text, id ): text
            for text,id in zip(texts,ids)
        }
        
        # Iterate over the completed futures and collect results
        for future in concurrent.futures.as_completed(future_to_text):
            result = future.result()
            results.append(result)

    embeddings = [d["e"] for d in sorted(results, key=lambda x: x["id"])]

    return  embeddings

def single():

    input_text = "What are the different services that you offer?"
    e = aws_bedrock(input_text)
    print(e)

def multiple():

    texts = ["What are the different services that you offer?", 
             "This method runs multiple synchronous boto3.invoke_model calls simultaneously using a thread pool. Since the network call (I/O) is the bottleneck, threading is very effective.",
             "What are the different services that you offer?", 
             "This method runs multiple synchronous boto3.invoke_model calls simultaneously using a thread pool. Since the network call (I/O) is the bottleneck, threading is very effective."]

    ids = [1,2,44,56]

    results = aws_bedrock_multiple(texts,ids)

    for r in results:
        print(r['id'],r['e'][0:5])

def multiple_no_ids():

    texts = ["What are the different services that you offer? Telephone and call.", 
             "This method runs multiple synchronous boto3.invoke_model calls simultaneously using a thread pool. Since the network call (I/O) is the bottleneck, threading is very effective. Stuff Stuff and more stuff.",
             "What are the different services that you offer?", 
             "This method runs multiple synchronous boto3.invoke_model calls simultaneously using a thread pool. Since the network call (I/O) is the bottleneck, threading is very effective."]


    results = aws_bedrock_multiple_no_ids(texts)

    print()

    for i,r in enumerate(results):
        print(i," : ",r[0:5])

    return
    

if __name__ == "__main__":
    multiple_no_ids()
