# Concept-Doctor AI Tutor 🩺📚

## Overview

**Concept-Doctor** is an AI-powered diagnostic system that identifies why students are stuck and re-explains concepts in personalized teaching styles. It's like having a personal tutor who understands exactly how you learn best.

## 🏆 Why This Wins Hackathons

### Unique Features
1. **Intelligent Error Reasoning** - Doesn't just detect wrong answers, classifies WHY the student was wrong
2. **Dynamic Concept Remodeling** - Re-explains the same concept in 6 different teaching styles
3. **Learning Style Memory** - Remembers which styles work best for each student over time
4. **Real-World Utility** - Actually helps students learn, not just grade them

### Competitive Advantage
| Feature | Most EdTech Apps | Concept-Doctor |
|---------|-----------------|----------------|
| Error Detection | ✓ Right/Wrong only | ✓ Type of mistake |
| Feedback | Generic hints | Personalized remediation |
| Teaching Style | One-size-fits-all | 6 adaptive styles |
| Memory | Session-only | Long-term profile |
| Adaptation | None | Learns student preferences |

## 🎯 Mistake Types Detected

| Type | Description | Example |
|------|-------------|---------|
| **Conceptual Flaw** | Doesn't understand core idea | Confuses velocity and acceleration |
| **Procedural Mistake** | Wrong steps, knows concept | Uses addition instead of multiplication |
| **Careless Error** | Simple slip | Sign error, arithmetic mistake |
| **Misconception** | Active wrong belief | "Heavier objects fall faster" |
| **Knowledge Gap** | Missing prerequisites | Doesn't know algebra for physics |
| **Incorrect Assumption** | Made wrong assumption | Assumes frictionless surface |

## 🎨 6 Teaching Styles

### 1. **Visual Mode** 📊
- Diagrams, flowcharts, visual representations
- Best for: Spatial learners, physics, chemistry

### 2. **Story Mode** 📖
- Narratives, analogies, real-world scenarios
- Best for: Abstract concepts, biology, philosophy

### 3. **Step-by-Step Mode** 📝
- Detailed sequential breakdowns
- Best for: Procedural mistakes, mathematics

### 4. **Exam Mode** 📋
- Formula sheets, exam-style questions
- Best for: Test preparation, quick review

### 5. **Conceptual Mode** 🧠
- First principles, deep understanding
- Best for: Misconceptions, theoretical subjects

### 6. **Practice Mode** ✏️
- Worked examples, guided practice
- Best for: Skill building, computer science

## 🚀 Quick Start

### Run the Examples
```bash
cd debate-simulator/backend
python concept_doctor_examples.py
```

### Start the Server
```bash
python main.py
```

### API Endpoints

#### 1. Full Diagnosis
```bash
curl -X POST http://localhost:8000/api/concept-doctor/diagnose \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the force on a 5kg object accelerating at 2m/s²?",
    "student_answer": "F = 5 + 2 = 7N",
    "correct_answer": "F = ma = 5 × 2 = 10N",
    "subject": "physics",
    "topic": "Newton's Second Law",
    "student_id": "student_001"
  }'
```

#### 2. Quick Check (Instant Feedback)
```bash
curl -X POST http://localhost:8000/api/concept-doctor/quick-check \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Derivative of x²?",
    "student_answer": "x",
    "correct_answer": "2x",
    "subject": "mathematics"
  }'
```

#### 3. Get Student Learning Profile
```bash
curl http://localhost:8000/api/concept-doctor/student/student_001/summary
```

#### 4. Get AI Learning Insights
```bash
curl http://localhost:8000/api/concept-doctor/student/student_001/insights
```

## 📁 Architecture

```
backend/
├── concept_doctor_models.py      # Data models (MistakeType, LearningStyle, etc.)
├── mistake_classifier.py         # AI error reasoning engine
├── concept_remodeler.py          # Teaching style generator
├── learning_style_profiler.py    # Student profile & memory
├── concept_doctor.py             # Main orchestrator
├── concept_doctor_api.py         # FastAPI endpoints
├── concept_doctor_examples.py    # Usage examples
└── main.py                       # Integrated server
```

## 🔄 Workflow

```
Student submits answer
        ↓
MistakeClassifier analyzes error
        ↓
LearningStyleProfiler recommends styles
        ↓
ConceptRemodeler generates explanations
        ↓
Diagnosis returned with remediation
        ↓
Student interacts with content
        ↓
Effectiveness recorded → Profile updated
```

## 💡 Example Response

