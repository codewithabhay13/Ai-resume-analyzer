from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict

class AnalyzeRequest(BaseModel):
    resumeText: str

class ResumeProfile(BaseModel):
    name: str = "Candidate"
    skills: List[str] = []
    education: List[str] = []
    experience: List[str] = []
    projects: List[str] = []
    strengths: List[str] = []
    summary: str = ""
    rawText: Optional[str] = None

class MatchRequest(BaseModel):
    resumeText: str
    jobDescription: str
    parsedProfile: Optional[Dict[str, Any]] = None

class MatchResponse(BaseModel):
    id: Optional[str] = None
    matchScore: int
    matchedSkills: List[str]
    missingSkills: List[str]
    strengths: List[str]
    improvements: List[str]
    recommendation: str
    roadmap: List[str]
    createdAt: str
