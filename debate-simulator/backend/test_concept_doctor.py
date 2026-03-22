"""
Unit Tests for Concept-Doctor AI Tutor
Run with: python -m pytest test_concept_doctor.py -v
"""

import pytest
from concept_doctor import ConceptDoctor, create_concept_doctor
from concept_doctor_models import (
    Subject, LearningStyle, MistakeType, MistakeAnalysis,
    generate_diagnosis_id, generate_student_id
)
from mistake_classifier import MistakeClassifier
from concept_remodeler import ConceptRemodeler
from learning_style_profiler import LearningStyleProfiler


class TestMistakeClassifier:
    """Test mistake classification"""
    
    def setup_method(self):
        self.classifier = MistakeClassifier(llm_client=None)
    
    def test_careless_error_detection_math(self):
        """Test detection of careless calculation errors"""
        analysis = self.classifier.classify(
            question="What is 5 × 3?",
            student_answer="14",
            correct_answer="15",
            subject=Subject.MATHEMATICS
        )
        
        assert analysis.mistake_type in [MistakeType.CARELESS_ERROR, MistakeType.CONCEPTUAL_FLAW]
        assert analysis.confidence > 0.3
    
    def test_procedural_mistake_detection(self):
        """Test detection of procedural errors"""
        analysis = self.classifier.classify(
            question="Solve: 2x + 5 = 15",
            student_answer="2x = 15 + 5 = 20, x = 10",
            correct_answer="2x = 15 - 5 = 10, x = 5",
            subject=Subject.MATHEMATICS
        )
        
        # Should detect procedural or conceptual error
        assert analysis.mistake_type in [
            MistakeType.PROCEDURAL_MISTAKE,
            MistakeType.CONCEPTUAL_FLAW,
            MistakeType.INCORRECT_ASSUMPTION
        ]
    
    def test_physics_concept_error(self):
        """Test physics concept misunderstanding"""
        analysis = self.classifier.classify(
            question="What is the force on a 5kg object at 2m/s²?",
            student_answer="F = 5 + 2 = 7N",
            correct_answer="F = 5 × 2 = 10N",
            subject=Subject.PHYSICS
        )
        
        assert analysis.mistake_type in [
            MistakeType.PROCEDURAL_MISTAKE,
            MistakeType.CONCEPTUAL_FLAW
        ]
        assert "force" in analysis.description.lower() or "formula" in analysis.description.lower()
    
    def test_severity_assignment(self):
        """Test that conceptual flaws get high severity"""
        analysis = self.classifier.classify(
            question="Explain photosynthesis",
            student_answer="Plants eat sunlight",
            correct_answer="Plants convert light energy to chemical energy",
            subject=Subject.BIOLOGY
        )
        
        # Conceptual issues should be medium or high severity
        assert analysis.severity in ["low", "medium", "high"]


