import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import Config

from routes import analyze, match, history

app = FastAPI(
    title="AI ResumeMatch API",
    description="Intelligent Resume & Job Matching Backend System",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(analyze.router)
app.include_router(match.router)
app.include_router(history.router)

@app.get("/")
def root():
    return {
        "status": "online",
        "service": "AI ResumeMatch System API",
        "endpoints": [
            "POST /api/analyze",
            "POST /api/match",
            "GET /api/history",
            "GET /api/history/{id}",
            "DELETE /api/history/{id}"
        ]
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=Config.PORT, reload=True)
