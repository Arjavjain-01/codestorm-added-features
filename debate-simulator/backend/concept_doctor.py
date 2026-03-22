"""
ConceptDoctor - Main Orchestrator
Brings together mistake classification, concept remodeling, and learning profiling
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from concept_doctor_models import (
    Diagnosis, MistakeType, LearningStyle, Subject, MistakeAnalysis,
    generate_diagnosis_id, generate_student_id
)
from mistake_classifier import MistakeClassifier
from concept_remodeler import ConceptRemodeler
from learning_style_profiler import LearningStyleProfiler


class ConceptDoctor:
    """
    Main orchestrator for the Concept-Doctor AI Tutor system.
    
    Workflow:
    1. Student submits an answer
    2. MistakeClassifier analyzes the error
    3. LearningStyleProfiler recommends best teaching style
    4. ConceptRemodeler re-explains the concept in multiple styles
    5. Diagnosis is returned with personalized remediation
    6. Profile is updated based on effectiveness
    
    Example Usage:
        doctor = ConceptDoctor(llm_client)
        diagnosis = doctor.diagnose(
            student_id="stu_123",
            question="What is the force on a 5kg object accelerating at 2m/s²?",
            student_answer="F = 5 + 2 = 7N",
            correct_answer="F = ma = 5 × 2 = 10N",
            subject=Subject.PHYSICS,
            topic="Newton's Second Law"
        )
    """
    
    def __init__(
        self,
        llm_client=None,
        storage_path: str = "./student_profiles"
    ):
        """
        Initialize Concept-Doctor.
        
        Args:
            llm_client: LLM client for AI-powered analysis
            storage_path: Path for storing student profiles
        """
        self.llm_client = llm_client
        self.classifier = MistakeClassifier(llm_client)
        self.remodeler = ConceptRemodeler(llm_client)
        self.profiler = LearningStyleProfiler(storage_path)
    
    def diagnose(
        self,
        question: str,
        student_answer: str,
        correct_answer: str,
        subject: Subject,
        topic: str,
        student_id: Optional[str] = None,
        context: str = "",
        student_level: str = "intermediate",
        generate_all_styles: bool = False
    ) -> Diagnosis:
        """
        Perform complete diagnosis of student's mistake.
        
        Args:
            question: The original question/problem
            student_answer: What the student answered
            correct_answer: The correct answer
            subject: Academic subject
            topic: Specific topic within subject
            student_id: Optional student ID for profile tracking
            context: Additional context (previous attempts, hints, etc.)
            student_level: Student's level (beginner/intermediate/advanced)
            generate_all_styles: If True, generate all 6 teaching styles
            
        Returns:
            Complete Diagnosis with analysis and remediation
        """
        # Create or get student profile
        if not student_id:
            student_id = generate_student_id()
        
        profile = self.profiler.get_or_create_profile(student_id)
        
        # Step 1: Classify the mistake
        mistake_analysis = self.classifier.classify(
            question=question,
            student_answer=student_answer,
            correct_answer=correct_answer,
            subject=subject,
            context=context
        )
        
        # Step 2: Get recommended teaching styles
        recommended_styles = self._get_recommended_styles(
            student_id=student_id,
            mistake_type=mistake_analysis.mistake_type,
            subject=subject
        )
        
        # Step 3: Generate remodeled concepts
        styles_to_generate = (
            list(LearningStyle) if generate_all_styles else recommended_styles[:2]
        )
        
        remodeled_concepts = self.remodeler.remodel(
            concept=topic,
            topic=topic,
            subject=subject,
            styles=styles_to_generate,
            mistake_context=mistake_analysis.description,
            student_level=student_level
        )
        
        # Step 4: Generate root cause explanation
        root_cause = self._generate_root_cause(
            mistake_analysis, topic, subject
        )
        
        # Step 5: Generate next steps
        next_steps = self._generate_next_steps(
            mistake_analysis, recommended_styles
        )
        
        # Step 6: Identify prerequisite topics
        prerequisites = self._identify_prerequisites(
            mistake_analysis, subject, topic
        )
        
        # Create diagnosis
        diagnosis = Diagnosis(
            diagnosis_id=generate_diagnosis_id(),
            timestamp=datetime.now(),
            student_id=student_id,
            subject=subject,
            topic=topic,
            student_answer=student_answer,
            correct_answer=correct_answer,
            question_context=question,
            mistake_analysis=mistake_analysis,
            root_cause=root_cause,
            recommended_styles=recommended_styles,
            remodeled_concepts=remodeled_concepts,
            next_steps=next_steps,
            prerequisite_topics=prerequisites
        )
        
        # Update profile (will be called again after student interacts)
        profile.total_sessions += 1
        self.profiler._save_profile(profile)
        
        return diagnosis
    
    def record_effectiveness(
        self,
        student_id: str,
        diagnosis: Diagnosis,
        effectiveness_score: float,
        style_used: LearningStyle
    ) -> Dict[str, Any]:
        """
        Record how effective a diagnosis was for the student.
        
        Args:
            student_id: Student identifier
            diagnosis: The diagnosis that was provided
            effectiveness_score: Rating from student or performance (0.0-1.0)
            style_used: Which teaching style the student used
            
        Returns:
            Updated profile summary
        """
        updated_profile = self.profiler.record_diagnosis(
            student_id=student_id,
            diagnosis=diagnosis,
            effectiveness_score=effectiveness_score,
            style_used=style_used
        )
        
        return self.profiler.get_learning_style_summary(student_id)
    
    def get_student_summary(self, student_id: str) -> Dict[str, Any]:
        """
        Get comprehensive summary of student's learning profile.
        
        Args:
            student_id: Student identifier
            
        Returns:
            Dictionary with full learning profile summary
        """
        return self.profiler.get_learning_style_summary(student_id)
    
    def get_learning_insights(self, student_id: str) -> Dict[str, Any]:
        """
        Get AI-powered learning insights for a student.
        
        Args:
            student_id: Student identifier
            
        Returns:
            Dictionary with insights and recommendations
        """
        return self.profiler.analyze_learning_patterns(student_id)
    
    def quick_check(
        self,
        question: str,
        student_answer: str,
        correct_answer: str,
        subject: Subject
    ) -> Dict[str, Any]:
        """
        Quick mistake analysis without full diagnosis.
        
        Args:
            question: The question
            student_answer: Student's answer
            correct_answer: Correct answer
            subject: Subject area
            
        Returns:
            Quick analysis results
        """
        mistake_analysis = self.classifier.classify(
            question=question,
            student_answer=student_answer,
            correct_answer=correct_answer,
            subject=subject,
            context=""
        )
        
        return {
            "is_correct": student_answer.strip().lower() == correct_answer.strip().lower(),
            "mistake_type": mistake_analysis.mistake_type.value,
            "confidence": mistake_analysis.confidence,
            "description": mistake_analysis.description,
            "severity": mistake_analysis.severity,
            "quick_tip": self._generate_quick_tip(mistake_analysis)
        }
    
    def _get_recommended_styles(
        self,
        student_id: str,
        mistake_type: MistakeType,
        subject: Subject
    ) -> List[LearningStyle]:
        """Get recommended teaching styles"""
        
        # Get student's preferred style
        preferred = self.profiler.get_recommended_style(
            student_id=student_id,
            subject=subject,
            mistake_type=mistake_type
        )
        
        # Get mistake-type-specific recommendations
        mistake_recommendations = self.remodeler.get_recommended_style_for_mistake(
            mistake_type=mistake_type,
            subject=subject
        )
        
        # Blend recommendations
        recommended = []
        
        # Add preferred style first if not already in list
        if preferred and preferred not in mistake_recommendations:
            recommended.append(preferred)
        
        # Add mistake-specific recommendations
        recommended.extend(mistake_recommendations[:3])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommended = []
        for style in recommended:
            if style not in seen:
                seen.add(style)
                unique_recommended.append(style)
        
        return unique_recommended[:4]  # Return top 4
    
    def _generate_root_cause(
        self,
        mistake_analysis: MistakeAnalysis,
        topic: str,
        subject: Subject
    ) -> str:
        """Generate plain-language root cause explanation"""
        
        templates = {
            MistakeType.CONCEPTUAL_FLAW: (
                f"The core issue is a fundamental misunderstanding of {topic}. "
                f"The student needs to revisit the basic principles before "
                f"attempting problems."
            ),
            MistakeType.PROCEDURAL_MISTAKE: (
                f"The student understands {topic} conceptually but is applying "
                f"the wrong procedure. Focus on step-by-step practice."
            ),
            MistakeType.CARELESS_ERROR: (
                f"This appears to be a careless error rather than a knowledge gap. "
                f"Encourage slower, more careful work and verification."
            ),
            MistakeType.MISCONCEPTION: (
                f"The student has an active misconception about {topic} that needs "
                f"to be directly addressed and corrected before progress can be made."
            ),
            MistakeType.KNOWLEDGE_GAP: (
                f"There's a gap in prerequisite knowledge needed for {topic}. "
                f"Review foundational concepts first."
            ),
            MistakeType.INCORRECT_ASSUMPTION: (
                f"The student made an unjustified assumption that led to the error. "
                f"Practice identifying and verifying assumptions."
            )
        }
        
        return templates.get(
            mistake_analysis.mistake_type,
            f"An error occurred in understanding {topic}."
        )
    
    def _generate_next_steps(
        self,
        mistake_analysis: MistakeAnalysis,
        recommended_styles: List[LearningStyle]
    ) -> List[str]:
        """Generate actionable next steps"""
        
        style_actions = {
            LearningStyle.VISUAL: "Review the visual diagram and trace through the relationships",
            LearningStyle.STORY_BASED: "Read the story explanation and relate it to your problem",
            LearningStyle.STEP_BY_STEP: "Follow the step-by-step guide carefully",
            LearningStyle.EXAM_ORIENTED: "Practice with exam-style questions using the formula sheet",
            LearningStyle.CONCEPTUAL: "Work through the first-principles derivation",
            LearningStyle.PRACTICE_BASED: "Try the worked examples, then attempt similar problems"
        }
        
        next_steps = []
        
        # Add style-specific actions
        for style in recommended_styles[:2]:
            if style in style_actions:
                next_steps.append(style_actions[style])
        
        # Add general actions based on mistake type
        mistake_type = mistake_analysis.mistake_type
        
        if mistake_type == MistakeType.CARELESS_ERROR:
            next_steps.append("Slow down and double-check each calculation")
        elif mistake_type == MistakeType.CONCEPTUAL_FLAW:
            next_steps.append("Ask yourself: 'What is the fundamental principle here?'")
        elif mistake_type == MistakeType.PROCEDURAL_MISTAKE:
            next_steps.append("Write down each step explicitly before solving")
        elif mistake_type == MistakeType.MISCONCEPTION:
            next_steps.append("Challenge your assumption: 'Why do I believe this?'")
        
        return next_steps
    
    def _identify_prerequisites(
        self,
        mistake_analysis: MistakeAnalysis,
        subject: Subject,
        topic: str
    ) -> List[str]:
        """Identify prerequisite topics to review"""
        
        prerequisite_map = {
            Subject.MATHEMATICS: {
                "algebra": ["basic operations", "equations", "functions"],
                "calculus": ["limits", "functions", "trigonometry"],
                "geometry": ["angles", "triangles", "proofs"]
            },
            Subject.PHYSICS: {
                "mechanics": ["algebra", "vectors", "basic calculus"],
                "thermodynamics": ["energy", "algebra", "graphs"],
                "electromagnetism": ["vectors", "calculus", "mechanics"]
            },
            Subject.CHEMISTRY: {
                "stoichiometry": ["balancing equations", "moles", "algebra"],
                "thermodynamics": ["energy", "calculus", "states of matter"],
                "bonding": ["atomic structure", "electron configuration"]
            },
            Subject.BIOLOGY: {
                "cell biology": ["chemistry basics", "molecules", "membranes"],
                "genetics": ["cell division", "DNA structure", "probability"],
                "ecology": ["energy flow", "populations", "statistics"]
            },
            Subject.COMPUTER_SCIENCE: {
                "algorithms": ["basic programming", "data structures", "math"],
                "recursion": ["functions", "stacks", "induction"],
                "complexity": ["logarithms", "series", "basic programming"]
            }
        }
        
        # Find matching topic
        subject_prereqs = prerequisite_map.get(subject, {})
        
        for key_topic, prereqs in subject_prereqs.items():
            if key_topic.lower() in topic.lower():
                return prereqs
        
        # Default prerequisites based on mistake type
        if mistake_analysis.mistake_type == MistakeType.KNOWLEDGE_GAP:
            return ["foundational concepts", "basic definitions", "prerequisite skills"]
        
        return []
    
    def _generate_quick_tip(self, mistake_analysis: MistakeAnalysis) -> str:
        """Generate a quick tip based on mistake type"""
        
        tips = {
            MistakeType.CARELESS_ERROR: "💡 Slow down and check each step carefully!",
            MistakeType.PROCEDURAL_MISTAKE: "📝 Write down the formula before starting.",
            MistakeType.CONCEPTUAL_FLAW: "🤔 Think about what the concept really means.",
            MistakeType.MISCONCEPTION: "⚠️ Question your assumption - it might be wrong!",
            MistakeType.KNOWLEDGE_GAP: "📚 Review the prerequisite concepts first.",
            MistakeType.INCORRECT_ASSUMPTION: "❓ Ask: 'What am I assuming here?'"
        }
        
        return tips.get(
            mistake_analysis.mistake_type,
            "💪 Keep practicing - you'll get it!"
        )


# Convenience function for creating ConceptDoctor instance
def create_concept_doctor(llm_client=None, storage_path: str = "./student_profiles") -> ConceptDoctor:
    """
    Factory function to create ConceptDoctor instance.
    
    Args:
        llm_client: Optional LLM client
        storage_path: Path for student profiles
        
    Returns:
        Configured ConceptDoctor instance
    """
    return ConceptDoctor(llm_client=llm_client, storage_path=storage_path)
