# uvicorn main:app --reload

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from fastapi.middleware.cors import CORSMiddleware
import random
import logging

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

# --- Mock Database ---
MOCK_DATA = [
    {
        "id": 1,
        "uuid": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Renewable Energy Infrastructure Grant",
        "closingdate": "2024-12-31",
        "funder": "Global Green Initiative",
        "stage": "Open",
        "value": 500000.00,
        "description": "Funding for solar array installation in rural communities.",
        "contact": "Jane Doe",
        "email": "j.doe@globalgreen.org",
        "phone": "+1-555-010-9988",
        "link": "https://globalgreen.org/grants/solar-2024",
        "embedding": [0.012, -0.004, 0.087] 
    },
    {
        "id": 2,
        "uuid": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
        "title": "Urban AI Mobility Pilot",
        "closingdate": "2025-03-15",
        "funder": "TechCity Ventures",
        "stage": "Draft",
        "value": 1250000.50,
        "description": "Pilot program for AI-driven traffic management systems.",
        "contact": "Marcus Smith",
        "email": "m.smith@techcity.io",
        "phone": "+44-20-7946-0958",
        "link": "https://techcity.io/mobility-lab",
        "embedding": [-0.045, 0.022, -0.011]
    },
    {
        "id": 3,
        "uuid": "a1b2c3d4-e5f6-4g7h-8i9j-k0l1m2n3o4p5",
        "title": "Clean Water Access Fund",
        "closingdate": "2024-08-20",
        "funder": "Oasis Foundation",
        "stage": "Closed",
        "value": 75000.00,
        "description": "Small scale grants for community-led water filtration projects.",
        "contact": "Sarah Chen",
        "email": "schen@oasisfoundation.net",
        "phone": None,
        "link": "https://oasisfoundation.net/apply",
        "embedding": [0.033, -0.021, 0.009]
    }
]

# --- Endpoints ---

@app.post("/search")
async def search_items(request: SearchRequest):
    response_data = []
    for group in request.groups:

        #logger.info(f"{group.groupId}  :  {group.terms}")


        group_results_raw = random.sample(MOCK_DATA, k=random.randint(1, 3))
        
        total_score_val = 0.2
        avg_score = int(total_score_val / len(group_results_raw)) if group_results_raw else 0
        
        formatted_results = []
        for item in group_results_raw:
            formatted_results.append({
                "id": item["id"],
                "score": 0.1,
                "title": item["title"],
                "stage": item["stage"],
                "funder": item["funder"],
                "closingDate": item["closingdate"],
                "value": item["value"]
            })

        response_data.append({
            "groupId": group.groupId,
            "groupScore": f"{avg_score}%",
            "results": formatted_results
        })
    return response_data

@app.get("/details/{item_id}")
async def get_details(item_id: int):

    result = next((item for item in MOCK_DATA if item["id"] == item_id), None)
    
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