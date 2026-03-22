"""
Concept-Doctor AI Tutor - Data Models
Core data structures for mistake classification, learning styles, and diagnosis
"""

from enum import Enum
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import uuid


class MistakeType(Enum):
    """Classification of student errors"""
    CONCEPTUAL_FLAW = "conceptual_flaw"  # Doesn't understand the core idea
    PROCEDURAL_MISTAKE = "procedural_mistake"  # Wrong steps but understands concept
    CARELESS_ERROR = "careless_error"  # Simple slip, calculation error
    MISCONCEPTION = "misconception"  # Active wrong belief about concept
    KNOWLEDGE_GAP = "knowledge_gap"  # Missing prerequisite knowledge
    INCORRECT_ASSUMPTION = "incorrect_assumption"  # Made wrong assumption


class LearningStyle(Enum):
    """Student learning preference modes"""
    VISUAL = "visual"  # Diagrams, flowcharts, visual representations
    STORY_BASED = "story_based"  # Narratives, analogies, real-world scenarios
    STEP_BY_STEP = "step_by_step"  # Detailed breakdown, sequential explanation
    EXAM_ORIENTED = "exam_oriented"  # Formula sheets, exam-style questions
    CONCEPTUAL = "conceptual"  # Deep understanding, first principles
    PRACTICE_BASED = "practice_based"  # Learning by doing, examples


class Subject(Enum):
    """Academic subjects supported"""
    PHYSICS = "physics"
    MATHEMATICS = "mathematics"
    BIOLOGY = "biology"
    CHEMISTRY = "chemistry"
    COMPUTER_SCIENCE = "computer_science"
    GENERAL = "general"


@dataclass
class MistakeAnalysis:
    """Detailed analysis of a student's mistake"""
    mistake_type: MistakeType
    confidence: float  # 0.0 to 1.0
    description: str
    evidence: List[str]  # What in the answer suggests this mistake
    affected_concepts: List[str]  # Which concepts are misunderstood
    severity: str = "medium"  # low, medium, high
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "mistake_type": self.mistake_type.value,
            "confidence": self.confidence,
            "description": self.description,
            "evidence": self.evidence,
            "affected_concepts": self.affected_concepts,
            "severity": self.severity
        }


@dataclass
class TeachingStyleConfig:
    """Configuration for a teaching style"""
    style: LearningStyle
    name: str
    description: str
    system_prompt: str
    output_format: str
    example_template: str


@dataclass
class RemodeledConcept:
    """A concept re-explained in a specific teaching style"""
    style: LearningStyle
    content: str
    examples: List[str]
    practice_questions: List[str]
    visual_aids: List[str]  # Descriptions of diagrams/visuals to show
    key_takeaways: List[str]
    estimated_time_minutes: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "style": self.style.value,
            "content": self.content,
            "examples": self.examples,
            "practice_questions": self.practice_questions,
            "visual_aids": self.visual_aids,
            "key_takeaways": self.key_takeaways,
            "estimated_time_minutes": self.estimated_time_minutes
        }


@dataclass
class Diagnosis:
    """Complete diagnosis of why a student is stuck"""
    diagnosis_id: str
    timestamp: datetime
    student_id: Optional[str]
    subject: Subject
    topic: str
    student_answer: str
    correct_answer: str
    question_context: str
    
    # Analysis results
    mistake_analysis: MistakeAnalysis
    root_cause: str  # Plain language explanation
    recommended_styles: List[LearningStyle]  # Best teaching styles for this student
    
    # Remediation
    remodeled_concepts: Dict[LearningStyle, RemodeledConcept]
    next_steps: List[str]
    prerequisite_topics: List[str]  # Topics to review first
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "diagnosis_id": self.diagnosis_id,
            "timestamp": self.timestamp.isoformat(),
            "student_id": self.student_id,
            "subject": self.subject.value,
            "topic": self.topic,
            "student_answer": self.student_answer,
            "correct_answer": self.correct_answer,
            "question_context": self.question_context,
            "mistake_analysis": self.mistake_analysis.to_dict(),
            "root_cause": self.root_cause,
            "recommended_styles": [s.value for s in self.recommended_styles],
            "remodeled_concepts": {
                k.value: v.to_dict() for k, v in self.remodeled_concepts.items()
            },
            "next_steps": self.next_steps,
            "prerequisite_topics": self.prerequisite_topics
        }


@dataclass
class LearningStylePreference:
    """Tracks a student's learning style preferences over time"""
    style: LearningStyle
    effectiveness_score: float  # How well this style works for student
    usage_count: int
    last_used: datetime
    avg_improvement: float  # Avg score improvement after using this style


