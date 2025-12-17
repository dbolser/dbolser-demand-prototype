from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# --- 1. CORS Configuration ---
# This allows your HTML file (running locally) to talk to this Python server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. Data Models ---
class SearchRequest(BaseModel):
    terms: List[str]

# --- 3. Mock Database ---
# We store the data here on the server side
MOCK_DATA = [
    { 
        "id": 101, 
        "score": "98%", 
        "title": "Software License Renewal Blah Blah", 
        "closingDate": "2023-12-01", 
        "value": "$120,000", 
        "description": "Renewal of enterprise wide software licenses for the fiscal year 2024.", 
        "department": "IT", 
        "owner": "John Doe" 
    },
    { 
        "id": 102, 
        "score": "85%", 
        "title": "Office Yes Furniture Supply", 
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
        "closingDate": "2024-01-20", 
        "value": "$200,000", 
        "description": "24/7 No onsite security personnel for HQ and remote offices.", 
        "department": "Operations", 
        "owner": "Mike Ross" 
    },
    { 
        "id": 104, 
        "score": "60%", 
        "title": "Catering Contract", 
        "closingDate": "2023-10-30", 
        "value": "$15,000", 
        "description": "Once upoon a time in a land far far away.", 
        "department": "HR", 
        "owner": "Rachel Green" 
    }
]

# --- 4. API Endpoints ---

@app.post("/search")
async def search_items(request: SearchRequest):
    """
    Accepts a list of search terms.
    In a real app, we would filter MOCK_DATA based on terms.
    For this dummy, we just return the full summary list.
    """
    print(f"Received search terms: {request.terms}")
    
    # Return a simplified list for the table (excluding heavy details if needed)
    summary_list = []
    for item in MOCK_DATA:
        summary_list.append({
            "id": item["id"],
            "score": item["score"],
            "title": item["title"],
            "closingDate": item["closingDate"],
            "value": item["value"]
        })
    return summary_list

@app.get("/details/{item_id}")
async def get_details(item_id: int):
    """
    Accepts an ID and returns the full details for that specific item.
    """
    print(f"Fetching details for ID: {item_id}")
    
    # Find the item in our mock database
    result = next((item for item in MOCK_DATA if item["id"] == item_id), None)
    
    if result:
        return result
    else:
        raise HTTPException(status_code=404, detail="Item not found")

# To run: uvicorn main:app --reload