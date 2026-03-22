"""
Concept-Doctor AI Tutor - Example Usage & Test Cases
Demonstrates how to use the Concept-Doctor system
"""

import json
from concept_doctor import ConceptDoctor, create_concept_doctor
from concept_doctor_models import Subject, LearningStyle, MistakeType


def example_physics_diagnosis():
    """Example: Physics mistake diagnosis"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Physics - Newton's Second Law")
    print("="*60)
    
    # Create Concept-Doctor (without LLM for demo)
    doctor = create_concept_doctor(llm_client=None)
    
    # Student makes a conceptual error
    question = "What is the force on a 5kg object accelerating at 2m/s²?"
    student_answer = "F = 5 + 2 = 7N"
    correct_answer = "F = ma = 5 × 2 = 10N"
    
    print(f"\n📝 Question: {question}")
    print(f"❌ Student Answer: {student_answer}")
    print(f"✅ Correct Answer: {correct_answer}")
    
    # Get diagnosis
    diagnosis = doctor.diagnose(
        question=question,
        student_answer=student_answer,
        correct_answer=correct_answer,
        subject=Subject.PHYSICS,
        topic="Newton's Second Law",
        student_id="demo_student_001",
        student_level="beginner",
        generate_all_styles=False  # Only generate top 2 recommended styles
    )
    
    print(f"\n🔍 Diagnosis Results:")
    print(f"   Mistake Type: {diagnosis.mistake_analysis.mistake_type.value}")
    print(f"   Confidence: {diagnosis.mistake_analysis.confidence:.2f}")
    print(f"   Severity: {diagnosis.mistake_analysis.severity}")
    print(f"\n💡 Root Cause: {diagnosis.root_cause}")
    print(f"\n📚 Recommended Styles: {[s.value for s in diagnosis.recommended_styles]}")
    print(f"\n🎯 Next Steps:")
    for i, step in enumerate(diagnosis.next_steps, 1):
        print(f"   {i}. {step}")
    
    # Show one remodeled concept
    if diagnosis.remodeled_concepts:
        first_style = list(diagnosis.remodeled_concepts.keys())[0]
        remodeled = diagnosis.remodeled_concepts[first_style]
        print(f"\n📖 {first_style.value.upper()} Explanation Preview:")
        print(f"   {remodeled.content[:300]}...")
        print(f"\n   Key Takeaways: {remodeled.key_takeaways}")
    
    return diagnosis


def example_math_diagnosis():
    """Example: Mathematics - Algebra mistake"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Mathematics - Solving Linear Equations")
    print("="*60)
    
    doctor = create_concept_doctor(llm_client=None)
    
    # Student makes a procedural error
    question = "Solve for x: 2x + 5 = 15"
    student_answer = "2x = 15 + 5 = 20, so x = 10"
    correct_answer = "2x = 15 - 5 = 10, so x = 5"
    
    print(f"\n📝 Question: {question}")
    print(f"❌ Student Answer: {student_answer}")
    print(f"✅ Correct Answer: {correct_answer}")
    
    diagnosis = doctor.diagnose(
        question=question,
        student_answer=student_answer,
        correct_answer=correct_answer,
        subject=Subject.MATHEMATICS,
        topic="Solving Linear Equations",
        student_id="demo_student_002",
        student_level="intermediate"
    )
    
    print(f"\n🔍 Diagnosis Results:")
    print(f"   Mistake Type: {diagnosis.mistake_analysis.mistake_type.value}")
    print(f"   Confidence: {diagnosis.mistake_analysis.confidence:.2f}")
    print(f"\n💡 Root Cause: {diagnosis.root_cause}")
    print(f"\n🎯 Next Steps:")
    for i, step in enumerate(diagnosis.next_steps, 1):
        print(f"   {i}. {step}")
    
    return diagnosis


def example_quick_check():
    """Example: Quick check for instant feedback"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Quick Check - Instant Feedback")
    print("="*60)
    
    doctor = create_concept_doctor(llm_client=None)
    
    question = "What is the derivative of x²?"
    student_answer = "x"
    correct_answer = "2x"
    
    print(f"\n📝 Question: {question}")
    print(f"❌ Student Answer: {student_answer}")
    print(f"✅ Correct Answer: {correct_answer}")
    
    result = doctor.quick_check(
        question=question,
        student_answer=student_answer,
        correct_answer=correct_answer,
        subject=Subject.MATHEMATICS
    )
    
    print(f"\n⚡ Quick Check Results:")
    print(f"   Is Correct: {result['is_correct']}")
    print(f"   Mistake Type: {result['mistake_type']}")
    print(f"   Confidence: {result['confidence']:.2f}")
    print(f"   Severity: {result['severity']}")
    print(f"   💡 Tip: {result['quick_tip']}")
    
    return result


def example_learning_profile():
    """Example: Student learning profile and insights"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Learning Profile & Insights")
    print("="*60)
    
    doctor = create_concept_doctor(llm_client=None)
    student_id = "demo_student_001"
    
    # First, run a few diagnoses to build profile
    print(f"\n📊 Building learning profile for student: {student_id}")
    
    # Simulate multiple interactions
    test_cases = [
        ("What is velocity?", "5 m/s", "5 m/s North", Subject.PHYSICS, "Velocity"),
        ("Solve: 3x = 12", "x = 6", "x = 4", Subject.MATHEMATICS, "Linear Equations"),
    ]
    
    for q, student_ans, correct_ans, subj, topic in test_cases:
        diagnosis = doctor.diagnose(
            question=q,
            student_answer=student_ans,
            correct_answer=correct_ans,
            subject=subj,
            topic=topic,
            student_id=student_id
        )
        
        # Record effectiveness (simulated)
        import random
        effectiveness = random.uniform(0.6, 0.9)
        doctor.record_effectiveness(
            student_id=student_id,
            diagnosis=diagnosis,
            effectiveness_score=effectiveness,
            style_used=LearningStyle.STEP_BY_STEP
        )
    
    # Get summary
    summary = doctor.get_student_summary(student_id)
    
    print(f"\n📈 Learning Profile Summary:")
    print(f"   Total Diagnoses: {summary['total_diagnoses']}")
    print(f"   Preferred Style: {summary['preferred_style']}")
    print(f"   Improvement Rate: {summary['improvement_rate']:.2f}")
    
    if summary['style_rankings']:
        print(f"\n   Style Effectiveness Rankings:")
        for rank in summary['style_rankings']:
            print(f"      - {rank['style']}: {rank['effectiveness']:.2f} (used {rank['usage_count']} times)")
    
    # Get insights
    insights = doctor.get_learning_insights(student_id)
    
    print(f"\n💡 AI-Powered Insights:")
    for insight in insights['insights']:
        print(f"   • {insight}")
    
    print(f"\n🎯 Recommendations:")
    for rec in insights['recommendations']:
        print(f"   • {rec}")
    
    return summary, insights


