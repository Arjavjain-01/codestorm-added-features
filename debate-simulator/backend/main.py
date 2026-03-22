"""
Socratic Debate Simulator - FastAPI Server
Main entry point for the debate backend

Now includes:
- Concept-Doctor AI Tutor for personalized learning
- Adaptive Difficulty Engine
- Multi-Student Debate Mode
- Smart Note Upload with AI Context Extraction
- Voice Interaction Support
"""

import sys
import io

# Fix Windows console encoding for Unicode characters
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from fastapi import FastAPI, WebSocket, HTTPException, UploadFile, File, Form, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import os
import json
from dotenv import load_dotenv
import uvicorn
from datetime import datetime

# Use enhanced engine
from debate_engine_enhanced import DebateEngine, LLMClient
from ai_personas import get_available_subjects, Subject, get_persona
from scoring import ArgumentScorer

# Concept-Doctor AI Tutor
from concept_doctor_api import init_concept_doctor, router as concept_doctor_router

# New Features
from adaptive_difficulty import get_adaptive_engine
from multi_student_debate import get_multi_debate_engine, DebateMode, DebateRole
from smart_notes import get_note_processor

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Peer Debate Simulator",
    description="Advanced AI debate platform with adaptive difficulty, multi-student mode, voice interaction, and smart note integration",
    version="4.0.0-Hackathon"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize debate engine
llm_client = None
openai_api_key = os.getenv("OPENAI_API_KEY")

if openai_api_key and openai_api_key != "your_api_key_here":
    try:
        llm_client = LLMClient(api_key=openai_api_key, provider="openai")
        print("✓ LLM client initialized with OpenAI")
    except Exception as e:
        print(f"⚠ LLM init failed: {e}")

engine = DebateEngine(llm_client=llm_client)

print("⚠ Running without LLM - using enhanced rule-based responses")

# Initialize Concept-Doctor AI Tutor
concept_doctor_instance = None
if llm_client:
    try:
        concept_doctor_instance = init_concept_doctor(
            llm_client=llm_client,
            storage_path="./student_profiles"
        )
        print("✓ Concept-Doctor AI Tutor initialized")
    except Exception as e:
        print(f"⚠ Concept-Doctor init failed: {e}")
else:
    # Initialize without LLM (rule-based fallback)
    concept_doctor_instance = init_concept_doctor(
        llm_client=None,
        storage_path="./student_profiles"
    )
    print("⚠ Concept-Doctor running in rule-based mode")

# Initialize new features
adaptive_engine = get_adaptive_engine()
multi_debate_engine = get_multi_debate_engine()
note_processor = get_note_processor()

print("✓ Adaptive Difficulty Engine initialized")
print("✓ Multi-Student Debate Engine initialized")
print("✓ Smart Note Processor initialized")

# Include Concept-Doctor router
app.include_router(concept_doctor_router)


# Pydantic models
class StartDebateRequest(BaseModel):
    subject: str
    topic: str
    difficulty: str = "medium"
    context: Optional[str] = ""

class SubmitArgumentRequest(BaseModel):
    argument: str


# REST API Endpoints
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Socratic Debate Simulator",
        "version": "2.0.77"
    }


@app.get("/api/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "llm_connected": llm_client is not None,
        "concept_doctor_active": concept_doctor_instance is not None,
        "active_sessions": len(engine.sessions),
        "subjects_available": len(get_available_subjects())
    }


@app.get("/api/subjects")
async def get_subjects():
    """Get available debate subjects"""
    subjects = get_available_subjects()
    return {
        "subjects": subjects,
        "count": len(subjects)
    }


@app.get("/api/subjects/{subject_name}")
async def get_subject_details(subject_name: str):
    """Get details about a specific subject"""
    try:
        subject = Subject(subject_name.lower())
        persona = get_persona(subject)
        
        return {
            "subject": subject.value,
            "persona": {
                "name": persona.name,
                "description": persona.description,
                "argument_styles": persona.argument_styles
            }
        }
    except ValueError:
        raise HTTPException(status_code=404, detail="Subject not found")


