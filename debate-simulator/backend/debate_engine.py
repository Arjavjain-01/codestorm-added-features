"""
Core Debate Engine
Manages debate flow, AI responses, and adaptive difficulty
"""

from typing import Dict, List, Optional, AsyncGenerator
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import json

from ai_personas import Subject, get_persona, PersonaConfig
from scoring import ArgumentScorer, DebateTracker, ArgumentAnalysis


class DebateState(Enum):
    INITIALIZED = "initialized"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"


class DebateTurn(Enum):
    STUDENT = "student"
    AI = "ai"


@dataclass
class DebateMessage:
    role: str  # "student", "ai", "system"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict = field(default_factory=dict)


@dataclass
class DebateSession:
    session_id: str
    subject: Subject
    topic: str
    difficulty: str
    student_context: str  # Uploaded notes or initial query
    state: DebateState = DebateState.INITIALIZED
    messages: List[DebateMessage] = field(default_factory=list)
    current_turn: DebateTurn = DebateTurn.STUDENT
    turn_count: int = 0
    max_turns: int = 20
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)


@dataclass
class DebateResponse:
    success: bool
    message: str
    ai_response: Optional[str] = None
    analysis: Optional[ArgumentAnalysis] = None
    debate_state: Optional[DebateState] = None
    suggestions: List[str] = field(default_factory=list)


