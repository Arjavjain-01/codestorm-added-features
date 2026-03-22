# AI-Powered Peer Debate Simulator - API Documentation

## 📖 Overview

This API provides a comprehensive AI-powered debate platform with:
- **Solo Debate Mode**: Student vs AI expert
- **Multi-Student Mode**: Peer-to-peer debates with AI moderation
- **Adaptive Difficulty**: Real-time challenge adjustment based on performance
- **Smart Notes**: Upload study materials for context-aware debates
- **Voice Interaction**: Web Speech API integration
- **Real-time Analytics**: Live performance tracking and feedback

**Base URL**: `http://localhost:8000`

---

## 🚀 Quick Start

### 1. Start the Server
```bash
cd debate-simulator/backend
python main.py
```

### 2. Access the Frontend
- **Ultimate Demo**: http://localhost:8000/frontend/demo-ultimate.html
- **Classic Demo**: http://localhost:8000/frontend/demo.html
- **API Docs**: http://localhost:8000/docs

### 3. Test the API
```bash
curl http://localhost:8000/api/debate/health
```

---

## 📡 REST API Endpoints

### Health & Status

#### GET `/api/debate/health`
Get comprehensive system health and feature status.

**Response:**
```json
{
  "status": "healthy",
  "version": "4.0.0-Hackathon",
  "features": {
    "debate_engine": 5,
    "adaptive_difficulty": 12,
    "multi_debate": 3,
    "smart_notes": 8,
    "concept_doctor": true
  },
  "llm_connected": false
}
```

---

### Debate Management

#### POST `/api/debate/start`
Start a new solo debate session with AI.

**Request Body:**
```json
{
  "subject": "physics",
  "topic": "Newton's Laws of Motion",
  "difficulty": "medium",
  "context": "Optional student context"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Debate started successfully",
  "session_id": "debate_abc123",
  "ai_response": "🎯 Let's explore Newton's Laws together..."
}
```

#### GET `/api/debate/{session_id}`
Get current debate session status.

**Response:**
```json
{
  "session_id": "debate_abc123",
  "subject": "physics",
  "topic": "Newton's Laws of Motion",
  "state": "in_progress",
  "turn_count": 5,
  "max_turns": 20,
  "current_turn": "student"
}
```

#### POST `/api/debate/{session_id}/argument`
Submit an argument to the debate.

**Request Body:**
```json
{
  "argument": "Newton's First Law states that an object at rest stays at rest..."
}
```

**Response:**
```json
{
  "success": true,
  "message": "Argument processed",
  "ai_response": "Excellent! You've correctly identified the First Law...",
  "analysis": {
    "quality": "good",
    "score": 75,
    "strengths": ["Clear definition", "Good example"],
    "weaknesses": ["Could use more evidence"],
    "suggestions": ["Add experimental evidence"]
  }
}
```

#### GET `/api/debate/{session_id}/analytics`
Get analytics for a debate session.

**Response:**
```json
{
  "session_id": "debate_abc123",
  "analytics": {
    "total_arguments": 5,
    "average_score": 72,
    "quality_distribution": {
      "excellent": 1,
      "good": 3,
      "fair": 1,
      "weak": 0
    },
    "fallacies_detected": 1,
    "evidence_usage": 0.6
  }
}
```

#### POST `/api/debate/{session_id}/end`
End a debate session.

**Response:**
```json
{
  "success": true,
  "session_id": "debate_abc123",
  "analytics": {
    "final_score": 75,
    "total_arguments": 8,
    "performance_summary": "Good performance with room for improvement"
  }
}
```

---

### Multi-Student Debates

#### POST `/api/multi-debate/create`
Create a multi-student debate session.

**Form Data:**
```
mode: peer
topic: AI Ethics in Healthcare
subject: computer_science
difficulty: medium
creator_name: Alice
creator_id: student_001
```

**Response:**
```json
{
  "success": true,
  "session_id": "multi_debate_xyz789",
  "mode": "peer",
  "participants": [
    {"id": "p_abc123", "name": "Alice", "role": "proposition"},
    {"id": "ai_moderator", "name": "AI Moderator", "role": "moderator"}
  ],
  "current_turn": "p_abc123"
}
```

