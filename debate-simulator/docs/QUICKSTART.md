# Socratic Debate Simulator - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Backend Dependencies

```bash
cd debate-simulator/backend
pip install -r requirements.txt
```

### Step 2: Start the Backend Server

```bash
# Option 1: Using the start script
python start_server.py

# Option 2: Direct uvicorn
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server will start at: **http://localhost:8000**

### Step 3: Test the Server

Open your browser and visit:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

### Step 4: Run the Demo

Open `frontend/demo.html` in your browser to test the debate simulator immediately!

---

## 📋 API Endpoints

### REST API

#### 1. Get Available Subjects
```bash
GET http://localhost:8000/api/subjects
```

**Response:**
```json
{
  "subjects": ["physics", "mathematics", "biology", "chemistry", "computer_science", "philosophy"],
  "count": 6
}
```

#### 2. Start New Debate
```bash
POST http://localhost:8000/api/debate/start
Content-Type: application/json

{
  "subject": "physics",
  "topic": "Newton's Laws of Motion",
  "difficulty": "medium",
  "context": ""
}
```

**Response:**
```json
{
  "success": true,
  "message": "Debate started successfully",
  "session_id": "uuid-here",
  "ai_response": "Let's explore **Newton's Laws of Motion**. What fundamental principle governs this concept?"
}
```

#### 3. Submit Argument
```bash
POST http://localhost:8000/api/debate/{session_id}/argument
Content-Type: application/json

{
  "argument": "Newton's first law states that an object at rest stays at rest unless acted upon by an external force."
}
```

**Response:**
```json
{
  "success": true,
  "ai_response": "Good start! Can you provide a real-world example that demonstrates this law?",
  "analysis": {
    "quality": "good",
    "score": 75,
    "strengths": ["Clear statement of the law"],
    "weaknesses": ["Lacks supporting evidence"],
    "suggestions": ["Support your claims with data or examples"]
  }
}
```

#### 4. Get Analytics
```bash
GET http://localhost:8000/api/debate/{session_id}/analytics
```

#### 5. End Debate
```bash
POST http://localhost:8000/api/debate/{session_id}/end
```

### WebSocket API

For real-time debate:

```javascript
// Connect
const ws = new WebSocket('ws://localhost:8000/api/debate/ws');

// Start debate
ws.send(JSON.stringify({
  type: 'start_debate',
  subject: 'physics',
  topic: 'Newton\'s Laws',
  difficulty: 'medium'
}));

// Submit argument
ws.send(JSON.stringify({
  type: 'submit_argument',
  argument: 'Your argument here...'
}));

// Receive messages
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data);
};
```

---

## 🎯 Frontend Integration

### React Component

Copy the frontend files to your React project:

```bash
cp frontend/DebateArena.jsx your-project/src/components/
cp frontend/debateStyles.css your-project/src/components/
```

Usage:

```jsx
import DebateArena from './components/DebateArena';

function App() {
  return (
    <DebateArena 
      apiUrl="http://localhost:8000"
      wsUrl="ws://localhost:8000"
      onDebateComplete={(analytics) => console.log(analytics)}
    />
  );
}
```

---

## 🔧 Configuration

### Environment Variables (.env)

```bash
# OpenAI API Key (optional)
OPENAI_API_KEY=your_key_here

# Server Settings
HOST=0.0.0.0
PORT=8000
DEBUG=true
```

### Without OpenAI API Key

The system works **without** an API key using rule-based responses! Perfect for hackathon demos.

To enable AI responses, add your OpenAI key to `.env`.

---

## 🎮 Demo Scenarios

### Physics Debate
```
Subject: physics
Topic: "Wave-Particle Duality"
Difficulty: medium

Student: "Light behaves as both a wave and a particle"
AI: "Interesting claim. What experimental evidence supports the wave nature of light?"
```

### Mathematics Debate
```
Subject: mathematics
Topic: "Pythagorean Theorem"
Difficulty: easy

Student: "In a right triangle, a² + b² = c²"
AI: "Correct statement. Can you prove why this relationship holds?"
```

### Biology Debate
```
Subject: biology
Topic: "Natural Selection"
Difficulty: hard

Student: "Organisms better adapted to their environment survive and reproduce"
AI: "What mechanism causes certain traits to become more common over generations?"
```

---

## 🏆 Winning Features

### 1. **Real-Time Argument Analysis**
- Quality scoring (0-100)
- Logical fallacy detection
- Strength/weakness identification
- Instant feedback

### 2. **Subject-Specific AI Personas**
- **Newton** (Physics): Demands experimental evidence
- **Euclid** (Math): Requires rigorous proofs
- **Darwin** (Biology): Thinks evolutionarily
- **Curie** (Chemistry): Focuses on mechanisms
- **Turing** (CS): Analyzes complexity
- **Socrates** (Philosophy): Asks fundamental questions

### 3. **Adaptive Difficulty**
- Adjusts to student's level
- Scaffolds learning progressively
- Challenges without overwhelming

### 4. **Voice Input Support**
- Hands-free debating
- Natural conversation flow
- Accessibility focused

---

## 🐛 Troubleshooting

### Server won't start
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# Use different port
python -m uvicorn main:app --port 8001
```

### WebSocket connection fails
- Ensure backend is running
- Check firewall settings
- Use `ws://` not `http://`

### No AI responses
- Add OpenAI API key to `.env`
- Or use rule-based mode (works without key)

---

## 📊 Example Analytics Output

```json
{
  "total_arguments": 8,
  "average_score": 72.5,
  "best_score": 89.0,
  "improvement_rate": 15.3,
  "quality_trend": "improving",
  "common_fallacies": {
    "hasty_generalization": 2
  },
  "turns_completed": 4
}
```

---

## 🎯 Hackathon Demo Script

**1. Introduction (30 seconds)**
> "Meet Newton, your AI physics debate partner. Unlike chatbots, Newton challenges your understanding through Socratic questioning."

**2. Live Demo (2 minutes)**
> - Select Physics → "Newton's Laws"
> - Student argues: "Objects in motion stay in motion"
> - AI counters: "What evidence supports this? How would you test it?"
> - Show real-time analysis scoring

**3. Highlight Features (30 seconds)**
> - Point out fallacy detection
> - Show adaptive difficulty
> - Display analytics dashboard

**4. Impact Statement (30 seconds)**
> "This isn't just another AI tutor. It's a critical thinking gym that makes students smarter through intellectual sparring."

---

## 📝 Next Steps

1. ✅ Test the demo.html file
2. ✅ Integrate with your existing frontend
3. ✅ Add OpenAI API key for better responses
4. ✅ Customize AI personas for your subjects
5. ✅ Deploy to production (Railway, Render, etc.)

Good luck with your hackathon! 🚀
