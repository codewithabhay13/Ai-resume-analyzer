from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Request
from typing import Optional
from models import AnalyzeRequest
from services.pdf_service import extract_text_from_pdf
from services.ai_service import analyze_resume_with_ai

router = APIRouter(prefix="/api", tags=["Analyze"])

@router.post("/analyze")
async def analyze_resume(
    request: Request,
    file: Optional[UploadFile] = File(None),
    resumeText: Optional[str] = Form(None)
):
    """
    Analyze resume via uploaded PDF file, form-data raw text, or JSON body.
    """
    text_content = ""

    # Check if request has JSON payload
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        try:
            body = await request.json()
            text_content = body.get("resumeText", "").strip()
        except Exception:
            pass

    if not text_content:
        if file:
            if not file.filename.lower().endswith(".pdf"):
                raise HTTPException(status_code=400, detail="Only PDF files are supported.")
            contents = await file.read()
            try:
                text_content = extract_text_from_pdf(contents)
            except Exception as e:
                raise HTTPException(status_code=400, detail=str(e))
        elif resumeText:
            text_content = resumeText.strip()

    if not text_content:
        raise HTTPException(status_code=400, detail="Please provide either a PDF resume file or raw resume text.")

    try:
        profile_json = analyze_resume_with_ai(text_content)
        profile_json["rawText"] = text_content
        return {
            "success": True,
            "data": profile_json
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze resume: {str(e)}")
