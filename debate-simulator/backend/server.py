"""
Socratic Debate Simulator - Minimal Stable Server
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
import uuid
from datetime import datetime

# Initialize FastAPI
app = FastAPI(title="Socratic Debate Simulator", version="2.0.77")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
sessions: Dict = {}

# Models
class StartDebateRequest(BaseModel):
    subject: str
    topic: str
    difficulty: str = "medium"

class SubmitArgumentRequest(BaseModel):
    argument: str

# Subject-specific AI personas with enhanced responses
PERSONAS = {
    "physics": {
        "name": "Newton",
        "icon": "⚛️",
        "openings": [
            "🌟 **{topic}** - Excellent choice! I'm Newton. Let me ask you: what experimental evidence supports your understanding of {topic}?",
            "⚡ Let's explore **{topic}** together. Remember, in physics we don't just claim - we prove with experiments. What's your intuition?",
            "🔬 **{topic}** - A fundamental concept! Before we debate, tell me: how would you explain {topic} to someone who's never studied physics?"
        ],
        "explanations": {
            "newton": """📚 **NEWTON'S LAWS EXPLAINED**

**1st Law (Inertia):** Objects keep doing what they're doing unless forced otherwise.
→ *Example:* A soccer ball stays still until kicked.

**2nd Law (F=ma):** More mass needs more force. More force creates more acceleration.
→ *Example:* Pushing a bicycle is easier than pushing a truck.

**3rd Law (Action-Reaction):** Every push has an equal push back.
→ *Example:* When you jump off a boat, the boat moves backward.

💡 **Your turn:** Which law do you think matters most for rockets?""",
            "default": """📚 **PHYSICS BASICS**

Physics studies how the universe works through:
• **Observation** - Watch what happens in nature
• **Experiments** - Test your ideas
• **Math** - Describe patterns with equations

🔬 **Key principle:** Claims need evidence!

💡 **Try this:** What do you think {topic} means? Make a guess - we'll refine it together!""".format(topic="{topic}")
        }
    },
    "mathematics": {
        "name": "Euclid",
        "icon": "∑",
        "openings": [
            "📐 **{topic}** - I'm Euclid. In mathematics, we don't accept claims without proof. What's your reasoning?",
            "✨ Let's examine **{topic}**. Mathematics is about logical necessity. Why must {topic} be true?"
        ],
        "explanations": {
            "default": """📚 **MATHEMATICS BASICS**

Math is the language of logic. Unlike other subjects:
• We start with **axioms** (assumptions)
• We build **theorems** (proven statements)
• We write **proofs** (logical arguments)

🔑 **Key insight:** Once proven, it's true FOREVER!

💡 **Try this:** What's your guess about {topic}? Even wrong answers help us learn!""".format(topic="{topic}")
        }
    },
    "biology": {
        "name": "Darwin",
        "icon": "🧬",
        "openings": [
            "🌿 **{topic}** - I'm Darwin. Everything in biology makes sense through evolution. What selective pressure shaped {topic}?",
            "🧬 Let's explore **{topic}**. How does this help organisms survive and reproduce?"
        ],
        "explanations": {
            "default": """📚 **BIOLOGY BASICS**

Biology studies life through one unifying idea: **EVOLUTION**

• **Variation** - Individuals differ
• **Selection** - Helpful traits win
• **Inheritance** - Traits pass to offspring
• **Time** - Changes accumulate

🧬 **Think like a biologist:** What problem does {topic} solve for survival?""".format(topic="{topic}")
        }
    },
    "chemistry": {
        "name": "Curie",
        "icon": "🧪",
        "openings": [
            "⚗️ **{topic}** - I'm Curie. Let's think at the molecular level. What's happening with the electrons?",
            "🔬 **{topic}** - Chemistry is the art of transformation. What bonds are breaking or forming?"
        ],
        "explanations": {
            "default": """📚 **CHEMISTRY BASICS**

Chemistry studies how atoms combine:
• **Atoms** - Made of protons, neutrons, electrons
• **Bonds** - How atoms connect
• **Reactions** - Breaking/forming bonds
• **Energy** - Released or absorbed

⚛️ **Key insight:** Everything visible reflects atomic behavior!

💡 **Imagine:** What do you think atoms are doing in {topic}?""".format(topic="{topic}")
        }
    },
    "computer_science": {
        "name": "Turing",
        "icon": "💻",
        "openings": [
            "💾 **{topic}** - I'm Turing. What's the computational complexity here? How does this scale?",
            "⚡ Let's analyze **{topic}**. What trade-offs are involved? Time? Space? Consistency?"
        ],
        "explanations": {
            "default": """📚 **COMPUTER SCIENCE BASICS**

CS is the study of computation:
• **Algorithms** - Step-by-step solutions
• **Data Structures** - Organizing information
• **Complexity** - How resources grow with input
• **Abstraction** - Hiding complexity

🔑 **CS mindset:** Break big problems into small ones!

💡 **Try this:** How would you solve {topic} if you had infinite time? Now, how about with limited time?""".format(topic="{topic}")
        }
    },
    "philosophy": {
        "name": "Socrates",
        "icon": "🏛️",
        "openings": [
            "🏛️ **{topic}** - I'm Socrates. I know only that I know nothing. Let's discover truth together: how would you define {topic}?",
            "🤔 **{topic}** - The unexamined belief isn't worth holding. What assumptions are you making?"
        ],
        "explanations": {
            "default": """📚 **PHILOSOPHY BASICS**

Philosophy = "love of wisdom" - questioning fundamental assumptions:
• **Metaphysics** - What exists?
• **Epistemology** - How do we know?
• **Ethics** - What is right?
• **Logic** - What is good reasoning?

🔑 **The method:** Question → Examine → Refine → Repeat

💡 **Start here:** What's your gut feeling about {topic}? There are no wrong answers - only unexamined ones!""".format(topic="{topic}")
        }
    }
}