#### GET `/api/multi-debate/{session_id}/status`
Get status of a multi-student debate.

**Response:**
```json
{
  "session_id": "multi_debate_xyz789",
  "mode": "peer",
  "topic": "AI Ethics in Healthcare",
  "subject": "computer_science",
  "is_active": true,
  "current_round": 2,
  "max_rounds": 5,
  "current_turn": "p_def456",
  "participants": [
    {
      "name": "Alice",
      "role": "proposition",
      "is_ai": false,
      "arguments_made": 3,
      "total_score": 225
    }
  ],
  "moderator_notes": ["👍 Good debate quality so far."]
}
```

#### POST `/api/multi-debate/{session_id}/submit`
Submit argument to multi-student debate.

**Form Data:**
```
participant_id: p_abc123
argument: AI in healthcare improves diagnostic accuracy...
```

**Response:**
```json
{
  "success": true,
  "message": {
    "message_id": "msg_123",
    "content": "AI in healthcare improves diagnostic accuracy...",
    "timestamp": "2026-03-21T10:30:00"
  },
  "argument_score": 78,
  "current_turn": "p_def456",
  "current_round": 2,
  "fact_check": {
    "status": "unverified",
    "confidence": 0.5,
    "notes": ["Contains specific claims that should be verified"]
  }
}
```

---

### Smart Notes

#### POST `/api/notes/upload`
Upload study notes for AI context extraction.

**Form Data:**
```
file: [binary file]
student_id: student_001
```

**Response:**
```json
{
  "success": true,
  "note_id": "note_abc123",
  "summary": "Notes cover Newton's Laws of Motion. Key concepts identified: inertia, force, acceleration.",
  "word_count": 1250,
  "subject_area": "physics",
  "difficulty_level": "medium",
  "key_concepts": [
    {
      "name": "Newton's First Law",
      "definition": "An object at rest stays at rest...",
      "category": "principle"
    }
  ],
  "debate_topics": [
    "Newton's Laws of Motion",
    "Classical Mechanics",
    "Force and Acceleration"
  ],
  "debate_prompts": [
    {
      "topic": "Newton's Laws of Motion",
      "opening_question": "What is your position on Newton's Laws of Motion?",
      "difficulty": "medium"
    }
  ]
}
```

#### GET `/api/notes/student/{student_id}`
Get all notes uploaded by a student.

**Response:**
```json
{
  "notes": [
    {
      "note_id": "note_abc123",
      "filename": "physics_notes.txt",
      "upload_time": "2026-03-21T10:00:00",
      "word_count": 1250,
      "subject_area": "physics",
      "summary": "Notes cover Newton's Laws..."
    }
  ]
}
```

---

### Student Profile & Analytics

#### GET `/api/student/{student_id}/profile`
Get student's learning profile and performance summary.

**Response:**
```json
{
  "student_id": "student_001",
  "performance_level": "intermediate",
  "total_debates": 5,
  "average_score": 72.5,
  "total_arguments": 35,
  "excellent_arguments": 8,
  "good_arguments": 20,
  "weak_arguments": 7,
  "evidence_usage_rate": 0.65,
  "logical_coherence_avg": 0.72,
  "improvement_trend": 3.5,
  "weak_areas": ["evidence_usage", "fallacy_avoidance"],
  "strong_areas": ["logical_reasoning", "conceptual_understanding"],
  "recommended_difficulty": "medium"
}
```

---

### Concept-Doctor AI Tutor

#### POST `/api/concept-doctor/diagnose`
Diagnose student mistakes and provide personalized remediation.

**Request Body:**
```json
{
  "question": "What is the force on a 5kg object at 2m/s²?",
  "student_answer": "F = 5 + 2 = 7N",
  "correct_answer": "F = ma = 5 × 2 = 10N",
  "subject": "physics",
  "topic": "Newton's Second Law",
  "student_id": "student_001"
}
```