@app.post("/api/debate/start")
async def start_debate(request: StartDebateRequest):
    """Start a new debate session"""
    try:
        session = engine.create_session(
            subject=request.subject,
            topic=request.topic,
            difficulty=request.difficulty,
            student_context=request.context
        )
        
        return {
            "success": True,
            "message": "Debate started successfully",
            "session_id": session.session_id,
            "ai_response": session.messages[0].content
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/debate/health")
async def debate_health():
    """Get comprehensive system health"""
    return {
        "status": "healthy",
        "version": "4.0.0-Hackathon",
        "features": {
            "debate_engine": len(engine.sessions),
            "adaptive_difficulty": len(adaptive_engine.student_profiles),
            "multi_debate": len(multi_debate_engine.sessions),
            "smart_notes": len(note_processor.stored_notes),
            "concept_doctor": concept_doctor_instance is not None
        },
        "llm_connected": llm_client is not None
    }


@app.get("/api/debate/{session_id}")
async def get_debate_status(session_id: str):
    """Get current debate session status"""
    session = engine.get_session(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": session.session_id,
        "subject": session.subject.value,
        "topic": session.topic,
        "state": session.state.value,
        "turn_count": session.turn_count,
        "max_turns": session.max_turns,
        "current_turn": session.current_turn.value
    }


@app.post("/api/debate/{session_id}/argument")
async def submit_argument(session_id: str, request: SubmitArgumentRequest):
    """Submit an argument to the debate"""
    try:
        response = await engine.submit_argument(
            session_id=session_id,
            argument=request.argument
        )
        
        if not response.success:
            raise HTTPException(status_code=400, detail=response.message)
        
        return {
            "success": True,
            "message": response.message,
            "ai_response": response.ai_response,
            "analysis": {
                "quality": response.analysis.quality.value,
                "score": response.analysis.score,
                "strengths": response.analysis.strengths,
                "weaknesses": response.analysis.weaknesses,
                "suggestions": response.suggestions
            } if response.analysis else None
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/debate/{session_id}/analytics")
async def get_analytics(session_id: str):
    """Get analytics for a debate session"""
    session = engine.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    analytics = engine.get_analytics(session_id)
    
    return {
        "session_id": session_id,
        "analytics": analytics
    }


@app.post("/api/debate/{session_id}/end")
async def end_debate(session_id: str):
    """End a debate session"""
    success = engine.end_session(session_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    
    analytics = engine.get_analytics(session_id)
    
    return {
        "success": True,
        "session_id": session_id,
        "analytics": analytics
    }


@app.post("/api/notes/upload")
async def upload_notes(
    file: UploadFile = File(...),
    student_id: Optional[str] = Form(None)
):
    """Upload study notes for AI context extraction"""
    try:
        content = await file.read()
        text_content = content.decode("utf-8")

        # Process notes with smart note processor
        analysis = note_processor.process_text(
            text=text_content,
            filename=file.filename,
            student_id=student_id
        )

        # Generate debate prompts from notes
        debate_prompts = note_processor.generate_debate_prompts(analysis.note_id)

        return {
            "success": True,
            "note_id": analysis.note_id,
            "summary": analysis.summary,
            "word_count": analysis.word_count,
            "subject_area": analysis.subject_area,
            "difficulty_level": analysis.difficulty_level,
            "key_concepts": [
                {"name": c.name, "definition": c.definition, "category": c.category}
                for c in analysis.key_concepts[:10]
            ],
            "debate_topics": analysis.potential_debate_topics[:5],
            "debate_prompts": debate_prompts
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")


@app.post("/api/multi-debate/create")
async def create_multi_debate(
    mode: str = Form(...),
    topic: str = Form(...),
    subject: str = Form(...),
    difficulty: str = Form("medium"),
    creator_name: str = Form("Student"),
    creator_id: Optional[str] = Form(None)
):
    """Create a multi-student debate session"""
    try:
        debate_mode = DebateMode(mode)
        
        session = multi_debate_engine.create_debate(
            mode=debate_mode,
            topic=topic,
            subject=subject,
            difficulty=difficulty,
            creator_id=creator_id,
            creator_name=creator_name
        )

        # Register with adaptive engine
        adaptive_engine.register_session(session.session_id, creator_id or "anonymous", difficulty)

        return {
            "success": True,
            "session_id": session.session_id,
            "mode": mode,
            "participants": [
                {"id": p.participant_id, "name": p.name, "role": p.role.value}
                for p in session.participants.values()
            ],
            "current_turn": session.current_turn
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/multi-debate/{session_id}/status")
async def get_multi_debate_status(session_id: str):
    """Get status of a multi-student debate"""
    status = multi_debate_engine.get_debate_status(session_id)
    
    if "error" in status:
        raise HTTPException(status_code=404, detail=status["error"])
    
    return status


@app.post("/api/multi-debate/{session_id}/submit")
async def submit_multi_debate_argument(
    session_id: str,
    participant_id: str = Form(...),
    argument: str = Form(...)
):
    """Submit argument to multi-student debate"""
    result = multi_debate_engine.submit_argument(
        session_id=session_id,
        participant_id=participant_id,
        argument=argument
    )

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))

    # Update adaptive difficulty
    if result.get("argument_score"):
        adaptive_engine.analyze_performance_and_adjust(
            session_id=session_id,
            argument_score=result["argument_score"],
            argument_quality="good" if result["argument_score"] > 70 else "fair",
            fallacies=[],
            evidence_used="because" in argument.lower() or "therefore" in argument.lower(),
            logical_coherence=min(result["argument_score"] / 100, 1.0)
        )

    return result


@app.get("/api/student/{student_id}/profile")
async def get_student_profile(student_id: str):
    """Get student's learning profile and performance summary"""
    profile = adaptive_engine.get_student_summary(student_id)
    return profile


@app.get("/api/notes/student/{student_id}")
async def get_student_notes(student_id: str):
    """Get all notes uploaded by a student"""
    notes = note_processor.get_notes_for_student(student_id)
    
    return {
        "notes": [
            {
                "note_id": n.note_id,
                "filename": n.filename,
                "upload_time": n.upload_time.isoformat(),
                "word_count": n.word_count,
                "subject_area": n.subject_area,
                "summary": n.summary
            }
            for n in notes
        ]
    }


# WebSocket endpoint for real-time debate
@app.websocket("/api/debate/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time debate communication"""
    try:
        await websocket.accept()
        
        # Send connection confirmation
        await websocket.send_json({
            "type": "connected",
            "message": "Connected to debate server"
        })
        
        while True:
            # Receive message
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON format"
                })
                continue
            
            msg_type = message.get("type")
            
            # Handle different message types
            if msg_type == "start_debate":
                # Start new debate session
                subject = message.get("subject", "philosophy")
                topic = message.get("topic", "")
                difficulty = message.get("difficulty", "medium")
                student_name = message.get("student_name", "Student")
                student_id = message.get("student_id")
                notes = message.get("notes")
                
                if not topic:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Topic is required"
                    })
                    continue
                
                # Process notes if provided
                context = ""
                if notes and notes.get("content"):
                    analysis = note_processor.process_text(
                        text=notes["content"],
                        filename=notes.get("filename", "notes.txt"),
                        student_id=student_id
                    )
                    context = note_processor.get_context_for_debate(student_id, subject)
                
                # Create debate session
                session = engine.create_session(
                    subject=subject,
                    topic=topic,
                    difficulty=difficulty,
                    student_context=context
                )
                
                # Register with adaptive engine
                adaptive_engine.register_session(session.session_id, student_id or "anonymous", difficulty)
                
                # Send debate started
                await websocket.send_json({
                    "type": "debate_started",
                    "session_id": session.session_id,
                    "subject": subject,
                    "topic": topic,
                    "difficulty": difficulty,
                    "opening_message": session.messages[0].content
                })
            
            elif msg_type == "submit_argument":
                argument = message.get("argument", "")
                session_id = message.get("session_id")
                
                if not session_id or not argument:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Session ID and argument required"
                    })
                    continue
                
                # Send thinking indicator
                await websocket.send_json({
                    "type": "ai_thinking",
                    "message": "Analyzing your argument..."
                })
                
                # Process argument
                response = await engine.submit_argument(
                    session_id=session_id,
                    argument=argument
                )
                
                if response.success:
                    # Get adaptive difficulty adjustment
                    adjustment, reason, config = adaptive_engine.analyze_performance_and_adjust(
                        session_id=session_id,
                        argument_score=response.analysis.score if response.analysis else 50,
                        argument_quality=response.analysis.quality.value if response.analysis else "fair",
                        fallacies=response.analysis.detected_fallacies if response.analysis else [],
                        evidence_used=response.analysis.evidence_used if response.analysis else False,
                        logical_coherence=response.analysis.logical_coherence if response.analysis else 0.5
                    )
                    
                    # Get personalized hints
                    hints = adaptive_engine.get_personalized_hints(session_id)
                    
                    result = {
                        "type": "argument_processed",
                        "ai_response": response.ai_response,
                        "analysis": {
                            "quality": response.analysis.quality.value if response.analysis else "fair",
                            "score": response.analysis.score if response.analysis else 50,
                            "strengths": response.analysis.strengths if response.analysis else [],
                            "weaknesses": response.analysis.weaknesses if response.analysis else [],
                            "suggestions": response.analysis.suggestions if response.analysis else [],
                            "evidence_used": response.analysis.evidence_used if response.analysis else False,
                            "logical_coherence": response.analysis.logical_coherence if response.analysis else 0.5,
                            "depth": response.analysis.depth_of_reasoning if response.analysis else 1
                        },
                        "debate_state": response.debate_state.value if response.debate_state else None
                    }
                    
                    # Add difficulty change notification
                    if adjustment.value != "maintain":
                        result["difficulty_change"] = {
                            "adjustment": adjustment.value,
                            "reason": reason,
                            "new_difficulty": config.level
                        }
                    
                    # Add hints
                    if hints:
                        result["hints"] = hints
                    
                    await websocket.send_json(result)
                else:
                    await websocket.send_json({
                        "type": "error",
                        "message": response.message
                    })
            
            elif msg_type == "request_help":
                # Provide help hints
                session_id = message.get("session_id")
                if session_id:
                    hints = adaptive_engine.get_personalized_hints(session_id)
                    await websocket.send_json({
                        "type": "help_provided",
                        "hints": hints
                    })
            
            elif msg_type == "end_debate":
                session_id = message.get("session_id")
                if session_id:
                    summary = adaptive_engine.end_session(session_id)
                    engine.end_session(session_id)
                    await websocket.send_json({
                        "type": "debate_ended",
                        "summary": summary
                    })
            
            elif msg_type == "ping":
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": str(datetime.now())
                })
    
    except WebSocketDisconnect:
        print("WebSocket client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except:
            pass


# Serve frontend
@app.get("/frontend/{path:path}")
async def serve_frontend(path: str):
    """Serve frontend files"""
    file_path = os.path.join(os.path.dirname(__file__), "..", "frontend", path)
    if os.path.exists(file_path):
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="File not found")