def example_all_teaching_styles():
    """Example: Generate all 6 teaching styles for one concept"""
    print("\n" + "="*60)
    print("EXAMPLE 5: All 6 Teaching Styles Comparison")
    print("="*60)
    
    doctor = create_concept_doctor(llm_client=None)
    
    question = "Explain photosynthesis"
    student_answer = "Plants eat sunlight"
    correct_answer = "Plants convert light energy into chemical energy through photosynthesis"
    
    print(f"\n📝 Topic: Photosynthesis (Biology)")
    print(f"❌ Student Misconception: {student_answer}")
    
    diagnosis = doctor.diagnose(
        question=question,
        student_answer=student_answer,
        correct_answer=correct_answer,
        subject=Subject.BIOLOGY,
        topic="Photosynthesis",
        student_id="demo_student_003",
        generate_all_styles=True  # Generate ALL 6 styles
    )
    
    print(f"\n🔍 Mistake Type: {diagnosis.mistake_analysis.mistake_type.value}")
    print(f"\n📚 All Teaching Styles Available:")
    
    for style, concept in diagnosis.remodeled_concepts.items():
        print(f"\n   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"   {style.value.upper()}: {concept.key_takeaways[0]}")
        print(f"   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"   Time: {concept.estimated_time_minutes} min")
        print(f"   Preview: {concept.content[:200]}...")
    
    return diagnosis


def run_all_examples():
    """Run all examples"""
    print("\n" + "🔬"*30)
    print(" CONCEPT-DOCTOR AI TUTOR - DEMO")
    print("🔬"*30)
    
    results = {
        "physics": example_physics_diagnosis(),
        "math": example_math_diagnosis(),
        "quick_check": example_quick_check(),
        "learning_profile": example_learning_profile(),
        "all_styles": example_all_teaching_styles()
    }
    
    print("\n" + "="*60)
    print("✅ ALL EXAMPLES COMPLETED")
    print("="*60)
    
    return results


# API Test Examples (for manual testing with curl/Postman)
API_EXAMPLES = """
# Concept-Doctor API Examples

## 1. Full Diagnosis
curl -X POST http://localhost:8000/api/concept-doctor/diagnose \\
  -H "Content-Type: application/json" \\
  -d '{
    "question": "What is the force on a 5kg object accelerating at 2m/s²?",
    "student_answer": "F = 5 + 2 = 7N",
    "correct_answer": "F = ma = 5 × 2 = 10N",
    "subject": "physics",
    "topic": "Newton'\''s Second Law",
    "student_id": "test_student_001",
    "student_level": "beginner"
  }'

## 2. Quick Check
curl -X POST http://localhost:8000/api/concept-doctor/quick-check \\
  -H "Content-Type: application/json" \\
  -d '{
    "question": "What is the derivative of x²?",
    "student_answer": "x",
    "correct_answer": "2x",
    "subject": "mathematics"
  }'

## 3. Get Student Summary
curl http://localhost:8000/api/concept-doctor/student/test_student_001/summary

## 4. Get Learning Insights
curl http://localhost:8000/api/concept-doctor/student/test_student_001/insights

## 5. Record Effectiveness
curl -X POST http://localhost:8000/api/concept-doctor/record-effectiveness \\
  -H "Content-Type: application/json" \\
  -d '{
    "student_id": "test_student_001",
    "diagnosis_id": "diag_abc123",
    "effectiveness_score": 0.85,
    "style_used": "visual"
  }'

## 6. Get Available Learning Styles
curl http://localhost:8000/api/concept-doctor/styles

## 7. Get Mistake Types
curl http://localhost:8000/api/concept-doctor/mistake-types
"""


if __name__ == "__main__":
    # Run all examples
    results = run_all_examples()
    
    # Print API examples
    print("\n" + "="*60)
    print("API USAGE EXAMPLES")
    print("="*60)
    print(API_EXAMPLES)
