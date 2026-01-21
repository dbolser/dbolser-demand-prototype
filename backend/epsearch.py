import requests
import json
from dotenv import load_dotenv
load_dotenv()

import os


def api_search(search_term,search_function):

    status,results = globals()[search_function](search_term)

    if status:
        print(results['total_count'])

        if results['total_count'] > 0:

            with open('./tmp/data.json', 'w') as f:
                json.dump(results, f, indent=4)


    return

# 01 - USA - GRANTS

def usa_grants(search_term):

    """Search for USA grant opportunities using simpler grant api

    """

    API_KEY = os.getenv("API_KEY_SIMPLER_GRANTS")
    BASE_URL = "https://api.simpler.grants.gov"

    # These headers will authenticate your API call
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"

    }

    page_offset = 1
    page_size=25

    payload = {
        "filters": {
            "opportunity_status": {"one_of": ["posted", "forecasted"]}
        },
        "pagination": {
            "page_offset": page_offset,
            "page_size": page_size,
            "sort_order": [
                {
                    "order_by": "post_date",
                    "sort_direction": "descending"
                }
            ]
        }   
        }
    
    # Add search term if provided
    if search_term:
        payload["query"] = search_term

    opportunities = []

    for page_offset in range(1,100):
    
        payload['pagination']['page_offset'] = page_offset

        response = requests.post(
            f"{BASE_URL}/v1/opportunities/search",
            headers=headers,
            json=payload
        )
    
        if response.status_code == 200:
            data = response.json()

            opportunities = opportunities + data["data"]
            if len(data["data"]) < page_size:

                allResult =  {
                        "result": opportunities,
                        "total_count": len(opportunities)
                    }

                return True,allResult
        else:
            return False,None


def test_usa_grants():

    status,results = usa_grants("clinical trials cancer")

    if status:
        print(len(results))

#02 - TRACXN

def tracxn(searchquery):

    accessToken = os.getenv("API_TOKEN_TRACXN")
    
    requestUrl = "https://platform.tracxn.com/api/2.2/playground/companies"

    requestBody = {
        "filter": {
          "query": [searchquery]
        }
    }

    totalCount = 20
    max_count=100
    i = 0
    allResult =  {
        "result": [],
        "total_count": totalCount
    }
    while i < totalCount:
        if i >= max_count:
            break
        requestBody['from'] = i
        res = requests.post(requestUrl, headers={'accessToken': accessToken}, json=requestBody)
        if res.status_code == 200:
            result = res.json()
            totalCount = result['total_count']
            allResult["result"].extend(result["result"])
            i += 20
        else:
            totalCount = 0
            return False, res.json()

    allResult["total_count"] = totalCount
    return True,allResult


def test_tracxn():

    s,allResult = tracxn("Language models")

    if s:

        print(allResult["total_count"])

        r = allResult['result'][0]

        print(r['name'])
        print(r['websiteInfo']['url'])
        print(r['description']['long'])

        print()
        print(r.keys())

    else:
        print(allResult)


#03 - NEWS API 

def news_api(searchquery):

    API_KEY = os.getenv("API_KEY_NEWS_API")

    url = 'https://newsapi.org/v2/everything'

    pageSize = 100
    page = 1

    params = {
        'q': searchquery,
        'apiKey': API_KEY,
        'sortBy': 'relevancy',
        'pageSize':pageSize,
        'page':page
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status() # Raises an error for 4xx or 5xx responses
        data = response.json()

        if response.status_code == 200:

            print(data.keys())
            
            print(f"Found {data['totalResults']} articles.")
            print(len(data['articles']))
            # Process the first article title
            if data['articles']:
                print("Latest popular headline:", data['articles'][0]['title'])
                print("Latest popular headline:", data['articles'][1]['title'])

        else:

            print(response.status_code)

    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")


    return


def test_newsapi():


    news_api('bitcoin')


    return


if __name__ == "__main__":

    test_newsapi()


