# uvicorn main:app --reload
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from fastapi.middleware.cors import CORSMiddleware
import random
import logging

from dbsearch import search_demand_database,demand_database_record
from pdbsearch import patent_database_record
from utils import extract_patent_numbers


logger = logging.getLogger("uvicorn")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Data Models ---

class GroupInput(BaseModel):
    groupId: str
    text: str

class SearchRequest(BaseModel):
    groups: List[GroupInput]
    searchType: str = 'invention'  # 'patent' or 'invention'
    datasources: List[str] = []  # List of selected datasource IDs

class ReportRequest(BaseModel):
    selectedIds: List[int]


def dummy_reults():

    formatted_results = []

    return formatted_results

# --- Endpoints ---

@app.post("/api/search")
async def search_items(request: SearchRequest):
    response_data = []

    logger.info(f"Search Type: {request.searchType}")
    logger.info(f"Selected Datasources: {request.datasources}")

    for group in request.groups:

        logger.info(f"{group.groupId}  :  {group.text}")

        title = "Invention Description"
        search_text = group.text

        # If search type is 'patent', try to extract patent numbers and search patents first
        if request.searchType == 'patent':
            search_text_tested = extract_patent_numbers(search_text)

            title = "Patent(s): "

            patents_metadata = []
            pn = search_text_tested[0]
            title = title + pn + " "
            metadata = patent_database_record(pn)
            if metadata:
                patents_metadata.append(metadata)

            logger.info(f"Patent Search: {len(patents_metadata)}")

            if len(patents_metadata) > 0:
                search_text = ""
                for metadata in patents_metadata:
                    search_text = search_text + metadata['metadata_publication_title'] + " : " + metadata['metadata_abstract'][0] + "\n\n"
                formatted_results = search_demand_database(search_text)
            else:
                search_text = "Patent not found in DB."
                formatted_results = dummy_reults()

        else:
            # For 'invention' search type, go directly to demand database
            formatted_results = search_demand_database(search_text)

        total_score = 0.0
        for r in formatted_results:
            total_score = total_score + float(r['score'])

        if len(formatted_results) == 0:
            avg_score = 0
        else:
            avg_score = total_score / len(formatted_results)
   
        response_data.append({
            "groupId": group.groupId,
            "groupTitle":title,
            "groupAbstract":search_text,
            "groupScore": avg_score,
            "results": formatted_results
        })


    return response_data

@app.get("/api/details/{item_id}")
async def get_details(item_id: int):

    result = demand_database_record(item_id)
    
    if result:
        return result
    else:
        raise HTTPException(status_code=404, detail="Item not found")

# UPDATED: Returns only list of IDs
@app.post("/api/report")
async def generate_report(request: ReportRequest):
    print(f"Generating report for IDs: {request.selectedIds}")

    return {
        "reportTitle": "Report",
        "count": len(request.selectedIds),
        "ids": request.selectedIds
    }

@app.get("/api/datasources")
async def get_datasources():
    """Returns list of available datasources"""
    datasources = [
        {"id": "demand_v0_beta_open_grants", "name": "USA - Open Grants", "enabled": True},
        {"id": "demand_v0_beta", "name": "USA - Grants ; Contracts ; SBIR", "enabled": True},
        {"id": "public_sbri_awards", "name": "USA - SBIR", "enabled": False}
    ]
    return datasources

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)