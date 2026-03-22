"""
Multi-Student Debate Mode - Enables peer-to-peer debates with AI moderation
Multiple students can debate each other while AI provides guidance, fact-checking, and scoring
"""

from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import random


class DebateMode(Enum):
    SOLO = "solo"  # Student vs AI
    PEER = "peer"  # Student vs Student (AI moderates)
    TEAM = "team"  # Team vs Team (AI moderates)
    FREEFORM = "freeform"  # Open discussion (AI facilitates)


class DebateRole(Enum):
    PROPOSITION = "proposition"  # Arguing FOR the motion
    OPPOSITION = "opposition"  # Arguing AGAINST the motion
    MODERATOR = "moderator"  # AI moderator
    OBSERVER = "observer"  # Watching the debate


@dataclass
class DebateParticipant:
    """A participant in a multi-student debate"""
    participant_id: str
    name: str
    role: DebateRole
    is_ai: bool = False
    student_id: Optional[str] = None
    joined_at: datetime = field(default_factory=datetime.now)
    arguments_made: int = 0
    total_score: float = 0.0


@dataclass
class DebateMessage:
    """A message in a multi-student debate"""
    message_id: str
    session_id: str
    participant_id: str
    content: str
    timestamp: datetime
    role: DebateRole
    is_ai_generated: bool = False
    moderation_notes: Optional[str] = None
    fact_check_result: Optional[Dict] = None


@dataclass
class MultiStudentDebateSession:
    """Session for multi-student debate"""
    session_id: str
    mode: DebateMode
    topic: str
    subject: str
    difficulty: str
    created_at: datetime = field(default_factory=datetime.now)
    participants: Dict[str, DebateParticipant] = field(default_factory=dict)
    messages: List[DebateMessage] = field(default_factory=list)
    current_turn: str = ""  # participant_id
    turn_order: List[str] = field(default_factory=list)
    current_round: int = 1
    max_rounds: int = 5
    is_active: bool = True
    ai_moderator_notes: List[str] = field(default_factory=list)
    fact_checks: Dict[str, Dict] = field(default_factory=dict)


