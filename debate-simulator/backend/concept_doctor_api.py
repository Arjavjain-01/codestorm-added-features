"""
Concept-Doctor API - FastAPI Endpoints
RESTful API for the Concept-Doctor AI Tutor system
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

from concept_doctor import ConceptDoctor, create_concept_doctor
from concept_doctor_models import (
    LearningStyle, Subject, MistakeType, generate_student_id
)

# Router for Concept-Doctor endpoints
router = APIRouter(prefix="/api/concept-doctor", tags=["Concept-Doctor"])

# Global ConceptDoctor instance (initialized in main.py)
concept_doctor: Optional[ConceptDoctor] = None


def init_concept_doctor(llm_client=None, storage_path: str = "./student_profiles"):
    """Initialize the ConceptDoctor instance"""
    global concept_doctor
    concept_doctor = create_concept_doctor(
        llm_client=llm_client,
        storage_path=storage_path
    )
    return concept_doctor


# Request/Response Models

class DiagnoseRequest(BaseModel):
    question: str = Field(..., description="The question/problem")
    student_answer: str = Field(..., description="Student's answer")
    correct_answer: str = Field(..., description="Correct answer")
    subject: str = Field(..., description="Subject (physics, mathematics, biology, etc.)")
    topic: str = Field(..., description="Specific topic")
    student_id: Optional[str] = Field(None, description="Student ID for tracking")
    context: Optional[str] = Field("", description="Additional context")
    student_level: Optional[str] = Field("intermediate", description="Student level")
    generate_all_styles: Optional[bool] = Field(False, description="Generate all 6 teaching styles")


class DiagnoseResponse(BaseModel):
    success: bool
    diagnosis_id: str
    student_id: str
    mistake_type: str
    confidence: float
    root_cause: str
    recommended_styles: List[str]
    remodeled_concepts: Dict[str, Any]
    next_steps: List[str]
    prerequisite_topics: List[str]


class QuickCheckRequest(BaseModel):
    question: str
    student_answer: str
    correct_answer: str
    subject: str


class QuickCheckResponse(BaseModel):
    is_correct: bool
    mistake_type: str
    confidence: float
    description: str
    severity: str
    quick_tip: str


class RecordEffectivenessRequest(BaseModel):
    student_id: str = Field(..., description="Student ID")
    diagnosis_id: str = Field(..., description="Diagnosis ID")
    effectiveness_score: float = Field(..., ge=0.0, le=1.0, description="Effectiveness rating")
    style_used: str = Field(..., description="Teaching style used")


class StudentSummaryResponse(BaseModel):
    student_id: str
    preferred_style: str
    total_sessions: int
    total_diagnoses: int
    improvement_rate: float
    style_rankings: List[Dict[str, Any]]
    recurring_mistakes: Dict[str, int]


class LearningInsightsResponse(BaseModel):
    insights: List[str]
    recommendations: List[str]
    confidence: float


# API Endpoints

@router.get("/")
async def concept_doctor_root():
    """Health check for Concept-Doctor API"""
    return {
        "status": "healthy",
        "service": "Concept-Doctor AI Tutor",
        "version": "1.0.0",
        "description": "AI-powered mistake diagnosis and personalized concept remediation"
    }


@router.post("/diagnose", response_model=DiagnoseResponse)
async def diagnose_student_mistake(request: DiagnoseRequest):
    """
    Perform complete diagnosis of a student's mistake.
    
    This endpoint:
    1. Analyzes the student's error to classify mistake type
    2. Recommends optimal teaching styles based on student history
    3. Re-explains the concept in multiple teaching styles
    4. Provides actionable next steps
    
    **Example Use Case:**
    Student answers a physics question incorrectly → Get personalized remediation
    """
    if not concept_doctor:
        raise HTTPException(status_code=503, detail="Concept-Doctor not initialized")
    
    try:
        # Map subject string to enum
        try:
            subject = Subject(request.subject.lower())
        except ValueError:
            subject = Subject.GENERAL
        
        # Perform diagnosis
        diagnosis = concept_doctor.diagnose(
            question=request.question,
            student_answer=request.student_answer,
            correct_answer=request.correct_answer,
            subject=subject,
            topic=request.topic,
            student_id=request.student_id,
            context=request.context,
            student_level=request.student_level,
            generate_all_styles=request.generate_all_styles
        )
        
        return DiagnoseResponse(
            success=True,
            diagnosis_id=diagnosis.diagnosis_id,
            student_id=diagnosis.student_id,
            mistake_type=diagnosis.mistake_analysis.mistake_type.value,
            confidence=diagnosis.mistake_analysis.confidence,
            root_cause=diagnosis.root_cause,
            recommended_styles=[s.value for s in diagnosis.recommended_styles],
            remodeled_concepts=diagnosis.remodeled_concepts,
            next_steps=diagnosis.next_steps,
            prerequisite_topics=diagnosis.prerequisite_topics
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Diagnosis failed: {str(e)}")


@router.post("/quick-check", response_model=QuickCheckResponse)
async def quick_check_mistake(request: QuickCheckRequest):
    """
    Quick mistake analysis without full diagnosis.
    
    Returns basic mistake classification and a quick tip.
    Faster than full diagnosis, good for real-time feedback.
    """
    if not concept_doctor:
        raise HTTPException(status_code=503, detail="Concept-Doctor not initialized")
    
    try:
        # Map subject string to enum
        try:
            subject = Subject(request.subject.lower())
        except ValueError:
            subject = Subject.GENERAL
        
        result = concept_doctor.quick_check(
            question=request.question,
            student_answer=request.student_answer,
            correct_answer=request.correct_answer,
            subject=subject
        )
        
        return QuickCheckResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quick check failed: {str(e)}")


@router.post("/record-effectiveness")
async def record_effectiveness(request: RecordEffectivenessRequest):
    """
    Record how effective a diagnosis was for a student.
    
    Call this after the student interacts with the remediation
    to improve future recommendations.
    """
    if not concept_doctor:
        raise HTTPException(status_code=503, detail="Concept-Doctor not initialized")
    
    try:
        # Map style string to enum
        try:
            style_used = LearningStyle(request.style_used.lower())
        except ValueError:
            style_used = LearningStyle.STEP_BY_STEP
        
        # Create minimal diagnosis object for recording
        from concept_doctor_models import Diagnosis, MistakeAnalysis, MistakeType
        from datetime import datetime
        
        diagnosis = Diagnosis(
            diagnosis_id=request.diagnosis_id,
            timestamp=datetime.now(),
            student_id=request.student_id,
            subject=Subject.GENERAL,
            topic="",
            student_answer="",
            correct_answer="",
            question_context="",
            mistake_analysis=MistakeAnalysis(
                mistake_type=MistakeType.CONCEPTUAL_FLAW,
                confidence=0.5,
                description="",
                evidence=[],
                affected_concepts=[]
            ),
            root_cause="",
            recommended_styles=[],
            remodeled_concepts={},
            next_steps=[],
            prerequisite_topics=[]
        )
        
        summary = concept_doctor.record_effectiveness(
            student_id=request.student_id,
            diagnosis=diagnosis,
            effectiveness_score=request.effectiveness_score,
            style_used=style_used
        )
        
        return {
            "success": True,
            "message": "Effectiveness recorded successfully",
            "summary": summary
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to record effectiveness: {str(e)}")


@router.get("/student/{student_id}/summary", response_model=StudentSummaryResponse)
async def get_student_summary(student_id: str):
    """
    Get comprehensive summary of a student's learning profile.
    
    Includes:
    - Preferred learning styles
    - Performance metrics
    - Recurring mistake patterns
    - Subject breakdown
    """
    if not concept_doctor:
        raise HTTPException(status_code=503, detail="Concept-Doctor not initialized")
    
    try:
        summary = concept_doctor.get_student_summary(student_id)
        return StudentSummaryResponse(**summary)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get summary: {str(e)}")


@router.get("/student/{student_id}/insights", response_model=LearningInsightsResponse)
async def get_learning_insights(student_id: str):
    """
    Get AI-powered learning insights for a student.
    
    Provides actionable recommendations based on:
    - Learning style effectiveness
    - Recurring mistake patterns
    - Improvement trajectory
    """
    if not concept_doctor:
        raise HTTPException(status_code=503, detail="Concept-Doctor not initialized")
    
    try:
        insights = concept_doctor.get_learning_insights(student_id)
        return LearningInsightsResponse(**insights)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get insights: {str(e)}")


@router.post("/student/{student_id}/reset")
async def reset_student_profile(student_id: str):
    """
    Reset a student's profile (clear all history).
    
    Use this when a student wants to start fresh.
    """
    if not concept_doctor:
        raise HTTPException(status_code=503, detail="Concept-Doctor not initialized")
    
    try:
        success = concept_doctor.profiler.reset_profile(student_id)
        
        return {
            "success": success,
            "message": "Profile reset successfully" if success else "Profile not found"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reset profile: {str(e)}")


@router.get("/styles")
async def get_learning_styles():
    """Get all available learning styles with descriptions"""
    styles = []
    from concept_doctor_models import TEACHING_STYLE_CONFIGS
    
    for style, config in TEACHING_STYLE_CONFIGS.items():
        styles.append({
            "id": style.value,
            "name": config.name,
            "description": config.description
        })
    
    return {"styles": styles}


@router.get("/mistake-types")
async def get_mistake_types():
    """Get all mistake types with descriptions"""
    types = [
        {
            "id": "conceptual_flaw",
            "name": "Conceptual Flaw",
            "description": "Student doesn't understand the core idea"
        },
        {
            "id": "procedural_mistake",
            "name": "Procedural Mistake",
            "description": "Wrong steps but understands the concept"
        },
        {
            "id": "careless_error",
            "name": "Careless Error",
            "description": "Simple slip, calculation error"
        },
        {
            "id": "misconception",
            "name": "Misconception",
            "description": "Active wrong belief about concept"
        },
        {
            "id": "knowledge_gap",
            "name": "Knowledge Gap",
            "description": "Missing prerequisite knowledge"
        },
        {
            "id": "incorrect_assumption",
            "name": "Incorrect Assumption",
            "description": "Made wrong assumption"
        }
    ]
    
    return {"mistake_types": types}
