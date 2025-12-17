from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SearchRequest(BaseModel):
    terms: List[str]

# --- UPDATED DATA WITH STAGE AND FUNDER ---
MOCK_DATA = [
    { 
        "id": 101, 
        "score": "98%", 
        "title": "Software License Renewal",
        "stage": "Discovery",          # New Field
        "funder": "Internal Ops",      # New Field
        "closingDate": "2023-12-01", 
        "value": "$120,000", 
        "description": "Renewal of enterprise wide software licenses for the fiscal year 2024.", 
        "department": "IT", 
        "owner": "John Doe" 
    },
    { 
        "id": 102, 
        "score": "85%", 
        "title": "Office Furniture Supply", 
        "stage": "Tender",             # New Field
        "funder": "Facilities Grant",  # New Field
        "closingDate": "2023-11-15", 
        "value": "$45,000", 
        "description": "Supply and delivery of ergonomic chairs and adjustable desks.", 
        "department": "Facilities", 
        "owner": "Jane Smith" 
    },
    { 
        "id": 103, 
        "score": "72%", 
        "title": "Security Services", 
        "stage": "Evaluation",         # New Field
        "funder": "Corp HQ",           # New Field
        "closingDate": "2024-01-20", 
        "value": "$200,000", 
        "description": "24/7 onsite security personnel for HQ and remote offices.", 
        "department": "Operations", 
        "owner": "Mike Ross" 
    },
    { 
        "id": 104, 
        "score": "60%", 
        "title": "Catering Contract", 
        "stage": "Awarded",            # New Field
        "funder": "Staff Welfare",     # New Field
        "closingDate": "2023-10-30", 
        "value": "$15,000", 
        "description": "Daily catering services for the staff cafeteria.", 
        "department": "HR", 
        "owner": "Rachel Green" 
    }
]

@app.post("/search")
async def search_items(request: SearchRequest):
    print(f"Received search terms: {request.terms}")
    
    summary_list = []
    for item in MOCK_DATA:
        summary_list.append({
            "id": item["id"],
            "score": item["score"],
            "title": item["title"],
            "stage": item["stage"],      # Include in response
            "funder": item["funder"],    # Include in response
            "closingDate": item["closingDate"],
            "value": item["value"]
        })
    return summary_list

@app.get("/details/{item_id}")
async def get_details(item_id: int):
    result = next((item for item in MOCK_DATA if item["id"] == item_id), None)
    if result:
        return result
    else:
        raise HTTPException(status_code=404, detail="Item not found")