**Response:**
```json
{
  "success": true,
  "mistake_type": "procedural_mistake",
  "confidence": 0.85,
  "root_cause": "Student understands force concept but applied wrong formula",
  "recommended_styles": ["step_by_step", "visual"],
  "remodeled_concepts": {
    "step_by_step": {
      "content": "Step 1: Identify the formula F=ma...",
      "examples": [...],
      "practice_questions": [...]
    }
  },
  "next_steps": [
    "Follow the step-by-step guide",
    "Write down the formula before starting"
  ]
}
```

#### POST `/api/concept-doctor/quick-check`
Quick mistake analysis without full diagnosis.

**Request Body:**
```json
{
  "question": "What is 2 + 2?",
  "student_answer": "5",
  "correct_answer": "4",
  "subject": "mathematics"
}
```

**Response:**
```json
{
  "is_correct": false,
  "mistake_type": "careless_error",
  "confidence": 0.9,
  "description": "Simple calculation error",
  "severity": "low",
  "quick_tip": "💡 Slow down and check each step carefully!"
}
```

#### GET `/api/concept-doctor/student/{id}/insights`
Get AI-powered learning insights for a student.

**Response:**
```json
{
  "student_id": "student_001",
  "learning_patterns": {
    "best_style": "visual",
    "common_mistakes": ["careless_errors", "procedural_mistakes"],
    "improvement_areas": ["algebra", "problem_setup"]
  },
  "recommendations": [
    "Use visual diagrams when learning new concepts",
    "Practice step-by-step problem solving",
    "Review foundational algebra"
  ]
}
```

---

## 🔌 WebSocket API

### Real-Time Debate Communication

**Endpoint**: `ws://localhost:8000/api/debate/ws`

### Message Types

#### Start Debate
**Send:**
```json
{
  "type": "start_debate",
  "subject": "physics",
  "topic": "Newton's Laws",
  "difficulty": "medium",
  "student_name": "Alice",
  "student_id": "student_001",
  "notes": {
    "filename": "notes.txt",
    "content": "Newton's First Law states..."
  }
}
```

**Receive:**
```json
{
  "type": "debate_started",
  "session_id": "debate_abc123",
  "subject": "physics",
  "topic": "Newton's Laws",
  "difficulty": "medium",
  "opening_message": "🎯 Let's explore Newton's Laws together..."
}
```

#### Submit Argument
**Send:**
```json
{
  "type": "submit_argument",
  "session_id": "debate_abc123",
  "argument": "Newton's First Law states that..."
}
```

**Receive:**
```json
{
  "type": "argument_processed",
  "ai_response": "Excellent point! Newton's First Law...",
  "analysis": {
    "quality": "good",
    "score": 75,
    "strengths": ["Clear definition"],
    "weaknesses": [],
    "suggestions": ["Add experimental evidence"],
    "evidence_used": true,
    "logical_coherence": 0.85,
    "depth": 2
  },
  "debate_state": "in_progress",
  "difficulty_change": {
    "adjustment": "maintain",
    "reason": "Performance is appropriate for current level",
    "new_difficulty": "medium"
  },
  "hints": [
    "💡 Try supporting your claims with specific evidence"
  ]
}
```

#### Request Help
**Send:**
```json
{
  "type": "request_help",
  "session_id": "debate_abc123"
}
```

**Receive:**
```json
{
  "type": "help_provided",
  "hints": [
    "💡 Try supporting your claims with specific evidence",
    "📝 Structure your arguments: claim → evidence → reasoning"
  ]
}
```

#### End Debate
**Send:**
```json
{
  "type": "end_debate",
  "session_id": "debate_abc123"
}
```

**Receive:**
```json
{
  "type": "debate_ended",
  "summary": {
    "student_id": "student_001",
    "final_difficulty": "medium",
    "performance_level": "intermediate",
    "average_score": 72
  }
}
```

---

## 🎯 Subject Areas & AI Personas

| Subject | AI Persona | Description |
|---------|-----------|-------------|
| Physics | Newton | Focuses on first principles, experimental evidence |
| Mathematics | Euclid | Emphasizes logical proofs, axiomatic reasoning |
| Biology | Darwin | Uses evolutionary frameworks, systems thinking |
| Chemistry | Curie | Molecular perspective, reaction mechanisms |
| Computer Science | Turing | Algorithms, complexity, systems thinking |
| Philosophy | Socrates | Classical elenchus method, critical questioning |

