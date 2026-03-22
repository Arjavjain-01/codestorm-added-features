# AI-Powered Socratic Debate Simulator + Concept-Doctor 🎓🩺

## 🎯 Overview

A comprehensive AI learning platform combining:
1. **Socratic Debate Simulator** - Real-time intellectual sparring with AI
2. **Concept-Doctor AI Tutor** - Diagnoses mistakes and personalizes teaching styles

## 🚀 Unique Features

### 🎭 Socratic Debate Simulator

#### 1. **Adaptive Socratic Questioning**
- AI adjusts difficulty based on student's reasoning level
- Generates counterarguments from multiple perspectives
- Provides cited sources for claims

#### 2. **Multi-Modal Interaction**
- Text-based debate (default)
- Voice interaction (Web Speech API)
- Upload notes/documents for context-aware debates

#### 3. **Subject-Specific Personas**
- **Physics**: "Newton" - focuses on first principles, experimental evidence
- **Mathematics**: "Euclid" - emphasizes logical proofs, axiomatic reasoning
- **Biology**: "Darwin" - uses evolutionary frameworks, systems thinking
- **Chemistry**: "Curie" - molecular perspective, reaction mechanisms
- **Computer Science**: "Turing" - algorithms, complexity, systems thinking
- **Philosophy**: "Socrates" - classical elenchus method

#### 4. **Debate Analytics Dashboard**
- Logical fallacy detection
- Argument strength scoring
- Concept mastery tracking
- Improvement suggestions

### 🩺 Concept-Doctor AI Tutor (NEW!)

#### 1. **Intelligent Error Reasoning**
When a student answers wrong, the AI doesn't just detect the right answer—it classifies the TYPE of mistake:
- **Conceptual Flaw** - Doesn't understand the core idea
- **Procedural Mistake** - Wrong steps but understands concept
- **Careless Error** - Simple slip, calculation error
- **Misconception** - Active wrong belief
- **Knowledge Gap** - Missing prerequisite knowledge
- **Incorrect Assumption** - Made wrong assumption

#### 2. **Dynamic Concept Remodeling**
Based on the mistake type, the AI re-generates the same concept in **6 different teaching styles**:
- **Visual Mode** 📊 - Diagrams, flowcharts, visual representations
- **Story Mode** 📖 - Narratives, analogies, real-world scenarios
- **Step-by-Step Mode** 📝 - Detailed sequential breakdowns
- **Exam Mode** 📋 - Formula sheets, exam-style questions
- **Conceptual Mode** 🧠 - First principles, deep understanding
- **Practice Mode** ✏️ - Worked examples, guided practice

#### 3. **Session Memory + Learning Style Profile**
- System remembers which mode the student learns best in
- Next time the student opens a new topic, AI auto-triggers best-fit mode
- Tracks improvement rate and recurring mistake patterns

## 📁 Project Structure

```
debate-simulator/
├── backend/
│   ├── main.py                        # FastAPI server (integrated)
│   ├── debate_engine.py               # Core debate logic
│   ├── debate_engine_enhanced.py      # Enhanced debate with LLM
│   ├── ai_personas.py                 # Subject-specific AI personalities
│   ├── scoring.py                     # Argument evaluation
│   │
│   ├── concept_doctor.py              # 🩺 Concept-Doctor orchestrator
│   ├── concept_doctor_models.py       # 🩺 Data models
│   ├── mistake_classifier.py          # 🩺 Error reasoning engine
│   ├── concept_remodeler.py           # 🩺 Teaching style generator
│   ├── learning_style_profiler.py     # 🩺 Student profile memory
│   ├── concept_doctor_api.py          # 🩺 FastAPI endpoints
│   ├── concept_doctor_examples.py     # 🩺 Usage examples
│   └── test_concept_doctor.py         # 🩺 Unit tests
│
├── frontend/
│   ├── DebateArena.jsx                # Main React component
│   ├── VoiceInput.jsx                 # Voice interaction component
│   ├── DebateAnalytics.jsx            # Analytics dashboard
│   └── debateStyles.css               # Styling
│
└── docs/
    ├── API.md                         # API documentation
    └── CONCEPT_DOCTOR.md              # 🩺 Concept-Doctor guide
```

## 🔧 Quick Start

### Backend Setup
```bash
cd debate-simulator/backend
pip install -r requirements.txt
python main.py
```

Server starts at: `http://127.0.0.1:8000`

### Test Concept-Doctor
```bash
python concept_doctor_examples.py
```

### Run Tests
```bash
pytest test_concept_doctor.py -v
```

## 🎮 How It Works