class MultiStudentDebateEngine:
    """
    Engine for managing multi-student debates with AI moderation.
    
    Features:
    - Peer-to-peer debates
    - Team debates
    - AI moderation and fact-checking
    - Turn management
    - Real-time scoring
    - Debate flow control
    """
    
    def __init__(self, llm_client=None):
        self.sessions: Dict[str, MultiStudentDebateSession] = {}
        self.llm_client = llm_client
        self.fact_check_cache: Dict[str, bool] = {}
    
    def create_debate(
        self,
        mode: DebateMode,
        topic: str,
        subject: str,
        difficulty: str = "medium",
        creator_id: Optional[str] = None,
        creator_name: str = "Student"
    ) -> MultiStudentDebateSession:
        """
        Create a new multi-student debate session.
        
        Args:
            mode: Type of debate (solo, peer, team, freeform)
            topic: Debate topic/motion
            subject: Academic subject
            difficulty: Difficulty level
            creator_id: ID of the debate creator
            creator_name: Name of the creator
            
        Returns:
            Created debate session
        """
        session_id = f"debate_{uuid.uuid4().hex[:8]}"
        
        session = MultiStudentDebateSession(
            session_id=session_id,
            mode=mode,
            topic=topic,
            subject=subject,
            difficulty=difficulty
        )
        
        # Add creator as first participant
        creator_role = DebateRole.PROPOSITION if mode != DebateMode.SOLO else DebateRole.PROPOSITION
        
        creator = DebateParticipant(
            participant_id=f"p_{uuid.uuid4().hex[:6]}",
            name=creator_name,
            role=creator_role,
            student_id=creator_id
        )
        
        session.participants[creator.participant_id] = creator
        session.turn_order.append(creator.participant_id)
        session.current_turn = creator.participant_id
        
        # Add AI moderator
        if mode != DebateMode.SOLO:
            ai_mod = DebateParticipant(
                participant_id="ai_moderator",
                name="AI Moderator",
                role=DebateRole.MODERATOR,
                is_ai=True
            )
            session.participants["ai_moderator"] = ai_mod
        
        # For solo mode, add AI opponent
        if mode == DebateMode.SOLO:
            ai_opponent = DebateParticipant(
                participant_id="ai_opponent",
                name=self._get_ai_persona_name(subject),
                role=DebateRole.OPPOSITION,
                is_ai=True
            )
            session.participants["ai_opponent"] = ai_opponent
            session.turn_order.append("ai_opponent")
        
        self.sessions[session_id] = session
        
        return session
    
    def join_debate(
        self,
        session_id: str,
        name: str,
        role: DebateRole,
        student_id: Optional[str] = None
    ) -> Optional[DebateParticipant]:
        """
        Add a participant to an existing debate.
        
        Args:
            session_id: Debate session ID
            name: Participant name
            role: Their role in the debate
            student_id: Optional student ID
            
        Returns:
            Created participant or None if failed
        """
        if session_id not in self.sessions:
            return None
        
        session = self.sessions[session_id]
        
        if not session.is_active:
            return None
        
        # Create participant
        participant_id = f"p_{uuid.uuid4().hex[:6]}"
        participant = DebateParticipant(
            participant_id=participant_id,
            name=name,
            role=role,
            student_id=student_id
        )
        
        session.participants[participant_id] = participant
        session.turn_order.append(participant_id)
        
        return participant
    
    def submit_argument(
        self,
        session_id: str,
        participant_id: str,
        argument: str
    ) -> Dict:
        """
        Submit an argument to the debate.
        
        Args:
            session_id: Debate session ID
            participant_id: ID of participant submitting
            argument: The argument text
            
        Returns:
            Result with message, scoring, and next turn info
        """
        if session_id not in self.sessions:
            return {"success": False, "error": "Session not found"}
        
        session = self.sessions[session_id]
        
        if not session.is_active:
            return {"success": False, "error": "Debate is not active"}
        
        if participant_id not in session.participants:
            return {"success": False, "error": "Participant not found"}
        
        participant = session.participants[participant_id]
        
        # Check if it's their turn
        if session.current_turn != participant_id and not participant.is_ai:
            return {"success": False, "error": "Not your turn"}
        
        # Create message
        message = DebateMessage(
            message_id=f"msg_{uuid.uuid4().hex[:6]}",
            session_id=session_id,
            participant_id=participant_id,
            content=argument,
            timestamp=datetime.now(),
            role=participant.role
        )
        
        # Perform fact-checking (if AI available)
        if self.llm_client and not participant.is_ai:
            fact_check = self._fact_check_claim(argument, session.subject)
            message.fact_check_result = fact_check
            session.fact_checks[message.message_id] = fact_check
        
        # Add moderation notes
        if session.mode != DebateMode.SOLO:
            moderation = self._generate_moderation_notes(argument, participant.role)
            message.moderation_notes = moderation
        
        session.messages.append(message)
        participant.arguments_made += 1
        
        # Calculate score for this argument
        argument_score = self._score_argument(argument, participant.role, session)
        participant.total_score += argument_score
        
        # Advance turn
        self._advance_turn(session)
        
        # Generate AI response if needed
        ai_response = None
        if session.mode == DebateMode.SOLO and participant_id != "ai_opponent":
            ai_response = self._generate_ai_opponent_response(session, argument)
            if ai_response:
                ai_message = DebateMessage(
                    message_id=f"msg_{uuid.uuid4().hex[:6]}",
                    session_id=session_id,
                    participant_id="ai_opponent",
                    content=ai_response["content"],
                    timestamp=datetime.now(),
                    role=DebateRole.OPPOSITION,
                    is_ai_generated=True
                )
                session.messages.append(ai_message)
                session.participants["ai_opponent"].arguments_made += 1
                self._advance_turn(session)
        
        # Generate moderator commentary periodically
        moderator_note = None
        if len(session.messages) % 5 == 0 and "ai_moderator" in session.participants:
            moderator_note = self._generate_moderator_commentary(session)
            session.ai_moderator_notes.append(moderator_note)
        
        return {
            "success": True,
            "message": message,
            "argument_score": argument_score,
            "current_turn": session.current_turn,
            "current_round": session.current_round,
            "ai_response": ai_response,
            "moderator_note": moderator_note,
            "fact_check": message.fact_check_result
        }
    
    def _advance_turn(self, session: MultiStudentDebateSession):
        """Advance to the next turn"""
        if not session.turn_order:
            return
        
        current_idx = session.turn_order.index(session.current_turn) if session.current_turn in session.turn_order else -1
        next_idx = (current_idx + 1) % len(session.turn_order)
        session.current_turn = session.turn_order[next_idx]
        
        # Check if round is complete
        if next_idx == 0:
            session.current_round += 1
            
            # Check if debate should end
            if session.current_round > session.max_rounds:
                session.is_active = False
    
    def _score_argument(
        self,
        argument: str,
        role: DebateRole,
        session: MultiStudentDebateSession
    ) -> float:
        """Score an argument on a scale of 0-100"""
        score = 50.0  # Base score
        
        # Length bonus (encourages detailed arguments)
        word_count = len(argument.split())
        if word_count > 50:
            score += 15
        elif word_count > 25:
            score += 10
        elif word_count > 10:
            score += 5
        
        # Evidence bonus
        evidence_keywords = ["because", "therefore", "evidence", "study", "research", 
                           "example", "data", "proves", "shows", "demonstrates"]
        evidence_count = sum(1 for kw in evidence_keywords if kw in argument.lower())
        score += min(evidence_count * 5, 20)
        
        # Logic indicators
        logic_keywords = ["first", "second", "third", "finally", "thus", "hence",
                         "consequently", "accordingly", "moreover", "furthermore"]
        logic_count = sum(1 for kw in logic_keywords if kw in argument.lower())
        score += min(logic_count * 3, 15)
        
        # Relevance to topic
        topic_words = set(session.topic.lower().split())
        argument_words = set(argument.lower().split())
        overlap = len(topic_words & argument_words)
        score += min(overlap * 2, 10)
        
        return min(score, 100)
    
    def _fact_check_claim(self, claim: str, subject: str) -> Dict:
        """
        Perform basic fact-checking on a claim.
        In production, this would use external APIs or knowledge bases.
        """
        # Simple heuristic-based fact checking
        # In real implementation, use LLM or fact-checking APIs
        
        confidence = 0.5
        status = "unverified"
        notes = []
        
        # Check for absolute claims (often false)
        absolute_words = ["always", "never", "all", "none", "every", "no"]
        if any(word in claim.lower() for word in absolute_words):
            notes.append("Absolute claims are often inaccurate")
            confidence = 0.7
            status = "questionable"
        
        # Check for specific numbers/dates (verifiable)
        if any(char.isdigit() for char in claim):
            notes.append("Contains specific claims that should be verified")
            confidence = 0.6
        
        # Check for citation-like patterns
        if "according to" in claim.lower() or "study shows" in claim.lower():
            notes.append("Cites external source - verify the source")
            confidence = 0.5
        
        return {
            "status": status,
            "confidence": confidence,
            "notes": notes,
            "requires_verification": len(notes) > 0
        }
    
    def _generate_moderation_notes(self, argument: str, role: DebateRole) -> str:
        """Generate moderation notes for an argument"""
        notes = []
        
        # Check for ad hominem
        if "you are" in argument.lower() or "you're" in argument.lower():
            if "wrong" in argument.lower() or "incorrect" in argument.lower():
                notes.append("⚠️ Avoid personal attacks - focus on arguments")
        
        # Check for fallacies
        if "everyone knows" in argument.lower():
            notes.append("⚠️ Appeal to popularity fallacy detected")
        
        if "obviously" in argument.lower():
            notes.append("💡 What's obvious to one may not be to another - explain your reasoning")
        
        # Encourage evidence
        if len(argument.split()) < 20:
            notes.append("💡 Consider providing more evidence for your claims")
        
        # Check for respectful language
        respectful_words = ["respectfully", "i understand", "valid point", "good argument"]
        if any(word in argument.lower() for word in respectful_words):
            notes.append("✓ Respectful discourse - excellent!")
        
        return " | ".join(notes) if notes else ""
    
    def _generate_moderator_commentary(self, session: MultiStudentDebateSession) -> str:
        """Generate AI moderator commentary on debate progress"""
        if not session.messages:
            return ""
        
        # Analyze debate quality
        total_args = sum(p.arguments_made for p in session.participants.values() if not p.is_ai)
        avg_score = sum(p.total_score for p in session.participants.values() if not p.is_ai) / max(total_args, 1)
        
        commentaries = []
        
        if avg_score > 70:
            commentaries.append("🌟 Excellent debate quality so far!")
        elif avg_score > 50:
            commentaries.append("👍 Good progress. Keep building your arguments.")
        else:
            commentaries.append("💡 Try to provide more evidence and reasoning.")
        
        # Check participation balance
        human_participants = [p for p in session.participants.values() if not p.is_ai]
        if len(human_participants) > 1:
            arg_counts = [p.arguments_made for p in human_participants]
            if max(arg_counts) - min(arg_counts) > 2:
                commentaries.append("⚖️ Try to balance participation - let everyone contribute.")
        
        # Round progress
        commentaries.append(f"📊 Round {session.current_round}/{session.max_rounds}")
        
        return " ".join(commentaries)
    
    def _generate_ai_opponent_response(
        self,
        session: MultiStudentDebateSession,
        student_argument: str
    ) -> Optional[Dict]:
        """Generate AI opponent response for solo debates"""
        # In production, use LLM
        # For now, use template-based responses
        
        subject = session.subject
        topic = session.topic
        
        responses = {
            "physics": [
                f"Interesting perspective on {topic}. But consider this: what experimental evidence would support your claim? In physics, we must ground our arguments in observable phenomena.",
                f"I see your reasoning about {topic}. However, have you considered the mathematical formulation? Physics requires quantitative precision, not just qualitative descriptions.",
                f"Your argument touches on {topic}, but let's examine it through first principles. What fundamental laws of nature are at play here?"
            ],
            "mathematics": [
                f"You've made a claim about {topic}, but where is the proof? In mathematics, we need rigorous logical derivation from axioms.",
                f"Your reasoning about {topic} seems intuitive, but intuition can be misleading. Can you construct a formal argument?",
                f"Interesting approach to {topic}. Have you considered edge cases? What happens at zero, infinity, or negative values?"
            ],
            "biology": [
                f"Your view on {topic} is interesting from a mechanistic standpoint, but what's the evolutionary advantage? In biology, form follows function.",
                f"You're describing {topic}, but at what level of organization are we working? Molecular, cellular, organism, or ecosystem?",
                f"Consider the timescale involved in {topic}. Evolution works over millions of years - how does that affect your argument?"
            ],
            "default": [
                f"I appreciate your perspective on {topic}. Let me offer a counterargument: what assumptions are you making that might not hold?",
                f"Your argument about {topic} has merit, but let's examine it from a different angle. What would someone who disagrees say?",
                f"You've presented one view of {topic}. What alternative explanations exist? Critical thinking requires considering multiple perspectives."
            ]
        }
        
        subject_responses = responses.get(subject, responses["default"])
        response_text = random.choice(subject_responses)
        
        return {
            "content": response_text,
            "strategy": "counter_argument",
            "difficulty_adjustment": 0
        }
    
    def _get_ai_persona_name(self, subject: str) -> str:
        """Get AI persona name based on subject"""
        personas = {
            "physics": "Newton",
            "mathematics": "Euclid",
            "biology": "Darwin",
            "chemistry": "Curie",
            "computer_science": "Turing",
            "philosophy": "Socrates"
        }
        return personas.get(subject, "AI Expert")
    
    def get_debate_status(self, session_id: str) -> Dict:
        """Get current status of a debate"""
        if session_id not in self.sessions:
            return {"error": "Session not found"}
        
        session = self.sessions[session_id]
        
        participants_info = []
        for p in session.participants.values():
            participants_info.append({
                "name": p.name,
                "role": p.role.value,
                "is_ai": p.is_ai,
                "arguments_made": p.arguments_made,
                "total_score": p.total_score
            })
        
        return {
            "session_id": session.session_id,
            "mode": session.mode.value,
            "topic": session.topic,
            "subject": session.subject,
            "is_active": session.is_active,
            "current_round": session.current_round,
            "max_rounds": session.max_rounds,
            "current_turn": session.current_turn,
            "participants": participants_info,
            "message_count": len(session.messages),
            "moderator_notes": session.ai_moderator_notes[-3:]  # Last 3 notes
        }
    
    def get_leaderboard(self, session_id: str) -> List[Dict]:
        """Get participant leaderboard for a debate"""
        if session_id not in self.sessions:
            return []
        
        session = self.sessions[session_id]
        
        leaderboard = []
        for p in session.participants.values():
            if not p.is_ai:
                leaderboard.append({
                    "name": p.name,
                    "role": p.role.value,
                    "arguments": p.arguments_made,
                    "total_score": p.total_score,
                    "average_score": p.total_score / max(p.arguments_made, 1)
                })
        
        # Sort by total score
        leaderboard.sort(key=lambda x: x["total_score"], reverse=True)
        return leaderboard
    
    def end_debate(self, session_id: str) -> Dict:
        """End a debate and return final results"""
        if session_id not in self.sessions:
            return {"error": "Session not found"}
        
        session = self.sessions[session_id]
        session.is_active = False
        
        # Generate final summary
        winner = None
        if session.mode != DebateMode.SOLO:
            humans = [(p.name, p.total_score) for p in session.participants.values() if not p.is_ai]
            if humans:
                winner = max(humans, key=lambda x: x[1])
        
        return {
            "session_id": session_id,
            "topic": session.topic,
            "mode": session.mode.value,
            "total_rounds": session.current_round - 1,
            "total_messages": len(session.messages),
            "winner": winner[0] if winner else "N/A",
            "final_scores": self.get_leaderboard(session_id),
            "moderator_summary": session.ai_moderator_notes[-5:] if session.ai_moderator_notes else []
        }


# Singleton instance
_multi_debate_engine = MultiStudentDebateEngine()


def get_multi_debate_engine() -> MultiStudentDebateEngine:
    """Get the multi-student debate engine instance"""
    return _multi_debate_engine
