import boto3
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from botocore.exceptions import ClientError

import concurrent.futures
import logging

MAX_WORKERS = 10 

load_dotenv()

API_KEY = os.getenv("AWS_BEARER_TOKEN_BEDROCK")
os.environ['AWS_BEARER_TOKEN_BEDROCK'] = API_KEY

BEDROCK_CLIENT = boto3.client(service_name='bedrock-runtime',region_name="us-east-1")

MAX_TOKEN_LIMIT = 8192 
CHAR_LIMIT = int(MAX_TOKEN_LIMIT * 2.8)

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
    
def aws_bedrock_batch(input_text, id, model_id="amazon.titan-embed-text-v1"):
    """
    Generate batch embeddings using AWS BEDROCK with token truncation.
    """
    try:
        # 1. Truncate text if it exceeds a safe character limit
        # Note: Titan V1 specifically prefers text under 8k tokens.
        if len(input_text) > CHAR_LIMIT:
            input_text = input_text[:CHAR_LIMIT]
            logging.info(f"Input for ID {id} was truncated to stay within limits.")

        # 2. Create request body
        body = json.dumps({
            "inputText": input_text,
        })

        accept = "application/json"
        content_type = "application/json"
        
        # 3. Invoke Model
        response = BEDROCK_CLIENT.invoke_model(
            body=body, 
            modelId=model_id, 
            accept=accept, 
            contentType=content_type
        )
        
        response_body = json.loads(response.get('body').read())
        embedding = response_body.get('embedding')

        return {
            "id": id,
            "e": embedding
        }
    
    except BEDROCK_CLIENT.exceptions.ValidationException as e:
        error_msg = str(e)
        if "too many input tokens" in error_msg.lower():
            logging.error(f"Error processing ID {id}: {e}")
            return None
        else:
            logging.error(f"Error processing ID {id}: {e}")
            return None

    except Exception as e:
        # Improved error handling for Bedrock ClientErrors
        logging.error(f"Error processing ID {id}: {e}")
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

def single_max_tokens():

    file_path = Path("tests/fixtures/description_9446.txt")

    content = file_path.read_text(encoding="utf-8")

    e = aws_bedrock_batch(content,1)

    return 

if __name__ == "__main__":
    single_max_tokens()