@app.get("/", response_class=HTMLResponse)
async def serve_main():
    """Serve main frontend - React Arena"""
    # Try to serve React app first
    react_index = os.path.join(os.path.dirname(__file__), "..", "frontend", "react-arena", "dist", "index.html")
    if os.path.exists(react_index):
        return FileResponse(react_index)
    
    # Fallback to game-arena.html
    game_arena = os.path.join(os.path.dirname(__file__), "..", "frontend", "game-arena.html")
    if os.path.exists(game_arena):
        return FileResponse(game_arena)

    return """
    <html>
        <head>
            <title>🎮 Debate Arena - React Experience</title>
            <style>
                body {
                    font-family: system-ui;
                    background: #0a0a1a;
                    color: #fff;
                    padding: 40px;
                    text-align: center;
                }
                h1 {
                    color: #00f5ff;
                    font-size: 3rem;
                    text-shadow: 0 0 30px #00f5ff;
                }
                .options { margin: 30px 0; }
                a {
                    color: #00f5ff;
                    text-decoration: none;
                    font-size: 1.2rem;
                    padding: 15px 30px;
                    display: inline-block;
                    margin: 10px;
                    border: 2px solid #00f5ff;
                    border-radius: 10px;
                    transition: all 0.3s;
                }
                a:hover {
                    background: #00f5ff;
                    color: #000;
                    box-shadow: 0 0 30px #00f5ff;
                }
                .info {
                    background: rgba(0, 245, 255, 0.1);
                    border: 2px solid #00f5ff;
                    border-radius: 15px;
                    padding: 20px;
                    margin: 20px auto;
                    max-width: 600px;
                }
            </style>
        </head>
        <body>
            <h1>🎮 DEBATE ARENA</h1>
            <div class="info">
                <p style="margin: 20px 0; font-size: 1.2rem;">The Ultimate AI Debate Experience</p>
                <p style="color: #ffd700;">🚀 Run the React dev server for the best experience!</p>
            </div>
            <div class="options">
                <a href="http://localhost:3000">🚀 Launch React Arena (Port 3000)</a><br><br>
                <a href="/frontend/game-arena.html">🎨 Classic Gamified UI</a><br><br>
                <a href="/docs">📖 API Docs</a>
            </div>
            <div style="margin-top: 40px; padding: 20px; background: rgba(255,255,255,0.05); border-radius: 15px;">
                <h2 style="color: #ff00ff;">To start the React UI:</h2>
                <code style="background: #000; padding: 10px 20px; display: inline-block; margin-top: 10px; border-radius: 8px;">
                    cd frontend/react-arena && npm run dev
                </code>
            </div>
        </body>
    </html>
    """