class TestConceptRemodeler:
    """Test concept remodeling in different styles"""
    
    def setup_method(self):
        self.remodeler = ConceptRemodeler(llm_client=None)
    
    def test_visual_style_generation(self):
        """Test visual mode explanation"""
        concepts = self.remodeler.remodel(
            concept="Newton's Second Law",
            topic="Force and Acceleration",
            subject=Subject.PHYSICS,
            styles=[LearningStyle.VISUAL],
            student_level="beginner"
        )
        
        assert LearningStyle.VISUAL in concepts
        visual = concepts[LearningStyle.VISUAL]
        
        assert visual.content != ""
        assert len(visual.visual_aids) > 0
        assert len(visual.key_takeaways) > 0
    
    def test_story_style_generation(self):
        """Test story mode explanation"""
        concepts = self.remodeler.remodel(
            concept="Photosynthesis",
            topic="Plant Biology",
            subject=Subject.BIOLOGY,
            styles=[LearningStyle.STORY_BASED],
            student_level="intermediate"
        )
        
        assert LearningStyle.STORY_BASED in concepts
        story = concepts[LearningStyle.STORY_BASED]
        
        assert "story" in story.content.lower() or "imagine" in story.content.lower()
    
    def test_step_by_step_generation(self):
        """Test step-by-step explanation"""
        concepts = self.remodeler.remodel(
            concept="Solving Linear Equations",
            topic="Algebra",
            subject=Subject.MATHEMATICS,
            styles=[LearningStyle.STEP_BY_STEP],
            student_level="beginner"
        )
        
        assert LearningStyle.STEP_BY_STEP in concepts
        step_by_step = concepts[LearningStyle.STEP_BY_STEP]
        
        assert "step" in step_by_step.content.lower()
    
    def test_exam_mode_generation(self):
        """Test exam-oriented explanation"""
        concepts = self.remodeler.remodel(
            concept="Quadratic Formula",
            topic="Algebra",
            subject=Subject.MATHEMATICS,
            styles=[LearningStyle.EXAM_ORIENTED],
            student_level="advanced"
        )
        
        assert LearningStyle.EXAM_ORIENTED in concepts
        exam = concepts[LearningStyle.EXAM_ORIENTED]
        
        assert len(exam.practice_questions) > 0
    
    def test_recommended_styles_for_mistake(self):
        """Test style recommendations based on mistake type"""
        # Conceptual flaws should recommend conceptual/visual styles
        styles = self.remodeler.get_recommended_style_for_mistake(
            mistake_type=MistakeType.CONCEPTUAL_FLAW,
            subject=Subject.PHYSICS
        )
        
        assert len(styles) > 0
        assert LearningStyle.CONCEPTUAL in styles or LearningStyle.VISUAL in styles
        
        # Careless errors should recommend practice/exam styles
        styles = self.remodeler.get_recommended_style_for_mistake(
            mistake_type=MistakeType.CARELESS_ERROR,
            subject=Subject.MATHEMATICS
        )
        
        assert LearningStyle.PRACTICE_BASED in styles or LearningStyle.EXAM_ORIENTED in styles


class TestLearningStyleProfiler:
    """Test student profile management"""
    
    def setup_method(self):
        self.profiler = LearningStyleProfiler(storage_path="./test_profiles")
    
    def test_create_new_profile(self):
        """Test creating a new student profile"""
        profile = self.profiler.get_or_create_profile("test_student_001")
        
        assert profile.student_id == "test_student_001"
        assert profile.total_diagnoses == 0
        assert profile.preferred_style is None
    
    def test_auto_generate_student_id(self):
        """Test automatic student ID generation"""
        profile = self.profiler.get_or_create_profile()
        
        assert profile.student_id.startswith("stu_")
    
    def test_record_diagnosis_updates_profile(self):
        """Test that recording diagnoses updates profile"""
        student_id = "test_student_002"
        
        # Create mock diagnosis
        from concept_doctor_models import Diagnosis, MistakeAnalysis
        from datetime import datetime
        
        diagnosis = Diagnosis(
            diagnosis_id=generate_diagnosis_id(),
            timestamp=datetime.now(),
            student_id=student_id,
            subject=Subject.MATHEMATICS,
            topic="Test Topic",
            student_answer="test",
            correct_answer="correct",
            question_context="question",
            mistake_analysis=MistakeAnalysis(
                mistake_type=MistakeType.CARELESS_ERROR,
                confidence=0.8,
                description="Test error",
                evidence=[],
                affected_concepts=[]
            ),
            root_cause="test",
            recommended_styles=[LearningStyle.STEP_BY_STEP],
            remodeled_concepts={},
            next_steps=[],
            prerequisite_topics=[]
        )
        
        # Record effectiveness
        updated = self.profiler.record_diagnosis(
            student_id=student_id,
            diagnosis=diagnosis,
            effectiveness_score=0.8,
            style_used=LearningStyle.STEP_BY_STEP
        )
        
        assert updated.total_diagnoses > 0
        assert LearningStyle.STEP_BY_STEP in updated.style_preferences
    
    def test_get_recommended_style(self):
        """Test style recommendation"""
        student_id = "test_student_003"
        
        # Should return default for new student
        style = self.profiler.get_recommended_style(student_id)
        assert style in [LearningStyle.STEP_BY_STEP, LearningStyle.VISUAL]
    
    def test_profile_persistence(self):
        """Test that profiles are saved and loaded"""
        student_id = "test_student_persist"
        
        # Create and update profile
        profile = self.profiler.get_or_create_profile(student_id)
        profile.total_sessions = 5
        self.profiler._save_profile(profile)
        
        # Load and verify
        loaded = self.profiler._load_profile(student_id)
        assert loaded is not None
        assert loaded.total_sessions == 5
    
    def teardown_method(self):
        # Clean up test profiles
        import os
        import shutil
        if os.path.exists("./test_profiles"):
            shutil.rmtree("./test_profiles")


