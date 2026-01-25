import requests
import json
import time
from dotenv import load_dotenv
load_dotenv()
import re

import os


def api_search(search_term,search_function):

    status,results = globals()[search_function](search_term)


    if status:
        if results['total_count'] > 0:
            res = results['result']
        return  res
    else:
        return []
    


# 01 - USA - GRANTS

def map_usa_grants(source_data):
    """
    Maps raw grant data to a simplified schema.
    """
    
    # Extract the nested summary dictionary safely
    summary = source_data.get('summary', {})
    
    # Logic to determine the best available closing date
    closing_date = source_data.get('close_date')
    if not closing_date:
        closing_date = source_data.get('forecasted_close_date')

    # Helper to remove HTML tags from description
    raw_description = summary.get('summary_description', '')
    clean_description = None
    if raw_description:
        clean_description = re.sub(r'<[^>]+>', '', raw_description)

    # Construct the target dictionary
    return {
        "id": source_data.get('opportunity_number'),
        "title": source_data.get('opportunity_title'),
        "stage": source_data.get('opportunity_status'),
        "funder": source_data.get('agency_name'),
        "closingdate": closing_date,
        "value": summary.get('award_ceiling'),
        "description": clean_description,
        "contact": summary.get('agency_contact_description'),
        "email": summary.get('agency_email_address'),
        "phone": None,  # Phone data is not present in the source keys
        "link": summary.get('additional_info_url')
    }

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

                op = []

                for o in opportunities:

                    op.append(map_usa_grants(o))

                allResult =  {
                        "result": op,
                        "total_count": len(op)
                    }

                return True,allResult
        else:
            return False,None


def test_usa_grants():

    status,results = usa_grants("clinical trials cancer")

    if status:
        print(results['total_count'])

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

    # Only returns first page need to upgrade API

    API_KEY = os.getenv("API_KEY_NEWS_API")

    opportunities = []

    url = 'https://newsapi.org/v2/everything'

    page_size = 100
    page = 1
    params = {
            'q': searchquery,
            'apiKey': API_KEY,
            'sortBy': 'relevancy',
            'pageSize':page_size,
            'page':page
            }

    for page in range(1,2):

        params['page'] = page 
        response = requests.get(url, params=params)

        if response.status_code == 200:
            
            data = response.json()
            opportunities = opportunities + data["articles"]

            if len(data["articles"]) < page_size:

                allResult =  {
                    "result": opportunities,
                    "total_count": data['totalResults']
                    }
                
                return True,allResult
            
        else:
            return False,None
        
def news_api_dev(searchquery):

    # Only returns first page need to upgrade API

    API_KEY = os.getenv("API_KEY_NEWS_API")

    opportunities = []

    url = 'https://newsapi.org/v2/everything'

    page_size = 100
    page = 1
    params = {
            'q': searchquery,
            'apiKey': API_KEY,
            'sortBy': 'relevancy',
            'pageSize':page_size,
            'page':page
            }


    params['page'] = page 
    response = requests.get(url, params=params)

    if response.status_code == 200:
        
        data = response.json()
        opportunities = opportunities + data["articles"]

        allResult =  {
            "result": opportunities,
            "total_count": data['totalResults']
            }
            
        return True,allResult
        
    else:
        return False,None
        
            
def test_newsapi():


    s,r = news_api_dev('bitcoin')

    if s:
        print(r['total_count'])
        print(r['result'][0])


    return


if __name__ == "__main__":

    res = api_search("clinical trials cancer",'usa_grants')

    r = res[0]

    print(r.keys())

    print(r)