class DebateEngine:
    """
    Core debate engine that manages sessions and generates AI responses
    """
    
    def __init__(self, llm_client=None):
        self.sessions: Dict[str, DebateSession] = {}
        self.scorer = ArgumentScorer()
        self.llm_client = llm_client  # Will be set by FastAPI app
        self.trackers: Dict[str, DebateTracker] = {}
    
    def create_session(
        self,
        subject: str,
        topic: str,
        difficulty: str = "medium",
        student_context: str = ""
    ) -> DebateSession:
        """Create a new debate session"""
        
        session_id = str(uuid.uuid4())
        
        # Convert subject string to enum
        try:
            subject_enum = Subject(subject.lower())
        except ValueError:
            subject_enum = Subject.PHILOSOPHY  # Default
        
        session = DebateSession(
            session_id=session_id,
            subject=subject_enum,
            topic=topic,
            difficulty=difficulty,
            student_context=student_context
        )
        
        self.sessions[session_id] = session
        self.trackers[session_id] = DebateTracker()
        
        # Add opening message from AI
        persona = get_persona(subject_enum)
        opening = self._generate_opening(topic, persona, difficulty)
        
        session.messages.append(DebateMessage(
            role="system",
            content=opening,
            metadata={"type": "opening"}
        ))
        
        session.state = DebateState.IN_PROGRESS
        session.current_turn = DebateTurn.STUDENT
        
        return session
    
    def _generate_opening(
        self,
        topic: str,
        persona: PersonaConfig,
        difficulty: str
    ) -> str:
        """Generate opening debate prompt"""
        
        difficulty_modifiers = {
            "easy": "Let's start with the basics",
            "medium": "Let's explore this concept",
            "hard": "Let's dive deep into this",
            "expert": "Let's critically examine this"
        }
        
        opening = f"{difficulty_modifiers.get(difficulty, 'Let\'s explore')} **{topic}**.\n\n"
        
        # Generate a thought-provoking opening question
        opening_questions = {
            Subject.PHYSICS: [
                f"What fundamental principle governs {topic}?",
                f"How would you experimentally verify the key aspects of {topic}?",
                f"What would happen if we changed a core assumption about {topic}?"
            ],
            Subject.MATHEMATICS: [
                f"What is the precise definition of {topic}?",
                f"Can you prove the key property of {topic}?",
                f"What are the boundary conditions for {topic}?"
            ],
            Subject.BIOLOGY: [
                f"What evolutionary advantage does {topic} provide?",
                f"How does {topic} interact with other biological systems?",
                f"What evidence supports our understanding of {topic}?"
            ],
            Subject.CHEMISTRY: [
                f"What molecular mechanisms explain {topic}?",
                f"How do thermodynamics and kinetics apply to {topic}?",
                f"What practical applications stem from {topic}?"
            ],
            Subject.COMPUTER_SCIENCE: [
                f"What is the time/space complexity of approaches to {topic}?",
                f"What are the edge cases in implementing {topic}?",
                f"How does {topic} scale with increasing input?"
            ],
            Subject.PHILOSOPHY: [
                f"How would you define {topic}?",
                f"What are the ethical implications of {topic}?",
                f"What counterarguments exist to common views on {topic}?"
            ]
        }
        
        import random
        questions = opening_questions.get(
            persona.name,
            opening_questions[Subject.PHILOSOPHY]
        )
        
        opening += random.choice(questions)
        
        return opening
    
    async def submit_argument(
        self,
        session_id: str,
        argument: str
    ) -> DebateResponse:
        """Process student's argument and generate AI response"""
        
        if session_id not in self.sessions:
            return DebateResponse(
                success=False,
                message="Session not found"
            )
        
        session = self.sessions[session_id]
        
        if session.state != DebateState.IN_PROGRESS:
            return DebateResponse(
                success=False,
                message="Debate is not in progress"
            )
        
        if session.current_turn != DebateTurn.STUDENT:
            return DebateResponse(
                success=False,
                message="It's not your turn"
            )
        
        # Add student's argument to history
        session.messages.append(DebateMessage(
            role="student",
            content=argument,
            metadata={"turn": session.turn_count}
        ))
        
        # Analyze the argument
        analysis = self.scorer.analyze(argument, session.student_context)
        self.trackers[session_id].add_argument(analysis)
        
        # Generate AI counter-argument
        ai_response = await self._generate_ai_response(
            session=session,
            student_argument=argument,
            analysis=analysis
        )
        
        # Add AI response to history
        session.messages.append(DebateMessage(
            role="ai",
            content=ai_response,
            metadata={
                "turn": session.turn_count,
                "strategy": self._select_ai_strategy(analysis)
            }
        ))
        
        session.turn_count += 1
        session.current_turn = DebateTurn.STUDENT
        session.last_activity = datetime.now()
        
        # Check if debate should end
        if session.turn_count >= session.max_turns:
            session.state = DebateState.COMPLETED
        
        # Generate suggestions based on analysis
        suggestions = analysis.suggestions
        
        return DebateResponse(
            success=True,
            message="Argument processed",
            ai_response=ai_response,
            analysis=analysis,
            debate_state=session.state,
            suggestions=suggestions
        )
    
    async def _generate_ai_response(
        self,
        session: DebateSession,
        student_argument: str,
        analysis: ArgumentAnalysis
    ) -> str:
        """Generate AI's counter-argument using LLM"""
        
        persona = get_persona(session.subject)
        
        # Build context for LLM
        system_prompt = persona.system_prompt
        
        # Add difficulty adaptation
        difficulty_context = {
            "easy": "Keep explanations simple and use concrete examples.",
            "medium": "Provide moderate complexity with some technical details.",
            "hard": "Use advanced concepts and expect sophisticated reasoning.",
            "expert": "Engage at expert level with cutting-edge considerations."
        }
        
        system_prompt += f"\n\n{difficulty_context.get(session.difficulty, '')}"
        
        # Build conversation history for context
        recent_messages = session.messages[-4:]  # Last 2 exchanges
        
        conversation_history = "\n".join([
            f"{msg.role}: {msg.content}"
            for msg in recent_messages
        ])
        
        # Create prompt for LLM
        prompt = f"""
{system_prompt}

Current Topic: {session.topic}
Student's Last Argument: {student_argument}

Argument Analysis:
- Quality: {analysis.quality.value}
- Score: {analysis.score}/100
- Strengths: {', '.join(analysis.strengths) if analysis.strengths else 'None identified'}
- Weaknesses: {', '.join(analysis.weaknesses) if analysis.weaknesses else 'None identified'}
- Logical Coherence: {analysis.logical_coherence:.2f}
- Depth of Reasoning: {analysis.depth_of_reasoning}/5

Based on this analysis, generate a Socratic response that:
1. Acknowledges valid points
2. Challenges weak points with specific questions
3. Uses one of these strategies: {', '.join(persona.argument_styles)}
4. Adapts to the student's reasoning level

Keep your response concise (2-4 sentences) and end with a probing question.
"""
        
        # Call LLM (implement based on your provider)
        if self.llm_client:
            try:
                ai_response = await self.llm_client.generate(
                    system_prompt=system_prompt,
                    user_prompt=prompt,
                    max_tokens=300
                )
                return ai_response
            except Exception as e:
                # Fallback to rule-based response
                return self._generate_rule_based_response(session, student_argument, analysis)
        else:
            return self._generate_rule_based_response(session, student_argument, analysis)
    
    def _generate_rule_based_response(
        self,
        session: DebateSession,
        student_argument: str,
        analysis: ArgumentAnalysis
    ) -> str:
        """Generate response without LLM (fallback)"""
        
        persona = get_persona(session.subject)
        
        responses = []
        
        # Acknowledge strengths
        if analysis.strengths:
            responses.append(f"You make a good point about {analysis.strengths[0].lower()}.")
        
        # Challenge weaknesses
        if analysis.weaknesses:
            weakness = analysis.weaknesses[0]
            if "evidence" in weakness.lower():
                responses.append(
                    f"{persona.argument_styles[0]}: What evidence supports this claim? "
                    "Can you cite a specific experiment or observation?"
                )
            elif "fallacy" in weakness.lower():
                responses.append(
                    "I notice a potential logical issue. Can you rephrase your argument "
                    "to avoid this reasoning problem?"
                )
        
        # Ask probing question based on subject
        if not responses:
            probing_questions = {
                Subject.PHYSICS: "How would you test this experimentally?",
                Subject.MATHEMATICS: "Can you prove this rigorously?",
                Subject.BIOLOGY: "What evolutionary pressure led to this?",
                Subject.CHEMISTRY: "What's the molecular mechanism?",
                Subject.COMPUTER_SCIENCE: "What's the time complexity?",
                Subject.PHILOSOPHY: "How would you define that precisely?"
            }
            responses.append(probing_questions.get(session.subject, "Can you elaborate?"))
        
        return " ".join(responses)
    
    def _select_ai_strategy(self, analysis: ArgumentAnalysis) -> str:
        """Select AI argumentation strategy based on analysis"""
        
        if analysis.depth_of_reasoning <= 2:
            return "Request clarification"
        elif analysis.depth_of_reasoning <= 3:
            return "Challenge assumptions"
        elif analysis.evidence_used:
            return "Provide counter-evidence"
        else:
            return "Request evidence"
    
    def get_session(self, session_id: str) -> Optional[DebateSession]:
        """Get a debate session by ID"""
        return self.sessions.get(session_id)
    
    def get_analytics(self, session_id: str) -> Dict:
        """Get analytics for a debate session"""
        if session_id not in self.trackers:
            return {}
        
        return self.trackers[session_id].get_summary()
    
    def end_session(self, session_id: str) -> bool:
        """End a debate session"""
        if session_id not in self.sessions:
            return False
        
        session = self.sessions[session_id]
        session.state = DebateState.COMPLETED
        return True


# Simple LLM client interface (to be implemented with actual provider)
class LLMClient:
    """Interface for LLM provider (OpenAI, Anthropic, etc.)"""
    
    def __init__(self, api_key: str, provider: str = "openai"):
        self.api_key = api_key
        self.provider = provider
        
        if provider == "openai":
            try:
                from openai import AsyncOpenAI
                self.client = AsyncOpenAI(api_key=api_key)
            except ImportError:
                self.client = None
        # Add other providers as needed
    
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 300
    ) -> str:
        """Generate response using LLM"""
        
        if not self.client:
            raise Exception("LLM client not initialized")
        
        if self.provider == "openai":
            try:
                response = await self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    max_tokens=max_tokens,
                    temperature=0.7
                )
                return response.choices[0].message.content
            except Exception as e:
                # Fallback to rule-based on error
                print(f"LLM error: {e}")
                raise Exception("LLM generation failed")
        
        raise Exception(f"Unsupported provider: {self.provider}")