### Debate Flow
1. **Student selects subject** (Physics/Math/Bio/etc.)
2. **Uploads notes** or enters a topic
3. **AI generates debate prompt** based on the concept
4. **Real-time exchange**: Student argues → AI counters with evidence
5. **Adaptive difficulty**: AI adjusts based on student's performance
6. **Post-debate analytics**: Detailed feedback on reasoning quality

### Concept-Doctor Flow
1. **Student submits answer** to a question
2. **MistakeClassifier analyzes** the error type
3. **LearningStyleProfiler recommends** best teaching styles
4. **ConceptRemodeler generates** explanations in multiple styles
5. **Diagnosis returned** with personalized remediation
6. **Profile updated** based on effectiveness

## 🏆 Hackathon Winning Points

### Debate Simulator
- ✅ **Pedagogically Sound**: Based on Socratic method & active learning
- ✅ **Unique**: No existing platform offers subject-specific AI debate
- ✅ **Scalable**: Works for any subject with proper persona tuning
- ✅ **Real-World Value**: Critical thinking skill development
- ✅ **Demo-Friendly**: Visually engaging, interactive, impressive live

### Concept-Doctor (SUPER UNIQUE!)
- ✅ **Intelligent Diagnosis**: Goes beyond right/wrong to diagnose WHY
- ✅ **Adaptive Teaching**: 6 different styles, not one-size-fits-all
- ✅ **Learning Memory**: Remembers student preferences over time
- ✅ **Research-Backed**: Based on learning style theory & error analysis
- ✅ **Real Impact**: Actually helps students learn, not just grade
- ✅ **Demo Magic**: Clear before/after, impressive AI personalization

## 📊 API Endpoints

### Debate Simulator
- `POST /api/debate/start` - Initialize debate session
- `WS /api/debate/{session_id}` - Real-time WebSocket connection
- `POST /api/debate/{session_id}/argument` - Submit argument
- `GET /api/debate/{session_id}/analytics` - Get performance metrics
- `POST /api/notes/upload` - Upload study materials for context

### Concept-Doctor 🩺
- `POST /api/concept-doctor/diagnose` - Full mistake diagnosis
- `POST /api/concept-doctor/quick-check` - Instant feedback
- `GET /api/concept-doctor/student/{id}/summary` - Learning profile
- `GET /api/concept-doctor/student/{id}/insights` - AI insights
- `POST /api/concept-doctor/record-effectiveness` - Track improvement
- `GET /api/concept-doctor/styles` - Available teaching styles
- `GET /api/concept-doctor/mistake-types` - Mistake type reference

## 🎯 Example API Usage

### Concept-Doctor Diagnosis
```bash
curl -X POST http://localhost:8000/api/concept-doctor/diagnose \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the force on a 5kg object at 2m/s²?",
    "student_answer": "F = 5 + 2 = 7N",
    "correct_answer": "F = ma = 5 × 2 = 10N",
    "subject": "physics",
    "topic": "Newton'\''s Second Law",
    "student_id": "student_001"
  }'
```

### Response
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

## 📈 Competitive Advantage

| Feature | Other EdTech | Our Platform |
|---------|-------------|--------------|
| Error Detection | Right/Wrong only | 6 mistake types |
| Feedback | Generic hints | Personalized remediation |
| Teaching Style | One-size-fits-all | 6 adaptive styles |
| Memory | Session-only | Long-term profile |
| Adaptation | None | Learns preferences |
| Subjects | Limited | Any subject |

## 🎯 3-Day Development Plan

### Day 1: Core Backend
- ✅ FastAPI server setup
- ✅ Debate engine with GPT integration
- ✅ Basic WebSocket communication
- ✅ Concept-Doctor models & classifier

### Day 2: Frontend & Voice
- ✅ React debate interface
- ✅ Voice input/output
- ✅ Real-time message display
- ✅ Concept-Doctor API endpoints

### Day 3: Polish & Analytics
- ✅ Scoring system
- ✅ Analytics dashboard
- ✅ Learning style profiler
- ✅ Testing & demo preparation

## 🚀 Future Enhancements

1. **LLM Fine-Tuning** - Train on labeled student mistakes
2. **Multimodal Output** - Generate actual diagrams
3. **Voice Integration** - Explain concepts verbally
4. **Collaborative Learning** - Group students by mistake patterns
5. **Curriculum Mapping** - Auto-suggest learning paths
6. **Mobile App** - iOS/Android integration

## 📄 License

MIT License - Built for Codestorm 2026 Hackathon

## 👥 Team

This project combines:
- **Debate Simulator** - Original team implementation
- **Concept-Doctor** - New AI-powered personalized learning feature

---

**🏅 This is a hackathon-winning combination: proven debate simulator + groundbreaking Concept-Doctor AI tutor!**