@dataclass
class StudentProfile:
    """Long-term learning profile for a student"""
    student_id: str
    created_at: datetime
    updated_at: datetime
    
    # Learning style preferences
    style_preferences: Dict[LearningStyle, LearningStylePreference]
    preferred_style: Optional[LearningStyle]
    
    # Subject-specific profiles
    subject_profiles: Dict[Subject, Dict[str, Any]]
    
    # Performance tracking
    total_sessions: int
    total_diagnoses: int
    improvement_rate: float
    
    # Common mistake patterns
    recurring_mistakes: Dict[MistakeType, int]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "student_id": self.student_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "style_preferences": {
                k.value: {
                    "effectiveness_score": v.effectiveness_score,
                    "usage_count": v.usage_count,
                    "last_used": v.last_used.isoformat(),
                    "avg_improvement": v.avg_improvement
                }
                for k, v in self.style_preferences.items()
            },
            "preferred_style": self.preferred_style.value if self.preferred_style else None,
            "subject_profiles": {
                (k.value if hasattr(k, 'value') else k): v for k, v in self.subject_profiles.items()
            },
            "total_sessions": self.total_sessions,
            "total_diagnoses": self.total_diagnoses,
            "improvement_rate": self.improvement_rate,
            "recurring_mistakes": {
                (k.value if hasattr(k, 'value') else k): v for k, v in self.recurring_mistakes.items()
            }
        }


# Teaching style configurations
TEACHING_STYLE_CONFIGS: Dict[LearningStyle, TeachingStyleConfig] = {
    LearningStyle.VISUAL: TeachingStyleConfig(
        style=LearningStyle.VISUAL,
        name="Visual Mode",
        description="Learn through diagrams, flowcharts, and visual representations",
        system_prompt="""You are a visual teaching expert. Explain concepts using:
1. Clear visual descriptions (diagrams, graphs, flowcharts)
2. Spatial relationships and visual patterns
3. Color-coded or structured information
4. Mind maps and concept maps
5. Visual analogies and comparisons

Always describe what the student should visualize. Use ASCII art or describe diagrams clearly.""",
        output_format="structured_with_visual_descriptions",
        example_template="Imagine a diagram showing [X]... Here's a flowchart: [steps]..."
    ),
    
    LearningStyle.STORY_BASED: TeachingStyleConfig(
        style=LearningStyle.STORY_BASED,
        name="Story Mode",
        description="Learn through narratives, analogies, and real-world scenarios",
        system_prompt="""You are a storytelling teacher. Explain concepts using:
1. Engaging narratives and characters
2. Real-world analogies and metaphors
3. Relatable scenarios
4. Plot-driven explanations (problem → journey → solution)
5. Personification of abstract concepts

Make it memorable through story. Connect abstract ideas to concrete experiences.""",
        output_format="narrative_with_analogies",
        example_template="Imagine you're [scenario]... The [concept] is like [analogy]..."
    ),
    
    LearningStyle.STEP_BY_STEP: TeachingStyleConfig(
        style=LearningStyle.STEP_BY_STEP,
        name="Step-by-Step Mode",
        description="Learn through detailed, sequential breakdowns",
        system_prompt="""You are a methodical teacher. Explain concepts using:
1. Clear numbered steps
2. Sequential logic (first, then, finally)
3. Building from simple to complex
4. Checking understanding at each step
5. Explicit connections between steps

Never skip steps. Make each transition obvious. Verify comprehension frequently.""",
        output_format="numbered_steps_with_checks",
        example_template="Step 1: [foundation] → Step 2: [build on step 1] → Step 3: [combine]..."
    ),
    
    LearningStyle.EXAM_ORIENTED: TeachingStyleConfig(
        style=LearningStyle.EXAM_ORIENTED,
        name="Exam Mode",
        description="Learn through formula sheets and exam-style practice",
        system_prompt="""You are an exam preparation expert. Explain concepts using:
1. Key formulas and equations (highlighted)
2. Common question patterns
3. Marking scheme insights
4. Quick-solving techniques
5. Practice questions with solutions

Focus on what's needed for exams. Include time-saving tips and common traps.""",
        output_format="formula_sheet_with_practice",
        example_template="Key Formula: [equation] → Common Question Type: [pattern] → Practice: [question]..."
    ),
    
    LearningStyle.CONCEPTUAL: TeachingStyleConfig(
        style=LearningStyle.CONCEPTUAL,
        name="Conceptual Mode",
        description="Learn through first principles and deep understanding",
        system_prompt="""You are a first-principles teacher. Explain concepts using:
1. Fundamental definitions and axioms
2. Derivations from basic principles
3. Why before how
4. Connections to broader theories
5. Deep 'why' questions

Build from the ground up. Ensure foundational understanding before applications.""",
        output_format="first_principles_derivation",
        example_template="Starting from [principle] → We can derive [concept] → This means [implication]..."
    ),
    
    LearningStyle.PRACTICE_BASED: TeachingStyleConfig(
        style=LearningStyle.PRACTICE_BASED,
        name="Practice Mode",
        description="Learn through examples and hands-on practice",
        system_prompt="""You are a learning-by-doing expert. Explain concepts using:
1. Multiple worked examples
2. Graduated practice (easy → hard)
3. Immediate application
4. Learning from mistakes
5. Pattern recognition through practice

Show, don't just tell. Let students learn by doing with guidance.""",
        output_format="examples_with_guided_practice",
        example_template="Example 1: [worked solution] → Your Turn: [guided practice] → Check: [solution]..."
    )
}


def generate_diagnosis_id() -> str:
    """Generate unique diagnosis ID"""
    return f"diag_{uuid.uuid4().hex[:12]}"


def generate_student_id() -> str:
    """Generate unique student ID"""
    return f"stu_{uuid.uuid4().hex[:10]}"
