from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware
import random

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Updated Data Models ---

class GroupInput(BaseModel):
    groupId: str
    terms: List[str]

class SearchRequest(BaseModel):
    groups: List[GroupInput]

# --- Mock Database ---
MOCK_DATA = [
    { "id": 101, "score_val": 98, "score": "98%", "title": "Software License Renewal", "stage": "Discovery", "funder": "Internal Ops", "closingDate": "2023-12-01", "value": "$120,000", "description": "Renewal of enterprise wide software licenses...", "department": "IT", "owner": "John Doe" },
    { "id": 102, "score_val": 85, "score": "85%", "title": "Office Furniture Supply", "stage": "Tender", "funder": "Facilities Grant", "closingDate": "2023-11-15", "value": "$45,000", "description": "Supply and delivery of ergonomic chairs...", "department": "Facilities", "owner": "Jane Smith" },
    { "id": 103, "score_val": 72, "score": "72%", "title": "Security Services", "stage": "Evaluation", "funder": "Corp HQ", "closingDate": "2024-01-20", "value": "$200,000", "description": "24/7 onsite security personnel...", "department": "Operations", "owner": "Mike Ross" },
    { "id": 104, "score_val": 60, "score": "60%", "title": "Catering Contract", "stage": "Awarded", "funder": "Staff Welfare", "closingDate": "2023-10-30", "value": "$15,000", "description": "Daily catering services...", "department": "HR", "owner": "Rachel Green" },
    { "id": 105, "score_val": 60, "score": "60%", "title": "Catering Contract", "stage": "Awarded", "funder": "Staff Welfare", "closingDate": "2023-10-30", "value": "$15,000", "description": "Daily catering services...", "department": "HR", "owner": "Rachel Green" },
    { "id": 106, "score_val": 60, "score": "60%", "title": "Catering Contract", "stage": "Awarded", "funder": "Staff Welfare", "closingDate": "2023-10-30", "value": "$15,000", "description": "Daily ssss services...", "department": "HR", "owner": "Rachel Green" }
]

@app.post("/search")
async def search_items(request: SearchRequest):
    """
    Accepts multiple groups of search terms.
    Returns a list of result objects, one for each group.
    """
    response_data = []

    for group in request.groups:
        # In a real app, we would filter MOCK_DATA based on group.terms
        # For this demo, we'll assign random items to different groups to show variety
        
        # 1. Pick random items to simulate different search results per group
        # (Shuffling so groups look different)
        import random
        group_results_raw = random.sample(MOCK_DATA, k=random.randint(1, 5))
        
        # 2. Calculate a Dummy "Group Total Score" (e.g., Average of item scores)
        total_score_val = sum(item["score_val"] for item in group_results_raw)
        avg_score = int(total_score_val / len(group_results_raw)) if group_results_raw else 0
        
        # 3. Format the results for the frontend
        formatted_results = []
        for item in group_results_raw:
            formatted_results.append({
                "id": item["id"],
                "score": item["score"],
                "title": item["title"],
                "stage": item["stage"],
                "funder": item["funder"],
                "closingDate": item["closingDate"],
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

# Run with: uvicorn main:app --reload