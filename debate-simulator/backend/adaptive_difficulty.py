"""
Adaptive Difficulty Engine - Dynamically adjusts debate difficulty based on student performance
Tracks performance metrics and adjusts AI challenge level in real-time
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid


class PerformanceLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class DifficultyAdjustment(Enum):
    INCREASE = "increase"
    DECREASE = "decrease"
    MAINTAIN = "maintain"


@dataclass
class PerformanceMetrics:
    """Tracks student performance metrics"""
    average_score: float = 0.0
    total_arguments: int = 0
    excellent_arguments: int = 0
    good_arguments: int = 0
    weak_arguments: int = 0
    fallacy_count: int = 0
    evidence_usage_rate: float = 0.0
    logical_coherence_avg: float = 0.0
    improvement_trend: float = 0.0  # Positive = improving, Negative = declining
    last_5_scores: List[float] = field(default_factory=list)
    
    def update(self, score: float, quality: str, fallacies: List[str], 
               evidence_used: bool, logical_coherence: float):
        """Update metrics with new argument data"""
        self.total_arguments += 1
        self.last_5_scores.append(score)
        
        if len(self.last_5_scores) > 5:
            self.last_5_scores.pop(0)
        
        # Calculate average
        self.average_score = sum(self.last_5_scores) / len(self.last_5_scores)
        
        # Track quality distribution
        if quality == "excellent":
            self.excellent_arguments += 1
        elif quality == "good":
            self.good_arguments += 1
        else:
            self.weak_arguments += 1
        
        # Track fallacies
        self.fallacy_count += len(fallacies)
        
        # Track evidence usage
        if evidence_used:
            self.evidence_usage_rate = (
                (self.evidence_usage_rate * (self.total_arguments - 1) + 1) 
                / self.total_arguments
            )
        
        # Track logical coherence
        self.logical_coherence_avg = (
            (self.logical_coherence_avg * (self.total_arguments - 1) + logical_coherence)
            / self.total_arguments
        )
        
        # Calculate improvement trend
        if len(self.last_5_scores) >= 3:
            recent_avg = sum(self.last_5_scores[-3:]) / 3
            older_avg = sum(self.last_5_scores[:-3]) / (len(self.last_5_scores) - 3) if len(self.last_5_scores) > 3 else recent_avg
            self.improvement_trend = recent_avg - older_avg


@dataclass
class StudentProfile:
    """Persistent student profile with performance history"""
    student_id: str
    performance_level: PerformanceLevel = PerformanceLevel.BEGINNER
    metrics: PerformanceMetrics = field(default_factory=PerformanceMetrics)
    preferred_subjects: List[str] = field(default_factory=list)
    weak_areas: List[str] = field(default_factory=list)
    strong_areas: List[str] = field(default_factory=list)
    total_debates: int = 0
    win_rate: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    last_active: datetime = field(default_factory=datetime.now)


@dataclass
class DifficultyConfig:
    """Configuration for each difficulty level"""
    level: str
    challenge_factor: float  # 0.0-1.0, how challenging the AI should be
    socratic_question_depth: int  # How deep the questioning goes
    evidence_requirement: str  # "low", "medium", "high"
    fallacy_detection_sensitivity: str  # "lenient", "moderate", "strict"
    response_complexity: str  # "simple", "moderate", "complex", "advanced"
    hint_frequency: int  # How often to provide hints (1-10)
    counter_argument_strength: float  # 0.0-1.0


class AdaptiveDifficultyEngine:
    """
    Engine that dynamically adjusts debate difficulty based on student performance.
    
    Features:
    - Real-time difficulty adjustment
    - Performance tracking across sessions
    - Personalized challenge scaling
    - Weakness identification
    - Strength recognition
    """
    
    DIFFICULTY_CONFIGS = {
        "easy": DifficultyConfig(
            level="easy",
            challenge_factor=0.3,
            socratic_question_depth=1,
            evidence_requirement="low",
            fallacy_detection_sensitivity="lenient",
            response_complexity="simple",
            hint_frequency=8,
            counter_argument_strength=0.3
        ),
        "medium": DifficultyConfig(
            level="medium",
            challenge_factor=0.5,
            socratic_question_depth=2,
            evidence_requirement="medium",
            fallacy_detection_sensitivity="moderate",
            response_complexity="moderate",
            hint_frequency=5,
            counter_argument_strength=0.5
        ),
        "hard": DifficultyConfig(
            level="hard",
            challenge_factor=0.7,
            socratic_question_depth=3,
            evidence_requirement="high",
            fallacy_detection_sensitivity="strict",
            response_complexity="complex",
            hint_frequency=3,
            counter_argument_strength=0.7
        ),
        "expert": DifficultyConfig(
            level="expert",
            challenge_factor=0.9,
            socratic_question_depth=4,
            evidence_requirement="high",
            fallacy_detection_sensitivity="strict",
            response_complexity="advanced",
            hint_frequency=1,
            counter_argument_strength=0.9
        )
    }
    
    def __init__(self):
        self.student_profiles: Dict[str, StudentProfile] = {}
        self.active_sessions: Dict[str, str] = {}  # session_id -> student_id
        self.current_difficulty: Dict[str, str] = {}  # session_id -> difficulty
        
    def get_or_create_profile(self, student_id: Optional[str] = None) -> StudentProfile:
        """Get or create student profile"""
        if not student_id:
            student_id = f"student_{uuid.uuid4().hex[:8]}"
        
        if student_id not in self.student_profiles:
            self.student_profiles[student_id] = StudentProfile(student_id=student_id)
        
        return self.student_profiles[student_id]
    
    def register_session(self, session_id: str, student_id: str, initial_difficulty: str = "medium"):
        """Register a new debate session"""
        self.active_sessions[session_id] = student_id
        self.current_difficulty[session_id] = initial_difficulty
        
        # Update profile
        profile = self.get_or_create_profile(student_id)
        profile.total_debates += 1
        profile.last_active = datetime.now()
    
    def analyze_performance_and_adjust(
        self,
        session_id: str,
        argument_score: float,
        argument_quality: str,
        fallacies: List[str],
        evidence_used: bool,
        logical_coherence: float
    ) -> Tuple[DifficultyAdjustment, str, DifficultyConfig]:
        """
        Analyze student performance and adjust difficulty accordingly.
        
        Returns:
            Tuple of (adjustment, reason, new_config)
        """
        if session_id not in self.active_sessions:
            return (DifficultyAdjustment.MAINTAIN, "Session not found", 
                    self.DIFFICULTY_CONFIGS["medium"])
        
        student_id = self.active_sessions[session_id]
        profile = self.get_or_create_profile(student_id)
        
        # Update metrics
        profile.metrics.update(
            score=argument_score,
            quality=argument_quality,
            fallacies=fallacies,
            evidence_used=evidence_used,
            logical_coherence=logical_coherence
        )
        
        # Get current difficulty
        current_diff = self.current_difficulty.get(session_id, "medium")
        current_config = self.DIFFICULTY_CONFIGS[current_diff]
        
        # Determine adjustment
        adjustment, reason = self._determine_adjustment(
            profile.metrics, current_diff, argument_score, fallacies
        )
        
        # Apply adjustment
        new_difficulty = self._apply_adjustment(current_diff, adjustment)
        self.current_difficulty[session_id] = new_difficulty
        new_config = self.DIFFICULTY_CONFIGS[new_difficulty]
        
        # Update performance level
        profile.performance_level = self._calculate_performance_level(profile.metrics)
        
        return (adjustment, reason, new_config)
    
    def _determine_adjustment(
        self,
        metrics: PerformanceMetrics,
        current_diff: str,
        last_score: float,
        last_fallacies: List[str]
    ) -> Tuple[DifficultyAdjustment, str]:
        """Determine if difficulty should be adjusted"""
        
        # Excellent performance - increase difficulty
        if last_score >= 85 and len(last_fallacies) == 0:
            if metrics.improvement_trend > 2:
                return (
                    DifficultyAdjustment.INCREASE,
                    f"Excellent performance! Score: {last_score:.0f}, no fallacies, improving trend. Ready for more challenge!"
                )
        
        # Poor performance - decrease difficulty
        if last_score < 50 or len(last_fallacies) >= 2:
            if current_diff != "easy":
                return (
                    DifficultyAdjustment.DECREASE,
                    f"Let's slow down. Score: {last_score:.0f}, {len(last_fallacies)} fallacies detected. We'll make this more manageable."
                )
        
        # Consistent good performance - increase
        if metrics.average_score >= 75 and current_diff in ["easy", "medium"]:
            return (
                DifficultyAdjustment.INCREASE,
                f"You're consistently doing well! Average: {metrics.average_score:.0f}. Time to level up!"
            )
        
        # Consistent struggle - decrease
        if metrics.average_score < 60 and current_diff in ["hard", "expert"]:
            return (
                DifficultyAdjustment.DECREASE,
                f"Let's build confidence first. Average: {metrics.average_score:.0f}. We'll adjust the challenge."
            )
        
        # Declining trend - decrease
        if metrics.improvement_trend < -5:
            return (
                DifficultyAdjustment.DECREASE,
                f"I notice you're finding this challenging. Let's adjust to help you learn better."
            )
        
        # Improving trend - increase
        if metrics.improvement_trend > 5 and current_diff != "expert":
            return (
                DifficultyAdjustment.INCREASE,
                f"Great improvement! You're ready for more advanced challenges."
            )
        
        return (DifficultyAdjustment.MAINTAIN, "Performance is appropriate for current level")
    
    def _apply_adjustment(
        self,
        current_diff: str,
        adjustment: DifficultyAdjustment
    ) -> str:
        """Apply difficulty adjustment"""
        difficulty_order = ["easy", "medium", "hard", "expert"]
        current_idx = difficulty_order.index(current_diff)
        
        if adjustment == DifficultyAdjustment.INCREASE:
            new_idx = min(current_idx + 1, len(difficulty_order) - 1)
        elif adjustment == DifficultyAdjustment.DECREASE:
            new_idx = max(current_idx - 1, 0)
        else:
            new_idx = current_idx
        
        return difficulty_order[new_idx]
    
    def _calculate_performance_level(self, metrics: PerformanceMetrics) -> PerformanceLevel:
        """Calculate overall performance level based on metrics"""
        
        if metrics.average_score >= 85 and metrics.fallacy_count < 5:
            return PerformanceLevel.EXPERT
        elif metrics.average_score >= 70 and metrics.fallacy_count < 10:
            return PerformanceLevel.ADVANCED
        elif metrics.average_score >= 55:
            return PerformanceLevel.INTERMEDIATE
        else:
            return PerformanceLevel.BEGINNER
    
    def get_personalized_hints(self, session_id: str) -> List[str]:
        """Generate personalized hints based on student weaknesses"""
        if session_id not in self.active_sessions:
            return []
        
        student_id = self.active_sessions[session_id]
        profile = self.get_or_create_profile(student_id)
        metrics = profile.metrics
        
        hints = []
        
        # Evidence usage hints
        if metrics.evidence_usage_rate < 0.5:
            hints.append("💡 Try supporting your claims with specific evidence or examples")
        
        # Fallacy hints
        if metrics.fallacy_count > metrics.total_arguments * 0.3:
            hints.append("⚠️ Watch out for logical fallacies - make sure your reasoning is sound")
        
        # Coherence hints
        if metrics.logical_coherence_avg < 0.6:
            hints.append("📝 Structure your arguments more clearly: claim → evidence → reasoning")
        
        # Improvement encouragement
        if metrics.improvement_trend > 0:
            hints.append("🌟 You're improving! Keep up the great work")
        elif metrics.improvement_trend < 0 and metrics.total_arguments > 5:
            hints.append("💪 Don't get discouraged - every debater has ups and downs")
        
        return hints
    
    def get_session_config(self, session_id: str) -> DifficultyConfig:
        """Get current difficulty config for a session"""
        if session_id not in self.current_difficulty:
            return self.DIFFICULTY_CONFIGS["medium"]
        
        diff_level = self.current_difficulty[session_id]
        return self.DIFFICULTY_CONFIGS[diff_level]
    
    def get_student_summary(self, student_id: str) -> Dict:
        """Get comprehensive student summary"""
        profile = self.get_or_create_profile(student_id)
        
        return {
            "student_id": student_id,
            "performance_level": profile.performance_level.value,
            "total_debates": profile.total_debates,
            "average_score": profile.metrics.average_score,
            "total_arguments": profile.metrics.total_arguments,
            "excellent_arguments": profile.metrics.excellent_arguments,
            "good_arguments": profile.metrics.good_arguments,
            "weak_arguments": profile.metrics.weak_arguments,
            "evidence_usage_rate": profile.metrics.evidence_usage_rate,
            "logical_coherence_avg": profile.metrics.logical_coherence_avg,
            "improvement_trend": profile.metrics.improvement_trend,
            "weak_areas": profile.weak_areas,
            "strong_areas": profile.strong_areas,
            "recommended_difficulty": self._recommend_difficulty(profile)
        }
    
    def _recommend_difficulty(self, profile: StudentProfile) -> str:
        """Recommend optimal difficulty level"""
        level = profile.performance_level
        
        if level == PerformanceLevel.EXPERT:
            return "expert"
        elif level == PerformanceLevel.ADVANCED:
            return "hard"
        elif level == PerformanceLevel.INTERMEDIATE:
            return "medium"
        else:
            return "easy"
    
    def end_session(self, session_id: str) -> Optional[Dict]:
        """End a session and return summary"""
        if session_id not in self.active_sessions:
            return None
        
        student_id = self.active_sessions.pop(session_id)
        difficulty = self.current_difficulty.pop(session_id, "medium")
        profile = self.get_or_create_profile(student_id)
        
        return {
            "student_id": student_id,
            "final_difficulty": difficulty,
            "performance_level": profile.performance_level.value,
            "average_score": profile.metrics.average_score,
            "total_arguments": profile.metrics.total_arguments
        }


# Singleton instance
_adaptive_engine = AdaptiveDifficultyEngine()


def get_adaptive_engine() -> AdaptiveDifficultyEngine:
    """Get the adaptive difficulty engine instance"""
    return _adaptive_engine