if __name__ == "__main__":
    import uvicorn

    print("\n" + "="*70)
    print("🎓 AI-POWERED PEER DEBATE SIMULATOR v4.0 - CODESTORM 2026")
    print("="*70)
    print("\n🚀 HACKATHON EDITION - Advanced Features:")
    print("  ✓ Adaptive Difficulty Engine")
    print("  ✓ Multi-Student Debate Mode")
    print("  ✓ Smart Note Upload with AI Context")
    print("  ✓ Voice Interaction Support")
    print("  ✓ Real-time Analytics Dashboard")
    print("  ✓ Concept-Doctor AI Tutor")
    print("\n📍 Server: http://127.0.0.1:8000")
    print("🎨 Frontend: http://127.0.0.1:8000/frontend/demo-ultimate.html")
    print("📖 API Docs: http://127.0.0.1:8000/docs")
    print(f"📚 Subjects: {', '.join(get_available_subjects())}")
    print("\n🔧 Quick Commands:")
    print("  - Test backend: curl http://localhost:8000/api/debate/health")
    print("  - Upload notes: POST /api/notes/upload")
    print("  - Create multi-debate: POST /api/multi-debate/create")
    print("  - Student profile: GET /api/student/{id}/profile")
    print("="*70 + "\n")

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info"
    )