```json
{
  "success": true,
  "diagnosis_id": "diag_abc123",
  "mistake_type": "procedural_mistake",
  "confidence": 0.85,
  "root_cause": "Student understands Newton's Second Law but applied wrong formula",
  "recommended_styles": ["step_by_step", "visual", "practice_based"],
  "remodeled_concepts": {
    "step_by_step": {
      "content": "Step 1: Identify known values (m=5kg, a=2m/s²)...",
      "examples": [...],
      "practice_questions": [...],
      "key_takeaways": ["F=ma is multiplication, not addition"]
    }
  },
  "next_steps": [
    "Follow the step-by-step guide carefully",
    "Write down the formula before starting"
  ]
}
```

## 🎓 Use Cases

### 1. Homework Help Platform
- Student stuck on problem → Get instant diagnosis
- Personalized explanation in their best learning style

### 2. Adaptive Learning App
- Track student's learning style over time
- Auto-adapt content delivery

### 3. Test Prep Platform
- Identify weak areas
- Generate exam-style practice

### 4. Teacher Dashboard
- See class-wide mistake patterns
- Target instruction effectively

## 🔧 Integration Guide

### Python Integration
```python
from concept_doctor import create_concept_doctor
from concept_doctor_models import Subject

# Initialize
doctor = create_concept_doctor(llm_client=None)

# Diagnose
diagnosis = doctor.diagnose(
    question="Solve: 2x + 5 = 15",
    student_answer="x = 10",
    correct_answer="x = 5",
    subject=Subject.MATHEMATICS,
    topic="Linear Equations",
    student_id="student_001"
)

# Record effectiveness
doctor.record_effectiveness(
    student_id="student_001",
    diagnosis=diagnosis,
    effectiveness_score=0.8,
    style_used=LearningStyle.STEP_BY_STEP
)
```

### Frontend Integration (React Example)
```jsx
async function getHelp(question, studentAnswer, correctAnswer) {
  const response = await fetch('/api/concept-doctor/diagnose', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question,
      student_answer: studentAnswer,
      correct_answer: correctAnswer,
      subject: 'mathematics',
      topic: 'Algebra'
    })
  });
  
  const diagnosis = await response.json();
  
  // Show student their personalized explanation
  return diagnosis.remodeled_concepts[diagnosis.recommended_styles[0]];
}
```

## 📊 Profile Storage

Student profiles are stored in `./student_profiles/` as JSON files:

```json
{
  "student_id": "stu_abc123",
  "preferred_style": "visual",
  "total_diagnoses": 15,
  "improvement_rate": 0.78,
  "style_preferences": {
    "visual": {
      "effectiveness_score": 0.85,
      "usage_count": 8
    }
  },
  "recurring_mistakes": {
    "procedural_mistake": 5,
    "careless_error": 3
  }
}
```

## 🎯 Hackathon Demo Script

### Demo Flow (3 minutes)
1. **Show Problem** (30s)
   - Display a physics question
   - Show student's wrong answer

2. **Run Diagnosis** (30s)
   - Call the API live
   - Show mistake classification

3. **Show Personalization** (1 min)
   - Display multiple teaching styles
   - Show how it adapts to student

4. **Show Learning Memory** (1 min)
   - Show student profile
   - Demonstrate style recommendations
   - Show improvement tracking

### Key Talking Points
- "Unlike apps that just say 'wrong', we diagnose WHY"
- "We don't repeat the same explanation - we adapt"
- "The system learns each student's preferences over time"
- "This is real AI-powered personalized education"

## 🚀 Future Enhancements

1. **LLM Fine-Tuning** - Train on labeled student mistakes
2. **Multimodal Output** - Generate actual diagrams, not just descriptions
3. **Voice Integration** - Explain concepts verbally
4. **Collaborative Learning** - Group students by mistake patterns
5. **Curriculum Mapping** - Auto-suggest learning paths

## 📈 Metrics That Matter

| Metric | Target | Why |
|--------|--------|-----|
| Diagnosis Accuracy | >85% | Correct mistake classification |
| Style Effectiveness | >0.7 | Student improvement after using style |
| Engagement Time | 5+ min | Students actually read explanations |
| Return Rate | >60% | Students come back |

## 🏅 Why Judges Will Love This

1. **Pedagogically Sound** - Based on educational research
2. **Technically Impressive** - Multi-component AI system
3. **Visually Demoable** - Clear before/after
4. **Scalable** - Works for any subject
5. **Real Impact** - Actually helps students learn
6. **Complete Product** - Backend + API + Examples ready

## 📄 License

MIT License - Built for Codestorm 2026 Hackathon
