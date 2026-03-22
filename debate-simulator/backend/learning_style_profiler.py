"""
LearningStyleProfiler - Session Memory & Student Profiles
Tracks student learning preferences and adapts recommendations over time
"""

import json
import os
from typing import Dict, List, Optional, Any
from datetime import datetime
from concept_doctor_models import (
    LearningStyle, LearningStylePreference, StudentProfile,
    MistakeType, Subject, generate_student_id
)


class LearningStyleProfiler:
    """
    Maintains long-term learning profiles for students.
    
    Features:
    - Tracks which teaching styles work best for each student
    - Remembers subject-specific preferences
    - Adapts recommendations based on performance
    - Stores session history for pattern analysis
    """
    
    def __init__(self, storage_path: str = "./student_profiles"):
        """
        Initialize profiler with storage path.
        
        Args:
            storage_path: Directory to store student profile JSON files
        """
        self.storage_path = storage_path
        self._cache: Dict[str, StudentProfile] = {}
        
        # Create storage directory if it doesn't exist
        os.makedirs(storage_path, exist_ok=True)
    
    def get_or_create_profile(self, student_id: Optional[str] = None) -> StudentProfile:
        """
        Get existing profile or create new one.
        
        Args:
            student_id: Existing student ID, or None to create new
            
        Returns:
            StudentProfile for the student
        """
        if student_id and student_id in self._cache:
            return self._cache[student_id]
        
        if student_id:
            # Try to load from disk
            profile = self._load_profile(student_id)
            if profile:
                self._cache[student_id] = profile
                return profile
        
        # Create new profile
        new_id = student_id or generate_student_id()
        profile = StudentProfile(
            student_id=new_id,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            style_preferences={},
            preferred_style=None,
            subject_profiles={},
            total_sessions=0,
            total_diagnoses=0,
            improvement_rate=0.0,
            recurring_mistakes={}
        )
        
        self._cache[new_id] = profile
        self._save_profile(profile)
        
        return profile
    
    def record_diagnosis(
        self,
        student_id: str,
        diagnosis: Any,  # Diagnosis object
        effectiveness_score: float,
        style_used: LearningStyle
    ) -> StudentProfile:
        """
        Record a diagnosis and its effectiveness.
        
        Args:
            student_id: Student identifier
            diagnosis: The diagnosis that was provided
            effectiveness_score: How effective the teaching was (0.0-1.0)
            style_used: Which teaching style was used
            
        Returns:
            Updated StudentProfile
        """
        profile = self.get_or_create_profile(student_id)
        profile.total_diagnoses += 1
        profile.updated_at = datetime.now()
        
        # Update style preference
        if style_used not in profile.style_preferences:
            profile.style_preferences[style_used] = LearningStylePreference(
                style=style_used,
                effectiveness_score=effectiveness_score,
                usage_count=1,
                last_used=datetime.now(),
                avg_improvement=effectiveness_score
            )
        else:
            pref = profile.style_preferences[style_used]
            # Update running average
            total_score = pref.effectiveness_score * pref.usage_count
            pref.usage_count += 1
            pref.effectiveness_score = (total_score + effectiveness_score) / pref.usage_count
            pref.last_used = datetime.now()
            pref.avg_improvement = (pref.avg_improvement + effectiveness_score) / 2
        
        # Update recurring mistakes tracking
        mistake_type = diagnosis.mistake_analysis.mistake_type
        mistake_key = mistake_type.value
        if mistake_key not in profile.recurring_mistakes:
            profile.recurring_mistakes[mistake_key] = 0
        profile.recurring_mistakes[mistake_key] += 1
        
        # Update subject profile
        subject = diagnosis.subject.value
        if subject not in profile.subject_profiles:
            profile.subject_profiles[subject] = {
                "sessions": 0,
                "topics_covered": [],
                "common_mistakes": {},
                "avg_effectiveness": 0.0
            }
        
        subj_profile = profile.subject_profiles[subject]
        subj_profile["sessions"] += 1
        
        # Update improvement rate
        profile.improvement_rate = self._calculate_improvement_rate(profile)
        
        # Update preferred style
        profile.preferred_style = self._calculate_preferred_style(profile)
        
        # Save updated profile
        self._save_profile(profile)
        
        return profile
    
    def get_recommended_style(
        self,
        student_id: str,
        subject: Optional[Subject] = None,
        mistake_type: Optional[MistakeType] = None
    ) -> LearningStyle:
        """
        Get the recommended teaching style for a student.
        
        Args:
            student_id: Student identifier
            subject: Optional subject context
            mistake_type: Optional mistake type context
            
        Returns:
            Recommended LearningStyle
        """
        profile = self.get_or_create_profile(student_id)
        
        # If we have subject-specific data, use it
        if subject and subject.value in profile.subject_profiles:
            subj_profile = profile.subject_profiles[subject.value]
            # Could add subject-specific logic here
        
        # If we have mistake type context, adjust
        if mistake_type:
            # Some styles work better for certain mistake types
            return self._adjust_for_mistake_type(
                profile.preferred_style, mistake_type
            )
        
        # Return overall preferred style, or default
        return profile.preferred_style or LearningStyle.STEP_BY_STEP
    
    def get_learning_style_summary(self, student_id: str) -> Dict[str, Any]:
        """
        Get a summary of the student's learning style profile.
        
        Args:
            student_id: Student identifier
            
        Returns:
            Dictionary with learning style insights
        """
        profile = self.get_or_create_profile(student_id)
        
        # Sort styles by effectiveness
        sorted_styles = sorted(
            profile.style_preferences.items(),
            key=lambda x: x[1].effectiveness_score,
            reverse=True
        )
        
        return {
            "student_id": student_id,
            "preferred_style": profile.preferred_style.value if profile.preferred_style else "none",
            "total_sessions": profile.total_sessions,
            "total_diagnoses": profile.total_diagnoses,
            "improvement_rate": profile.improvement_rate,
            "style_rankings": [
                {
                    "style": style.value,
                    "effectiveness": pref.effectiveness_score,
                    "usage_count": pref.usage_count,
                    "avg_improvement": pref.avg_improvement
                }
                for style, pref in sorted_styles
            ],
            "recurring_mistakes": profile.recurring_mistakes,
            "subject_breakdown": profile.subject_profiles
        }
    
    def analyze_learning_patterns(
        self,
        student_id: str
    ) -> Dict[str, Any]:
        """
        Analyze learning patterns and provide insights.
        
        Args:
            student_id: Student identifier
            
        Returns:
            Dictionary with pattern analysis and recommendations
        """
        profile = self.get_or_create_profile(student_id)
        
        insights = []
        recommendations = []
        
        # Analyze style effectiveness
        if profile.style_preferences:
            best_style = max(
                profile.style_preferences.items(),
                key=lambda x: x[1].effectiveness_score
            )
            worst_style = min(
                profile.style_preferences.items(),
                key=lambda x: x[1].effectiveness_score
            )
            
            insights.append(
                f"Student learns best with {best_style[0].value} approach "
                f"(effectiveness: {best_style[1].effectiveness_score:.2f})"
            )
            
            if best_style[1].effectiveness_score > 0.8:
                recommendations.append(
                    f"Continue using {best_style[0].value} mode as primary teaching style"
                )
        
        # Analyze recurring mistakes
        if profile.recurring_mistakes:
            most_common = max(
                profile.recurring_mistakes.items(),
                key=lambda x: x[1]
            )
            insights.append(
                f"Most common mistake type: {most_common[0]} ({most_common[1]} occurrences)"
            )
            recommendations.append(
                f"Focus on addressing {most_common[0]} through targeted exercises"
            )
        
        # Analyze improvement trend
        if profile.improvement_rate > 0.7:
            insights.append("Student showing strong improvement trajectory")
        elif profile.improvement_rate < 0.4:
            insights.append("Student may need adjusted teaching approach")
            recommendations.append("Consider trying alternative teaching styles")
        
        return {
            "insights": insights,
            "recommendations": recommendations,
            "confidence": self._calculate_confidence(profile)
        }
    
    def _calculate_preferred_style(
        self,
        profile: StudentProfile
    ) -> Optional[LearningStyle]:
        """Calculate the student's preferred learning style"""
        if not profile.style_preferences:
            return None
        
        # Weight by both effectiveness and usage
        scored_styles = {}
        for style, pref in profile.style_preferences.items():
            # Effectiveness weighted more heavily
            score = (pref.effectiveness_score * 0.7) + (
                min(pref.usage_count / 10, 1.0) * 0.3
            )
            scored_styles[style] = score
        
        if not scored_styles:
            return None
        
        return max(scored_styles.keys(), key=lambda x: scored_styles[x])
    
    def _calculate_improvement_rate(self, profile: StudentProfile) -> float:
        """Calculate overall improvement rate"""
        if not profile.style_preferences:
            return 0.0
        
        # Average of all style effectiveness scores
        total = sum(
            pref.effectiveness_score for pref in profile.style_preferences.values()
        )
        return total / len(profile.style_preferences)
    
    def _adjust_for_mistake_type(
        self,
        preferred: Optional[LearningStyle],
        mistake_type: MistakeType
    ) -> LearningStyle:
        """Adjust recommended style based on mistake type"""
        
        # Some mistake types benefit from specific approaches
        adjustments = {
            MistakeType.CONCEPTUAL_FLAW: LearningStyle.CONCEPTUAL,
            MistakeType.PROCEDURAL_MISTAKE: LearningStyle.STEP_BY_STEP,
            MistakeType.CARELESS_ERROR: LearningStyle.PRACTICE_BASED,
            MistakeType.MISCONCEPTION: LearningStyle.STORY_BASED,
            MistakeType.KNOWLEDGE_GAP: LearningStyle.STEP_BY_STEP,
            MistakeType.INCORRECT_ASSUMPTION: LearningStyle.CONCEPTUAL
        }
        
        # If student has a strong preferred style, blend with adjustment
        if preferred:
            # For now, prefer the adjustment for specific mistake types
            return adjustments.get(mistake_type, preferred)
        
        return adjustments.get(mistake_type, LearningStyle.STEP_BY_STEP)
    
    def _calculate_confidence(self, profile: StudentProfile) -> float:
        """Calculate confidence in recommendations (0.0-1.0)"""
        # Based on amount of data available
        data_points = profile.total_diagnoses
        
        if data_points == 0:
            return 0.0
        elif data_points < 5:
            return 0.3
        elif data_points < 10:
            return 0.6
        elif data_points < 20:
            return 0.8
        else:
            return 0.95
    
    def _save_profile(self, profile: StudentProfile) -> None:
        """Save profile to disk"""
        filepath = os.path.join(self.storage_path, f"{profile.student_id}.json")
        
        with open(filepath, 'w') as f:
            json.dump(profile.to_dict(), f, indent=2)
    
    def _load_profile(self, student_id: str) -> Optional[StudentProfile]:
        """Load profile from disk"""
        filepath = os.path.join(self.storage_path, f"{student_id}.json")
        
        if not os.path.exists(filepath):
            return None
        
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            # Reconstruct StudentProfile from dict
            profile = StudentProfile(
                student_id=data["student_id"],
                created_at=datetime.fromisoformat(data["created_at"]),
                updated_at=datetime.fromisoformat(data["updated_at"]),
                style_preferences=self._reconstruct_style_preferences(data),
                preferred_style=self._reconstruct_preferred_style(data),
                subject_profiles=data.get("subject_profiles", {}),
                total_sessions=data.get("total_sessions", 0),
                total_diagnoses=data.get("total_diagnoses", 0),
                improvement_rate=data.get("improvement_rate", 0.0),
                recurring_mistakes=self._reconstruct_recurring_mistakes(data)
            )
            
            return profile
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading profile: {e}")
            return None
    
    def _reconstruct_style_preferences(
        self,
        data: Dict[str, Any]
    ) -> Dict[LearningStyle, LearningStylePreference]:
        """Reconstruct style preferences from dict"""
        prefs = {}
        style_prefs = data.get("style_preferences", {})
        
        for style_str, pref_data in style_prefs.items():
            try:
                style = LearningStyle(style_str)
                prefs[style] = LearningStylePreference(
                    style=style,
                    effectiveness_score=pref_data.get("effectiveness_score", 0.0),
                    usage_count=pref_data.get("usage_count", 0),
                    last_used=datetime.fromisoformat(pref_data.get("last_used", datetime.now().isoformat())),
                    avg_improvement=pref_data.get("avg_improvement", 0.0)
                )
            except ValueError:
                continue
        
        return prefs
    
    def _reconstruct_preferred_style(
        self,
        data: Dict[str, Any]
    ) -> Optional[LearningStyle]:
        """Reconstruct preferred style from dict"""
        preferred_str = data.get("preferred_style")
        if preferred_str:
            try:
                return LearningStyle(preferred_str)
            except ValueError:
                pass
        return None
    
    def _reconstruct_recurring_mistakes(
        self,
        data: Dict[str, Any]
    ) -> Dict[str, int]:
        """Reconstruct recurring mistakes from dict"""
        return data.get("recurring_mistakes", {})
    
    def reset_profile(self, student_id: str) -> bool:
        """
        Reset a student's profile (clear history).
        
        Args:
            student_id: Student identifier
            
        Returns:
            True if successful
        """
        filepath = os.path.join(self.storage_path, f"{student_id}.json")
        
        if os.path.exists(filepath):
            os.remove(filepath)
        
        if student_id in self._cache:
            del self._cache[student_id]
        
        return True