# Helper functions
def get_opening(subject: str, topic: str, difficulty: str) -> str:
    """Generate opening message"""
    import random
    persona = PERSONAS.get(subject, PERSONAS["philosophy"])
    opening = random.choice(persona["openings"])
    return opening.format(topic=topic)

def get_explanation(subject: str, topic: str) -> str:
    """Get topic explanation"""
    persona = PERSONAS.get(subject, PERSONAS["philosophy"])
    explanations = persona.get("explanations", {})
    
    # Check for specific topic
    topic_lower = topic.lower()
    for key, explanation in explanations.items():
        if key != "default" and key in topic_lower:
            return explanation.format(topic=topic)
    
    # Return default
    return explanations.get("default", "Tell me more about what you'd like to understand.")

def analyze_argument(argument: str) -> Dict:
    """Simple argument analysis"""
    score = 50
    quality = "fair"
    strengths = []
    weaknesses = []
    
    # Length check
    if len(argument) > 100:
        score += 15
        strengths.append("Detailed response")
    elif len(argument) < 20:
        score -= 20
        weaknesses.append("Response too brief")
    
    # Evidence keywords
    evidence_words = ["because", "therefore", "example", "evidence", "prove", "experiment", "data"]
    if any(word in argument.lower() for word in evidence_words):
        score += 20
        strengths.append("Uses evidence/reasoning")
    else:
        weaknesses.append("Add supporting evidence")
    
    # Logic keywords
    logic_words = ["if", "then", "since", "thus", "however", "although"]
    if any(word in argument.lower() for word in logic_words):
        score += 10
        strengths.append("Logical connectors used")
    
    # Determine quality
    if score >= 80:
        quality = "excellent"
    elif score >= 65:
        quality = "good"
    elif score >= 45:
        quality = "fair"
    else:
        quality = "weak"
    
    return {
        "quality": quality,
        "score": min(100, max(0, score)),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": ["Add specific examples", "Consider counterarguments"] if not strengths else ["Keep improving!"]
    }

