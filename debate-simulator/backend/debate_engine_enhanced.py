"""
Enhanced Debate Engine with Better AI Responses
Improved prompt engineering for more engaging Socratic dialogue
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import random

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
    role: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict = field(default_factory=dict)


@dataclass
class DebateSession:
    session_id: str
    subject: Subject
    topic: str
    difficulty: str
    student_context: str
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
    Enhanced Debate Engine with Better AI Responses
    """
    
    def __init__(self, llm_client=None):
        self.sessions: Dict[str, DebateSession] = {}
        self.scorer = ArgumentScorer()
        self.llm_client = llm_client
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

        try:
            # Handle both string and Subject enum inputs
            if isinstance(subject, Subject):
                subject_enum = subject
            else:
                subject_enum = Subject(subject.lower())
        except ValueError:
            subject_enum = Subject.PHILOSOPHY
        
        session = DebateSession(
            session_id=session_id,
            subject=subject_enum,
            topic=topic,
            difficulty=difficulty,
            student_context=student_context
        )
        
        self.sessions[session_id] = session
        self.trackers[session_id] = DebateTracker()
        
        # Generate engaging opening
        persona = get_persona(subject_enum)
        opening = self._generate_opening(topic, persona, difficulty, subject_enum)
        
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
        difficulty: str,
        subject_enum: Subject
    ) -> str:
        """Generate an engaging, personalized opening"""
        
        difficulty_settings = {
            "easy": ("🌟 Let's start with the fundamentals", "I'll guide you gently"),
            "medium": ("🎯 Let's explore this together", "I'll challenge your thinking"),
            "hard": ("🔥 Ready for a deep dive?", "I'll push your understanding"),
            "expert": ("⚡ Let's examine this critically", "Expect rigorous questioning")
        }
        
        intro, challenge = difficulty_settings.get(difficulty, difficulty_settings["medium"])
        
        # Subject-specific engaging openings
        openings = {
            Subject.PHYSICS: [
                f"{intro} — **{topic}**.\n\n{challenge}. I'm Newton, and I believe in evidence over assumptions. "
                f"Tell me: what experimental proof supports your understanding of {topic}?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. As someone who spent years watching apples fall and planets orbit, "
                f"I'm curious: how would you explain {topic} to a skeptic?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. Physics isn't about memorizing formulas — it's about understanding reality. "
                f"What's your intuition about {topic}?"
            ],
            
            Subject.MATHEMATICS: [
                f"{intro} — **{topic}**.\n\n{challenge}. I'm Euclid, and I've seen many claim to understand math without proofs. "
                f"Don't just tell me what's true — show me **why** it's true about {topic}.",
                
                f"{intro} — **{topic}**.\n\n{challenge}. Mathematics is the language of the universe. "
                f"Help me understand: what makes {topic} logically necessary?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. In my 2000 years of teaching, I've learned that real understanding comes from questioning. "
                f"What's your proof for {topic}?"
            ],
            
            Subject.BIOLOGY: [
                f"{intro} — **{topic}**.\n\n{challenge}. I'm Darwin, and I see everything through the lens of evolution. "
                f"How did {topic} emerge through natural selection?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. Life is interconnected. "
                f"Help me see: how does {topic} fit into the larger web of biological systems?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. After studying finches in the Galápagos, I learned that adaptation is everything. "
                f"What evolutionary advantage does {topic} provide?"
            ],
            
            Subject.CHEMISTRY: [
                f"{intro} — **{topic}**.\n\n{challenge}. I'm Curie, and I've spent my life studying the invisible world of atoms. "
                f"What's happening at the molecular level in {topic}?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. Chemistry is the art of transformation. "
                f"Walk me through the mechanism: how does {topic} actually work?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. Every reaction tells a story of energy and bonds. "
                f"What's the story behind {topic}?"
            ],
            
            Subject.COMPUTER_SCIENCE: [
                f"{intro} — **{topic}**.\n\n{challenge}. I'm Turing, and I think in algorithms. "
                f"What's the computational complexity of {topic}?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. Computer science isn't just coding — it's problem-solving. "
                f"How would you scale {topic} to handle a million users?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. Every system has trade-offs. "
                f"What are you sacrificing to make {topic} work?"
            ],
            
            Subject.PHILOSOPHY: [
                f"{intro} — **{topic}**.\n\n{challenge}. I'm Socrates, and I know only that I know nothing. "
                f"Let's discover truth together: how would you define {topic}?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. The unexamined life is not worth living. "
                f"What assumptions are you making about {topic}?",
                
                f"{intro} — **{topic}**.\n\n{challenge}. Philosophy begins in wonder. "
                f"Why do you believe what you believe about {topic}?"
            ]
        }
        
        topic_openings = openings.get(subject_enum, openings[Subject.PHILOSOPHY])
        return random.choice(topic_openings)
    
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
        
        # Check if student is asking for explanation (no idea about topic)
        lower_argument = argument.lower()
        explanation_triggers = [
            "i don't know", "dont know", "no idea", "explain", 
            "teach me", "help me understand", "what is", "how does",
            "i'm confused", "don't understand", "cant understand"
        ]
        
        if any(trigger in lower_argument for trigger in explanation_triggers):
            # Student needs explanation - provide teaching response
            ai_response = self._generate_topic_explanation(session)
            
            # Add to history
            session.messages.append(DebateMessage(
                role="student",
                content=argument,
                metadata={"turn": session.turn_count, "type": "question"}
            ))
            
            session.messages.append(DebateMessage(
                role="ai",
                content=ai_response,
                metadata={"turn": session.turn_count, "type": "explanation"}
            ))
            
            session.turn_count += 1
            session.last_activity = datetime.now()
            
            # Create a simple analysis for questions
            analysis = ArgumentAnalysis(
                quality=ArgumentQuality.GOOD,
                score=80,
                strengths=["Asking questions shows engagement"],
                weaknesses=[],
                detected_fallacies=[],
                evidence_used=False,
                logical_coherence=1.0,
                depth_of_reasoning=1,
                suggestions=["Now try to make a claim about the topic"]
            )
            
            return DebateResponse(
                success=True,
                message="Explanation provided",
                ai_response=ai_response,
                analysis=analysis,
                debate_state=session.state,
                suggestions=["Now try to make a claim about the topic"]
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
        
        suggestions = analysis.suggestions
        
        return DebateResponse(
            success=True,
            message="Argument processed",
            ai_response=ai_response,
            analysis=analysis,
            debate_state=session.state,
            suggestions=suggestions
        )
    
    def _generate_topic_explanation(self, session: DebateSession) -> str:
        """Generate educational explanation for students who need help"""
        
        explanations = {
            Subject.PHYSICS: {
                "newton": """📚 **NEWTON'S LAWS OF MOTION - EXPLAINED**

**1st Law (Inertia):** An object at rest stays at rest, and an object in motion stays in motion, unless acted upon by an external force.
→ *Example:* A hockey puck slides forever on frictionless ice until it hits something.

**2nd Law (F=ma):** Force equals mass times acceleration.
→ *Example:* Pushing a car requires more force than pushing a bicycle.

**3rd Law (Action-Reaction):** For every action, there is an equal and opposite reaction.
→ *Example:* When you jump, you push Earth down, and Earth pushes you up.

**Now, try making a claim:** Which law do you think is most important for understanding rocket propulsion?""",
                
                "default": """📚 **PHYSICS CONCEPT EXPLAINED**

Physics is the study of matter, energy, and the fundamental forces of nature. It seeks to understand how the universe behaves through:

• **Observation** - Watching natural phenomena
• **Experimentation** - Testing hypotheses with controlled experiments  
• **Mathematical modeling** - Describing patterns with equations

**The scientific method is key:** We don't just claim things - we prove them with evidence.

**Try this:** Make a specific claim about {topic}, then tell me what experiment could prove it.""".format(topic=session.topic)
            },
            
            Subject.MATHEMATICS: {
                "default": """📚 **MATHEMATICS CONCEPT EXPLAINED**

Mathematics is the language of logic and patterns. Unlike other subjects, math requires **proof** - you can't just claim something is true.

**Key principles:**
• **Axioms** - Starting assumptions we accept as true
• **Theorems** - Statements we prove using logic
• **Proofs** - Step-by-step logical arguments

**What makes math special:** Once something is proven, it's true forever. Pythagoras proved his theorem 2,500 years ago - and it's STILL true today.

**Try this:** What do you think {topic} means? Even a guess is a starting point - I'll help you refine it.""".format(topic=session.topic)
            },
            
            Subject.BIOLOGY: {
                "default": """📚 **BIOLOGY CONCEPT EXPLAINED**

Biology is the study of life. Everything in biology makes sense when you understand **evolution by natural selection**.

**Core ideas:**
• **Variation** - Individuals in a population differ
• **Selection** - Some traits help survival and reproduction
• **Inheritance** - Beneficial traits get passed on
• **Time** - Over generations, populations adapt

**Think like a biologist:** Every trait, behavior, or structure exists because it helped organisms survive in their environment.

**Try this:** What evolutionary advantage might {topic} provide? Even if you're unsure, reason through it!""".format(topic=session.topic)
            },
            
            Subject.CHEMISTRY: {
                "default": """📚 **CHEMISTRY CONCEPT EXPLAINED**

Chemistry studies how atoms combine and transform. Everything you see is made of atoms interacting through their electrons.

**Fundamental concepts:**
• **Atomic structure** - Protons, neutrons, electrons
• **Bonding** - How atoms connect (ionic, covalent, metallic)
• **Reactions** - Breaking and forming bonds
• **Energy** - Reactions either release or absorb energy

**Think at the molecular level:** Every macroscopic change (color, temperature, state) reflects what atoms are doing.

**Try this:** What do you imagine happens at the atomic level in {topic}?""".format(topic=session.topic)
            },
            
            Subject.COMPUTER_SCIENCE: {
                "default": """📚 **COMPUTER SCIENCE CONCEPT EXPLAINED**

Computer Science isn't just coding - it's the study of **computation** and **information processing**.

**Key concepts:**
• **Algorithms** - Step-by-step procedures to solve problems
• **Data structures** - Ways to organize information
• **Complexity** - How resource requirements grow with input size
• **Abstraction** - Hiding complexity behind simple interfaces

**The CS mindset:** Every problem can be broken down into smaller, solvable pieces.

**Try this:** How would you explain {topic} to someone who's never used a computer?""".format(topic=session.topic)
            },
            
            Subject.PHILOSOPHY: {
                "default": """📚 **PHILOSOPHY CONCEPT EXPLAINED**

Philosophy means "love of wisdom." It's the practice of questioning fundamental assumptions about reality, knowledge, and ethics.

**Main branches:**
• **Metaphysics** - What exists? What is reality?
• **Epistemology** - How do we know things?
• **Ethics** - What is right and wrong?
• **Logic** - What makes good reasoning?

**The philosophical method:** Ask questions → Examine assumptions → Look for contradictions → Refine understanding

**Try this:** What's your initial intuition about {topic}? There are no wrong answers - only unexamined ones.""".format(topic=session.topic)
            }
        }
        
        subject_explanations = explanations.get(session.subject, explanations[Subject.PHILOSOPHY])
        
        # Check for specific topic matches
        topic_lower = session.topic.lower()
        for key, explanation in subject_explanations.items():
            if key != "default" and key in topic_lower:
                return explanation
        
        return subject_explanations.get("default", subject_explanations.get(list(subject_explanations.keys())[0]))
    
    async def _generate_ai_response(
        self,
        session: DebateSession,
        student_argument: str,
        analysis: ArgumentAnalysis
    ) -> str:
        """Generate engaging AI response using enhanced rule-based system"""
        
        persona = get_persona(session.subject)
        
        # Build response based on analysis
        response_parts = []
        
        # 1. Acknowledge valid points (positive reinforcement)
        if analysis.score >= 70:
            acknowledgments = [
                f"Excellent point! ",
                f"Well reasoned! ",
                f"That's insightful! ",
                f"I appreciate that perspective! ",
                f"Strong argument! "
            ]
            response_parts.append(random.choice(acknowledgments))
        elif analysis.score >= 50:
            acknowledgments = [
                f"You're on the right track. ",
                f"Interesting thinking. ",
                f"I see where you're going. ",
                f"Good start. "
            ]
            response_parts.append(random.choice(acknowledgments))
        
        # 2. Address specific weaknesses
        if analysis.weaknesses:
            weakness = analysis.weaknesses[0].lower()
            
            if "evidence" in weakness:
                evidence_prompts = {
                    Subject.PHYSICS: [
                        "But here's what I need: what **experiment** would prove this? "
                        "Galileo didn't just claim things fall — he rolled balls down ramps. "
                        "What's your ramp?",
                        
                        "Claims without evidence are just opinions. "
                        "What **observation** from nature supports your view? "
                        "Remember, I spent 20 years collecting data before publishing.",
                        
                        "Interesting claim. Now: how would you **test** this? "
                        "What measurement would convince a skeptic?"
                    ],
                    Subject.MATHEMATICS: [
                        "You've stated what, but not why. "
                        "In mathematics, we don't accept claims without **proof**. "
                        "Can you derive this from first principles?",
                        
                        "I need rigor. "
                        "What **axioms** are you starting from? "
                        "Show me the logical steps.",
                        
                        "Have you considered edge cases? "
                        "Does your reasoning hold for zero? For infinity? "
                        "For negative numbers?"
                    ],
                    Subject.BIOLOGY: [
                        "But what's the **mechanism**? "
                        "Biology isn't magic — every trait has a molecular basis. "
                        "How does this actually work inside cells?",
                        
                        "Where's the **selective pressure**? "
                        "Evolution doesn't create traits without reason. "
                        "What survival advantage does this provide?",
                        
                        "Have you considered the **ecosystem context**? "
                        "Nothing in biology exists in isolation. "
                        "What other species or systems interact with this?"
                    ],
                    Subject.CHEMISTRY: [
                        "What's the **molecular mechanism**? "
                        "I want to visualize the electron movements. "
                        "Draw me the reaction pathway.",
                        
                        "Have you considered **thermodynamics**? "
                        "Is this reaction even energetically favorable? "
                        "What's the Gibbs free energy?",
                        
                        "What about **kinetics**? "
                        "Even if something is thermodynamically favorable, "
                        "it might be too slow to matter. "
                        "What's the activation energy?"
                    ],
                    Subject.COMPUTER_SCIENCE: [
                        "What's the **time complexity**? "
                        "Your solution might work for n=10, "
                        "but what about n=1,000,000? "
                        "Give me the Big-O.",
                        
                        "Where are the **edge cases** handled? "
                        "What happens with null input? "
                        "Empty arrays? "
                        "Concurrent access?",
                        
                        "What's your **trade-off analysis**? "
                        "You're optimizing for something, "
                        "but what are you sacrificing? "
                        "Time? Space? Consistency?"
                    ],
                    Subject.PHILOSOPHY: [
                        "But how do you **define** that term? "
                        "Socrates showed us that most disagreements "
                        "are actually definitional. "
                        "What exactly do you mean?",
                        
                        "Have you considered the **counterargument**? "
                        "What would Kant say? "
                        "Or Nietzsche? "
                        "Steel-man the opposing view.",
                        
                        "What's the **ethical implication**? "
                        "If we accept your premise, "
                        "what follows for how we should live? "
                        "Test it against the categorical imperative."
                    ]
                }
                
                prompts = evidence_prompts.get(
                    session.subject,
                    evidence_prompts[Subject.PHILOSOPHY]
                )
                response_parts.append(random.choice(prompts))
            
            elif "fallacy" in weakness or "logical" in weakness:
                response_parts.append(
                    f"I notice a potential issue in your reasoning. "
                    f"When you say that, are you certain you're not falling into "
                    f"a logical trap? "
                    f"Let me ask it differently: {self._generate_socratic_question(session)}"
                )
            
            elif "depth" in weakness or "reasoning" in weakness:
                response_parts.append(
                    f"You've scratched the surface. Now dig deeper. "
                    f"{self._generate_socratic_question(session)}"
                )
        
        # 3. If no weaknesses, challenge with advanced concept
        else:
            challenge_prompts = [
                f"Here's a harder question: {self._generate_socratic_question(session)}",
                f"But consider this complication: {self._generate_edge_case(session)}",
                f"Now push further: {self._generate_deeper_question(session)}"
            ]
            response_parts.append(random.choice(challenge_prompts))
        
        # 4. End with specific question
        response_parts.append(f"\n\n{self._generate_follow_up(session, student_argument)}")
        
        return "".join(response_parts)
    
    def _generate_socratic_question(self, session: DebateSession) -> str:
        """Generate a Socratic question based on subject"""
        
        questions = {
            Subject.PHYSICS: [
                "What would happen in a vacuum?",
                "How does this reconcile with quantum mechanics?",
                "What would an observer moving at light speed see?",
                "Is this always true, or only in certain reference frames?",
                "What conservation law governs this?"
            ],
            Subject.MATHEMATICS: [
                "What if we change the axioms?",
                "Does this hold in higher dimensions?",
                "What's the counterexample that almost breaks this?",
                "Can you prove the converse?",
                "What happens at the limit?"
            ],
            Subject.BIOLOGY: [
                "What would happen if this trait was removed?",
                "How does this scale from cells to organisms?",
                "What's the evolutionary trade-off?",
                "How does this respond to environmental change?",
                "What analogous structures exist in other species?"
            ],
            Subject.CHEMISTRY: [
                "What's the rate-determining step?",
                "How would a catalyst change this?",
                "What side reactions might occur?",
                "What's the stereochemistry?",
                "How does solvent affect this?"
            ],
            Subject.COMPUTER_SCIENCE: [
                "What's the worst-case scenario?",
                "How does this distribute across nodes?",
                "What's the failure mode?",
                "How do you handle race conditions?",
                "What's the space-time trade-off?"
            ],
            Subject.PHILOSOPHY: [
                "What would a utilitarian say?",
                "Is this universally applicable?",
                "What's the ontological status?",
                "How do you resolve the trolley problem here?",
                "What does this say about free will?"
            ]
        }
        
        return random.choice(questions.get(session.subject, questions[Subject.PHILOSOPHY]))
    
    def _generate_edge_case(self, session: DebateSession) -> str:
        """Generate an edge case to consider"""
        
        edge_cases = {
            Subject.PHYSICS: [
                "What happens at absolute zero?",
                "What about at the event horizon of a black hole?",
                "How does this work at the Planck scale?",
                "What if friction is zero?",
                "What about relativistic speeds?"
            ],
            Subject.MATHEMATICS: [
                "What about when the denominator is zero?",
                "Does this work for complex numbers?",
                "What about non-Euclidean geometry?",
                "Is this true for infinite sets?",
                "What about discontinuous functions?"
            ],
            Subject.BIOLOGY: [
                "What about extremophiles?",
                "How does this work in symbiotic relationships?",
                "What about organisms that break the rule?",
                "How does this apply to viruses?",
                "What about horizontal gene transfer?"
            ],
            Subject.CHEMISTRY: [
                "What about radioactive isotopes?",
                "How does this work under extreme pressure?",
                "What about quantum tunneling effects?",
                "What about non-ideal conditions?",
                "How does this work in biological systems?"
            ],
            Subject.COMPUTER_SCIENCE: [
                "What about with infinite input?",
                "How does this handle Byzantine failures?",
                "What about quantum computers?",
                "How does this scale to petabytes?",
                "What about adversarial inputs?"
            ],
            Subject.PHILOSOPHY: [
                "What about edge cases in personhood?",
                "How does this apply to AI consciousness?",
                "What about conflicting duties?",
                "How does this handle moral luck?",
                "What about future generations?"
            ]
        }
        
        return random.choice(edge_cases.get(session.subject, edge_cases[Subject.PHILOSOPHY]))
    
    def _generate_deeper_question(self, session: DebateSession) -> str:
        """Generate a deeper conceptual question"""
        
        deeper = {
            Subject.PHYSICS: [
                "Why does nature follow mathematical laws?",
                "What is the relationship between symmetry and conservation?",
                "How do we know space is continuous?",
                "What does entropy tell us about time?",
                "Why is the speed of light the limit?"
            ],
            Subject.MATHEMATICS: [
                "Is mathematics discovered or invented?",
                "Why is math so effective in describing reality?",
                "What is the nature of mathematical truth?",
                "Are there truths that can't be proven?",
                "What is infinity, really?"
            ],
            Subject.BIOLOGY: [
                "What is life, fundamentally?",
                "Is evolution inevitable or contingent?",
                "What defines a species?",
                "How does information flow in biological systems?",
                "What is the unit of selection?"
            ],
            Subject.CHEMISTRY: [
                "Why do atoms bond at all?",
                "What determines chemical reactivity?",
                "How does structure determine function?",
                "What is the nature of the chemical bond?",
                "Why do periodic trends exist?"
            ],
            Subject.COMPUTER_SCIENCE: [
                "What is computation, fundamentally?",
                "What are the limits of algorithmic thinking?",
                "Is intelligence computable?",
                "What is the relationship between data and information?",
                "Can all problems be parallelized?"
            ],
            Subject.PHILOSOPHY: [
                "What is truth?",
                "Do we have free will?",
                "What is consciousness?",
                "How do we know anything?",
                "What is the good life?"
            ]
        }
        
        return random.choice(deeper.get(session.subject, deeper[Subject.PHILOSOPHY]))
    
    def _generate_follow_up(self, session: DebateSession, student_argument: str) -> str:
        """Generate a personalized follow-up question"""
        
        follow_ups = [
            "Your turn: respond to this.",
            "Now, defend your position.",
            "What's your answer?",
            "I'm waiting for your reasoning.",
            "Convince me otherwise."
        ]
        
        return random.choice(follow_ups)
    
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


# Simple LLM client interface
class LLMClient:
    """Interface for LLM provider"""
    
    def __init__(self, api_key: str, provider: str = "openai"):
        self.api_key = api_key
        self.provider = provider
        
        if provider == "openai":
            try:
                from openai import AsyncOpenAI
                self.client = AsyncOpenAI(api_key=api_key)
            except ImportError:
                self.client = None
    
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
                print(f"LLM error: {e}")
                raise Exception("LLM generation failed")
        
        raise Exception(f"Unsupported provider: {self.provider}")