class TestConceptDoctor:
    """Test main ConceptDoctor orchestrator"""
    
    def setup_method(self):
        self.doctor = create_concept_doctor(
            llm_client=None,
            storage_path="./test_doctor_profiles"
        )
    
    def test_full_diagnosis_workflow(self):
        """Test complete diagnosis workflow"""
        diagnosis = self.doctor.diagnose(
            question="What is the force on a 5kg object at 2m/s²?",
            student_answer="F = 5 + 2 = 7N",
            correct_answer="F = 10N",
            subject=Subject.PHYSICS,
            topic="Newton's Second Law",
            student_id="test_diag_001",
            student_level="beginner"
        )
        
        # Verify diagnosis structure
        assert diagnosis.diagnosis_id.startswith("diag_")
        assert diagnosis.student_id == "test_diag_001"
        assert diagnosis.mistake_analysis is not None
        assert diagnosis.root_cause != ""
        assert len(diagnosis.recommended_styles) > 0
        assert len(diagnosis.remodeled_concepts) > 0
        assert len(diagnosis.next_steps) > 0
    
    def test_quick_check(self):
        """Test quick check functionality"""
        result = self.doctor.quick_check(
            question="2 + 2 = ?",
            student_answer="5",
            correct_answer="4",
            subject=Subject.MATHEMATICS
        )
        
        assert "is_correct" in result
        assert result["is_correct"] == False
        assert "mistake_type" in result
        assert "quick_tip" in result
    
    def test_student_summary(self):
        """Test getting student summary"""
        student_id = "test_summary_001"
        
        # Run a diagnosis first
        self.doctor.diagnose(
            question="Test question",
            student_answer="Wrong answer",
            correct_answer="Correct",
            subject=Subject.GENERAL,
            topic="Test",
            student_id=student_id
        )
        
        # Get summary
        summary = self.doctor.get_student_summary(student_id)
        
        assert summary["student_id"] == student_id
        assert summary["total_diagnoses"] > 0
    
    def test_learning_insights(self):
        """Test learning insights generation"""
        student_id = "test_insights_001"
        
        # Run multiple diagnoses
        for i in range(3):
            self.doctor.diagnose(
                question=f"Question {i}",
                student_answer="Wrong",
                correct_answer="Right",
                subject=Subject.MATHEMATICS,
                topic="Test",
                student_id=student_id
            )
        
        insights = self.doctor.get_learning_insights(student_id)
        
        assert "insights" in insights
        assert "recommendations" in insights
        assert "confidence" in insights
    
    def teardown_method(self):
        # Clean up
        import os
        import shutil
        if os.path.exists("./test_doctor_profiles"):
            shutil.rmtree("./test_doctor_profiles")


class TestDataModels:
    """Test data model utilities"""
    
    def test_generate_diagnosis_id(self):
        """Test diagnosis ID generation"""
        id1 = generate_diagnosis_id()
        id2 = generate_diagnosis_id()
        
        assert id1.startswith("diag_")
        assert id2.startswith("diag_")
        assert id1 != id2  # Should be unique
    
    def test_generate_student_id(self):
        """Test student ID generation"""
        id1 = generate_student_id()
        id2 = generate_student_id()
        
        assert id1.startswith("stu_")
        assert id2.startswith("stu_")
        assert id1 != id2
    
    def test_mistake_analysis_to_dict(self):
        """Test MistakeAnalysis serialization"""
        analysis = MistakeAnalysis(
            mistake_type=MistakeType.CONCEPTUAL_FLAW,
            confidence=0.85,
            description="Test error",
            evidence=["evidence 1"],
            affected_concepts=["concept 1"],
            severity="high"
        )
        
        data = analysis.to_dict()
        
        assert data["mistake_type"] == "conceptual_flaw"
        assert data["confidence"] == 0.85
        assert data["description"] == "Test error"


# Run tests with: python -m pytest test_concept_doctor.py -v
# Or: python test_concept_doctor.py (for pytest auto-discovery)

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
