# uvicorn main:app --reload

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from fastapi.middleware.cors import CORSMiddleware
import random
import logging

from dbsearch import search_demand_database,demand_database_record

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
    terms: List[str]

class SearchRequest(BaseModel):
    groups: List[GroupInput]

class ReportRequest(BaseModel):
    selectedIds: List[int]


# --- Endpoints ---

@app.post("/search")
async def search_items(request: SearchRequest):
    response_data = []
    for group in request.groups:

        logger.info(f"{group.groupId}  :  {group.terms}")
        formatted_results = search_demand_database(" ".join(group.terms))

        total_score = 0.0
        for r in formatted_results:
            total_score = total_score + float(r['score'])
        avg_score = total_score / len(formatted_results)
   
        response_data.append({
            "groupId": group.groupId,
            "groupScore": avg_score,
            "results": formatted_results
        })
    return response_data

@app.get("/details/{item_id}")
async def get_details(item_id: int):

    result = demand_database_record(item_id)
    
    if result:
        return result
    else:
        raise HTTPException(status_code=404, detail="Item not found")

# UPDATED: Returns only list of IDs
@app.post("/report")
async def generate_report(request: ReportRequest):
    print(f"Generating report for IDs: {request.selectedIds}")
    
    return {
        "reportTitle": "Report",
        "count": len(request.selectedIds),
        "ids": request.selectedIds
    }