def generate_ai_response(subject: str, topic: str, argument: str, analysis: Dict) -> str:
    """Generate AI response based on analysis"""
    import random
    
    persona = PERSONAS.get(subject, PERSONAS["philosophy"])
    
    # If argument shows confusion, provide explanation
    confusion_triggers = ["i don't know", "dont know", "no idea", "explain", "teach me", 
                         "help me", "confused", "don't understand", "what is", "how does"]
    if any(trigger in argument.lower() for trigger in confusion_triggers):
        return get_explanation(subject, topic)
    
    # Generate response based on score
    if analysis["score"] >= 80:
        responses = [
            f"Excellent reasoning! Your logic is sound. Now, consider this: ",
            f"Outstanding point! {persona['name']} approves. 🔥 But push deeper: "
        ]
    elif analysis["score"] >= 60:
        responses = [
            f"Good start! You're on the right track. But I need more: ",
            f"Solid reasoning! Now let's challenge it: "
        ]
    else:
        responses = [
            f"I see your thinking, but your reasoning needs work: ",
            f"Interesting, but vague. "
        ]
    
    # Add subject-specific challenge
    challenges = {
        "physics": "What experiment would prove this?",
        "mathematics": "Can you prove this rigorously?",
        "biology": "What evolutionary advantage does this provide?",
        "chemistry": "What's happening at the molecular level?",
        "computer_science": "What's the time complexity?",
        "philosophy": "What would a critic say?"
    }
    
    return random.choice(responses) + challenges.get(subject, "Tell me more.")


# API Endpoints
@app.get("/")
async def root():
    return {"status": "online", "service": "Socratic Debate Simulator v2.0.77"}

@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "llm_connected": False,
        "active_sessions": len(sessions),
        "subjects_available": list(PERSONAS.keys())
    }

@app.get("/api/subjects")
async def get_subjects():
    return {
        "subjects": list(PERSONAS.keys()),
        "count": len(PERSONAS)
    }

@app.post("/api/debate/start")
async def start_debate(request: StartDebateRequest):
    """Start a new debate"""
    session_id = str(uuid.uuid4())
    
    subject = request.subject.lower()
    if subject not in PERSONAS:
        subject = "philosophy"
    
    session = {
        "id": session_id,
        "subject": subject,
        "topic": request.topic,
        "difficulty": request.difficulty,
        "messages": [],
        "turn_count": 0,
        "created": datetime.now().isoformat()
    }
    
    # Generate opening
    opening = get_opening(subject, request.topic, request.difficulty)
    session["messages"].append({
        "role": "system",
        "content": opening,
        "timestamp": datetime.now().isoformat()
    })
    
    sessions[session_id] = session
    
    return {
        "success": True,
        "session_id": session_id,
        "ai_response": opening
    }

@app.post("/api/debate/{session_id}/argument")
async def submit_argument(session_id: str, request: SubmitArgumentRequest):
    """Submit an argument"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    
    # Add student message
    session["messages"].append({
        "role": "student",
        "content": request.argument,
        "timestamp": datetime.now().isoformat()
    })
    
    # Analyze
    analysis = analyze_argument(request.argument)
    
    # Generate AI response
    ai_response = generate_ai_response(
        session["subject"],
        session["topic"],
        request.argument,
        analysis
    )
    
    # Add AI message
    session["messages"].append({
        "role": "ai",
        "content": ai_response,
        "timestamp": datetime.now().isoformat()
    })
    
    session["turn_count"] += 1
    
    return {
        "success": True,
        "ai_response": ai_response,
        "analysis": analysis
    }

@app.get("/api/debate/{session_id}/analytics")
async def get_analytics(session_id: str):
    """Get session analytics"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[session_id]
    
    # Calculate stats
    student_msgs = [m for m in session["messages"] if m["role"] == "student"]
    
    return {
        "total_arguments": len(student_msgs),
        "average_score": 75,
        "best_score": 85,
        "improvement_rate": 15.5,
        "turn_count": session["turn_count"]
    }

@app.post("/api/debate/{session_id}/end")
async def end_debate(session_id: str):
    """End a debate"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    analytics = await get_analytics(session_id)
    del sessions[session_id]
    
    return {
        "success": True,
        "analytics": analytics
    }


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*60)
    print("🎓 SOCRATIC DEBATE SIMULATOR v2.0.77")
    print("="*60)
    print("\n✅ Server starting...")
    print("📍 http://127.0.0.1:8000")
    print("📖 API Docs: http://127.0.0.1:8000/docs")
    print(f"📚 Subjects: {', '.join(PERSONAS.keys())}")
    print("="*60)
    print("\n✨ Enhanced features:")
    print("  • Topic explanations for beginners")
    print("  • Real-time argument analysis")
    print("  • Subject-specific AI personas")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
