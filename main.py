import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List

from database import db, create_document, get_documents
from schemas import User, Route, Activity, Achievement, SosEvent

app = FastAPI(title="HikeIt API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "HikeIt backend running"}

@app.get("/test")
def test_database():
    response = {
        "backend": "✅ Running",
        "database": "❌ Not Available",
        "database_url": "✅ Set" if os.getenv("DATABASE_URL") else "❌ Not Set",
        "database_name": "✅ Set" if os.getenv("DATABASE_NAME") else "❌ Not Set",
        "connection_status": "Not Connected",
        "collections": []
    }
    try:
        if db is not None:
            response["database"] = "✅ Available"
            response["connection_status"] = "Connected"
            try:
                response["collections"] = db.list_collection_names()[:10]
                response["database"] = "✅ Connected & Working"
            except Exception as e:
                response["database"] = f"⚠️ Connected but Error: {str(e)[:80]}"
        else:
            response["database"] = "⚠️ Available but not initialized"
    except Exception as e:
        response["database"] = f"❌ Error: {str(e)[:120]}"
    return response

# --- Minimal routes for initial prototype ---

class CreateRouteIn(BaseModel):
    name: str
    description: Optional[str] = None
    difficulty: str
    distance_km: float
    elevation_gain_m: float
    region: Optional[str] = None

@app.post("/api/routes")
def create_route(payload: CreateRouteIn):
    route = Route(**payload.model_dump())
    try:
        inserted_id = create_document("route", route)
        return {"id": inserted_id, "message": "Route created"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/routes")
def list_routes(difficulty: Optional[str] = None, region: Optional[str] = None, limit: int = 20):
    filt = {}
    if difficulty:
        filt["difficulty"] = difficulty
    if region:
        filt["region"] = region
    try:
        docs = get_documents("route", filt, limit)
        # Convert ObjectId and datetime to strings for JSON serialization
        for d in docs:
            if "_id" in d:
                d["id"] = str(d.pop("_id"))
            for k, v in list(d.items()):
                if hasattr(v, "isoformat"):
                    d[k] = v.isoformat()
        return {"items": docs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class CreateSosIn(BaseModel):
    user_id: str
    lat: float
    lon: float
    note: Optional[str] = None

@app.post("/api/sos")
def trigger_sos(payload: CreateSosIn):
    event = SosEvent(**payload.model_dump())
    try:
        sos_id = create_document("sosevent", event)
        return {"id": sos_id, "message": "SOS triggered"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/achievements/{user_id}")
def get_achievements(user_id: str, limit: int = 20):
    try:
        docs = get_documents("achievement", {"user_id": user_id}, limit)
        for d in docs:
            if "_id" in d:
                d["id"] = str(d.pop("_id"))
            for k, v in list(d.items()):
                if hasattr(v, "isoformat"):
                    d[k] = v.isoformat()
        return {"items": docs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
