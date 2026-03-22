"""
Argument Scoring and Evaluation System
Evaluates student arguments for quality, logic, and understanding
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import re


class ArgumentQuality(Enum):
    WEAK = "weak"
    FAIR = "fair"
    GOOD = "good"
    EXCELLENT = "excellent"


@dataclass
class FallacyDetection:
    fallacy_type: str
    confidence: float
    explanation: str
    position_in_text: Tuple[int, int]


@dataclass
class ArgumentAnalysis:
    quality: ArgumentQuality
    score: float  # 0-100
    strengths: List[str]
    weaknesses: List[str]
    detected_fallacies: List[FallacyDetection]
    evidence_used: bool
    logical_coherence: float  # 0-1
    depth_of_reasoning: int  # 1-5 levels
    suggestions: List[str]


@dataclass
class DebateMetrics:
    total_arguments: int = 0
    average_score: float = 0.0
    best_argument_score: float = 0.0
    improvement_rate: float = 0.0
    common_fallacies: Dict[str, int] = field(default_factory=dict)
    concepts_mastered: List[str] = field(default_factory=list)
    concepts_to_review: List[str] = field(default_factory=list)
    debate_duration_seconds: int = 0
    turns_completed: int = 0


class ArgumentScorer:
    """Evaluates student arguments using multiple criteria"""
    
    # Common logical fallacies to detect
    FALLACY_PATTERNS = {
        "ad_hominem": [
            r"\byou are\b.*\bstupid|wrong|ignorant\b",
            r"\bonly a fool\b",
        ],
        "straw_man": [
            r"\bso you're saying\b.*\ball|every|never\b",
            r"\byou believe that\b.*\balways\b",
        ],
        "false_dichotomy": [
            r"\beither\b.*\bor\b.*\bno other\b",
            r"\bonly two\b.*\bpossibilities?\b",
        ],
        "appeal_to_authority": [
            r"\bbecause\s+\w+\s+said\b",
            r"\bexpert\s+agree\b",
        ],
        "slippery_slope": [
            r"\bif we\b.*\bthen eventually\b",
            r"\bleads to\b.*\bdisastr?|catastroph",
        ],
        "circular_reasoning": [
            r"\bbecause\b.*\btherefore\b.*\bbecause\b",
            r"\bit is true\b.*\bbecause\b.*\bit's true\b",
        ],
        "hasty_generalization": [
            r"\ball\b.*\bnever\b",
            r"\beveryone\b.*\balways\b",
        ],
    }
    
    # Evidence indicators
    EVIDENCE_PATTERNS = [
        r"\baccording to\b",
        r"\bstudies show\b",
        r"\bresearch indicates\b",
        r"\bexperiment\b",
        r"\bdata\b",
        r"\bevidence\b",
        r"\bobservation\b",
        r"\bproof\b",
        r"\bexample\b",
        r"\bfor instance\b",
        r"\bcited\b",
        r"\breference\b",
    ]
    
    # Depth indicators (higher levels = deeper reasoning)
    DEPTH_PATTERNS = {
        1: [r"\bbecause\b", r"\bwhy\b", r"\bwhat\b"],
        2: [r"\btherefore\b", r"\bthus\b", r"\bconsequently\b"],
        3: [r"\bhowever\b", r"\balthough\b", r"\bdespite\b"],
        4: [r"\bfurthermore\b", r"\bmoreover\b", r"\bin addition\b"],
        5: [r"\bconversely\b", r"\balternatively\b", r"\bon the other hand\b"],
    }
    
    def analyze(self, argument: str, context: str = "") -> ArgumentAnalysis:
        """Comprehensive analysis of an argument"""
        
        # Detect fallacies
        fallacies = self._detect_fallacies(argument)
        
        # Check for evidence usage
        has_evidence = self._check_evidence(argument)
        
        # Calculate logical coherence
        coherence = self._calculate_coherence(argument)
        
        # Determine depth of reasoning
        depth = self._calculate_depth(argument)
        
        # Calculate overall score
        base_score = self._calculate_base_score(
            coherence=coherence,
            depth=depth,
            has_evidence=has_evidence,
            fallacy_count=len(fallacies)
        )
        
        # Determine quality tier
        quality = self._score_to_quality(base_score)
        
        # Generate strengths and weaknesses
        strengths = self._generate_strengths(
            coherence=coherence,
            depth=depth,
            has_evidence=has_evidence
        )
        
        weaknesses = self._generate_weaknesses(
            fallacies=fallacies,
            coherence=coherence,
            has_evidence=has_evidence
        )
        
        # Generate suggestions
        suggestions = self._generate_suggestions(
            fallacies=fallacies,
            depth=depth,
            has_evidence=has_evidence
        )
        
        return ArgumentAnalysis(
            quality=quality,
            score=base_score,
            strengths=strengths,
            weaknesses=weaknesses,
            detected_fallacies=fallacies,
            evidence_used=has_evidence,
            logical_coherence=coherence,
            depth_of_reasoning=depth,
            suggestions=suggestions
        )
    
    def _detect_fallacies(self, text: str) -> List[FallacyDetection]:
        """Detect logical fallacies in text"""
        fallacies = []
        text_lower = text.lower()
        
        for fallacy_type, patterns in self.FALLACY_PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    fallacies.append(FallacyDetection(
                        fallacy_type=fallacy_type.replace("_", " "),
                        confidence=0.75,  # Could be improved with ML
                        explanation=self._get_fallacy_explanation(fallacy_type),
                        position_in_text=(match.start(), match.end())
                    ))
        
        return fallacies
    
    def _get_fallacy_explanation(self, fallacy_type: str) -> str:
        """Get explanation for a fallacy type"""
        explanations = {
            "ad_hominem": "Attacking the person instead of the argument",
            "straw_man": "Misrepresenting someone's argument to make it easier to attack",
            "false_dichotomy": "Presenting only two options when more exist",
            "appeal_to_authority": "Claiming something is true because an authority says so",
            "slippery_slope": "Arguing that one event will lead to extreme consequences",
            "circular_reasoning": "Using the conclusion as a premise",
            "hasty_generalization": "Drawing broad conclusions from limited examples"
        }
        return explanations.get(fallacy_type, "Potential logical fallacy detected")
    
    def _check_evidence(self, text: str) -> bool:
        """Check if argument uses evidence"""
        text_lower = text.lower()
        return any(re.search(pattern, text_lower) for pattern in self.EVIDENCE_PATTERNS)
    
    def _calculate_coherence(self, text: str) -> float:
        """Calculate logical coherence score (0-1)"""
        # Simple heuristic: check for logical connectors
        connectors = [
            "therefore", "thus", "because", "since", "consequently",
            "however", "although", "but", "yet", "nevertheless"
        ]
        
        text_lower = text.lower()
        connector_count = sum(1 for c in connectors if c in text_lower)
        
        # Also consider sentence structure
        sentences = [s.strip() for s in re.split(r'[.!?]', text) if s.strip()]
        
        # Base coherence from structure
        if len(sentences) < 2:
            structure_score = 0.5
        else:
            structure_score = min(1.0, len(sentences) / 3)
        
        # Combine with connector usage
        connector_score = min(1.0, connector_count / 2)
        
        return (structure_score + connector_score) / 2
    
    def _calculate_depth(self, text: str) -> int:
        """Calculate depth of reasoning (1-5)"""
        text_lower = text.lower()
        max_depth = 1
        
        for depth_level, patterns in self.DEPTH_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    max_depth = max(max_depth, depth_level)
                    break
        
        return max_depth
    
    def _calculate_base_score(
        self,
        coherence: float,
        depth: int,
        has_evidence: bool,
        fallacy_count: int
    ) -> float:
        """Calculate overall argument score (0-100)"""
        
        # Weight different components
        coherence_weight = 0.3
        depth_weight = 0.3
        evidence_weight = 0.25
        fallacy_penalty = 0.15
        
        # Calculate component scores
        coherence_score = coherence * 100
        depth_score = (depth / 5) * 100
        evidence_score = 100 if has_evidence else 40
        fallacy_score = max(0, 100 - (fallacy_count * 25))
        
        # Weighted average
        total = (
            coherence_score * coherence_weight +
            depth_score * depth_weight +
            evidence_score * evidence_weight +
            fallacy_score * fallacy_penalty
        )
        
        return round(total, 2)
    
    def _score_to_quality(self, score: float) -> ArgumentQuality:
        """Convert numerical score to quality tier"""
        if score >= 85:
            return ArgumentQuality.EXCELLENT
        elif score >= 70:
            return ArgumentQuality.GOOD
        elif score >= 50:
            return ArgumentQuality.FAIR
        else:
            return ArgumentQuality.WEAK
    
    def _generate_strengths(
        self,
        coherence: float,
        depth: int,
        has_evidence: bool
    ) -> List[str]:
        """Generate list of argument strengths"""
        strengths = []
        
        if coherence > 0.7:
            strengths.append("Well-structured logical flow")
        if depth >= 4:
            strengths.append("Deep, nuanced reasoning")
        if depth >= 3:
            strengths.append("Considers multiple perspectives")
        if has_evidence:
            strengths.append("Supports claims with evidence")
        if coherence > 0.5:
            strengths.append("Clear use of logical connectors")
        
        return strengths
    
    def _generate_weaknesses(
        self,
        fallacies: List[FallacyDetection],
        coherence: float,
        has_evidence: bool
    ) -> List[str]:
        """Generate list of argument weaknesses"""
        weaknesses = []
        
        if fallacies:
            weaknesses.append(f"Contains {len(fallacies)} logical fallacy(ies)")
        if coherence < 0.5:
            weaknesses.append("Logical flow could be clearer")
        if not has_evidence:
            weaknesses.append("Lacks supporting evidence")
        if coherence < 0.3:
            weaknesses.append("Argument structure needs improvement")
        
        return weaknesses
    
    def _generate_suggestions(
        self,
        fallacies: List[FallacyDetection],
        depth: int,
        has_evidence: bool
    ) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        if fallacies:
            fallacy_types = set(f.fallacy_type for f in fallacies)
            for ft in fallacy_types:
                suggestions.append(f"Avoid {ft} fallacy")
        
        if depth < 3:
            suggestions.append("Try to consider counterarguments")
        
        if not has_evidence:
            suggestions.append("Support your claims with data or examples")
        
        if depth < 2:
            suggestions.append("Explain your reasoning more thoroughly")
        
        return suggestions


class DebateTracker:
    """Tracks metrics across an entire debate session"""
    
    def __init__(self):
        self.scorer = ArgumentScorer()
        self.metrics = DebateMetrics()
        self.argument_history: List[ArgumentAnalysis] = []
        self.start_time = datetime.now()
    
    def add_argument(self, analysis: ArgumentAnalysis):
        """Add an analyzed argument to the debate history"""
        self.argument_history.append(analysis)
        self.metrics.total_arguments += 1
        self.metrics.turns_completed = len(self.argument_history) // 2
        
        # Update running metrics
        self._update_metrics()
    
    def _update_metrics(self):
        """Recalculate aggregate metrics"""
        if not self.argument_history:
            return
        
        scores = [a.score for a in self.argument_history]
        self.metrics.average_score = sum(scores) / len(scores)
        self.metrics.best_argument_score = max(scores)
        
        # Calculate improvement rate
        if len(scores) >= 2:
            first_half = scores[:len(scores)//2]
            second_half = scores[len(scores)//2:]
            first_avg = sum(first_half) / len(first_half)
            second_avg = sum(second_half) / len(second_half)
            self.metrics.improvement_rate = ((second_avg - first_avg) / first_avg) * 100 if first_avg > 0 else 0
        
        # Track fallacies
        for analysis in self.argument_history:
            for fallacy in analysis.detected_fallacies:
                ft = fallacy.fallacy_type
                self.metrics.common_fallacies[ft] = self.metrics.common_fallacies.get(ft, 0) + 1
        
        # Update duration
        self.metrics.debate_duration_seconds = int(
            (datetime.now() - self.start_time).total_seconds()
        )
    
    def get_summary(self) -> Dict:
        """Get debate summary for feedback"""
        return {
            "total_arguments": self.metrics.total_arguments,
            "average_score": round(self.metrics.average_score, 2),
            "best_score": round(self.metrics.best_argument_score, 2),
            "improvement_rate": round(self.metrics.improvement_rate, 2),
            "quality_trend": "improving" if self.metrics.improvement_rate > 5 else "stable" if self.metrics.improvement_rate > -5 else "needs_work",
            "common_fallacies": self.metrics.common_fallacies,
            "turns_completed": self.metrics.turns_completed
        }