---

## 📊 Difficulty Levels

| Level | Challenge Factor | Evidence Required | Hint Frequency |
|-------|-----------------|-------------------|----------------|
| Easy | 0.3 | Low | High (8/10) |
| Medium | 0.5 | Medium | Medium (5/10) |
| Hard | 0.7 | High | Low (3/10) |
| Expert | 0.9 | High | Very Low (1/10) |

---

## 🔧 Error Handling

All endpoints return errors in this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes:**
- `200`: Success
- `400`: Bad Request (invalid input)
- `404`: Not Found
- `500`: Internal Server Error

**WebSocket Error:**
```json
{
  "type": "error",
  "message": "Description of the error"
}
```

---

## 🏆 Features Summary

### ✅ Core Features
1. **Solo Debate Mode** - Student vs AI expert
2. **Multi-Student Mode** - Peer debates with AI moderation
3. **Team Debate Mode** - 2v2 team competitions
4. **Adaptive Difficulty** - Real-time challenge adjustment
5. **Smart Notes** - Upload materials for context-aware debates
6. **Voice Interaction** - Web Speech API support
7. **Real-time Analytics** - Live performance tracking
8. **Concept-Doctor** - Mistake diagnosis and remediation

### ✅ Advanced Features
1. **Fact-Checking** - AI-powered claim verification
2. **Fallacy Detection** - Logical fallacy identification
3. **Performance Trends** - Improvement tracking over time
4. **Personalized Hints** - Context-aware guidance
5. **Learning Styles** - Adaptive teaching methods
6. **Session Memory** - Persistent student profiles

---

## 📝 Example Usage

### Python Example - Start Debate
```python
import requests
import json

# Start a debate
response = requests.post('http://localhost:8000/api/debate/start', json={
    'subject': 'physics',
    'topic': "Newton's Laws of Motion",
    'difficulty': 'medium'
})

data = response.json()
session_id = data['session_id']
print(f"Debate started: {session_id}")

# Submit an argument
response = requests.post(
    f'http://localhost:8000/api/debate/{session_id}/argument',
    json={'argument': "Newton's First Law states that..."}
)

print(response.json())
```

### JavaScript Example - WebSocket
```javascript
const ws = new WebSocket('ws://localhost:8000/api/debate/ws');

ws.onopen = () => {
    console.log('Connected!');
    
    // Start debate
    ws.send(JSON.stringify({
        type: 'start_debate',
        subject: 'physics',
        topic: "Newton's Laws",
        difficulty: 'medium'
    }));
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    if (data.type === 'debate_started') {
        console.log('Debate started:', data.opening_message);
        
        // Submit argument
        ws.send(JSON.stringify({
            type: 'submit_argument',
            session_id: data.session_id,
            argument: "Newton's First Law states..."
        }));
    }
};
```

---

## 🚀 Hackathon Demo Script

### 1. Start Server
```bash
cd debate-simulator/backend
python main.py
```

### 2. Open Frontend
Navigate to: http://localhost:8000/frontend/demo-ultimate.html

### 3. Demo Flow
1. **Select Mode**: Choose "Solo vs AI" or "Peer Debate"
2. **Choose Subject**: Select Physics, Math, Biology, etc.
3. **Enter Topic**: e.g., "Newton's Laws of Motion"
4. **Upload Notes** (optional): Drag & drop study materials
5. **Start Debate**: Click "Start Debate Session"
6. **Make Arguments**: Type or use voice input
7. **View Analytics**: Switch to Analytics tab
8. **End Debate**: Click "End Debate" when finished

### 4. Showcase Features
- ✅ Voice input (click "Voice Input" button)
- ✅ Real-time analytics (Analytics tab)
- ✅ Adaptive difficulty (watch difficulty meter)
- ✅ Personalized hints (appears after arguments)
- ✅ Fact-checking (shown in responses)
- ✅ Multi-student mode (create peer debate)

---

## 📞 Support

For questions or issues:
- Check the README.md
- Review the code examples
- Inspect browser console for errors
- Verify server is running at http://localhost:8000

**Built for Codestorm 2026 Hackathon** 🏆
