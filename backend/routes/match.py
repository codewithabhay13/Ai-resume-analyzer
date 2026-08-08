from fastapi import APIRouter, HTTPException
from datetime import datetime
from bson import ObjectId
from models import MatchRequest
from services.ai_service import match_resume_with_job_ai, analyze_resume_with_ai
from database import get_history_collection

router = APIRouter(prefix="/api", tags=["Match"])

@router.post("/match")
async def match_resume(req: MatchRequest):
    """
    Compare candidate resume against job description, calculate match score, and store result in MongoDB.
    """
    if not req.resumeText or not req.resumeText.strip():
        raise HTTPException(status_code=400, detail="Resume text is required for matching.")
    if not req.jobDescription or not req.jobDescription.strip():
        raise HTTPException(status_code=400, detail="Job description is required for matching.")

    # Obtain profile if not passed
    parsed_profile = req.parsedProfile
    if not parsed_profile:
        parsed_profile = analyze_resume_with_ai(req.resumeText)

    # Perform AI / Rule match
    match_res = match_resume_with_job_ai(req.resumeText, req.jobDescription, parsed_profile)

    # Prepare document for history DB
    now_iso = datetime.utcnow().isoformat() + "Z"
    
    # Extract job title preview from job description
    lines = [l.strip() for l in req.jobDescription.split('\n') if l.strip()]
    job_title = lines[0][:50] if lines else "Job Match"

    record = {
        "resumeText": req.resumeText,
        "jobDescription": req.jobDescription,
        "jobTitle": job_title,
        "candidateName": parsed_profile.get("name", "Candidate"),
        "matchScore": match_res["matchScore"],
        "matchedSkills": match_res["matchedSkills"],
        "missingSkills": match_res["missingSkills"],
        "strengths": match_res.get("strengths", []),
        "suggestions": match_res.get("improvements", []),
        "improvements": match_res.get("improvements", []),
        "recommendation": match_res.get("recommendation", ""),
        "roadmap": match_res.get("roadmap", []),
        "createdAt": now_iso
    }

    history_col, is_mongo_connected, in_mem_store = get_history_collection()

    if is_mongo_connected:
        try:
            inserted = history_col.insert_one(record)
            record["id"] = str(inserted.inserted_id)
            if "_id" in record:
                del record["_id"]
        except Exception as e:
            print("MongoDB write error:", e)
            record["id"] = f"mem_{len(in_mem_store) + 1}"
            in_mem_store.append(record)
    else:
        record["id"] = f"mem_{len(in_mem_store) + 1}"
        in_mem_store.append(record)

    return {
        "success": True,
        "data": record
    }
