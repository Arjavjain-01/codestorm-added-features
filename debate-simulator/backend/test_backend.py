"""
Test Script for AI-Powered Peer Debate Simulator
Tests all major backend modules and features

Run: python test_backend.py
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported"""
    print("\n" + "="*60)
    print("TEST 1: Module Imports")
    print("="*60)
    
    modules_to_test = [
        "main",
        "debate_engine",
        "debate_engine_enhanced",
        "ai_personas",
        "scoring",
        "adaptive_difficulty",
        "multi_student_debate",
        "smart_notes",
        "concept_doctor",
        "concept_doctor_models",
        "mistake_classifier",
        "concept_remodeler",
        "learning_style_profiler"
    ]
    
    failed = []
    for module in modules_to_test:
        try:
            __import__(module)
            print(f"✓ {module}")
        except Exception as e:
            print(f"✗ {module}: {str(e)}")
            failed.append(module)
    
    if failed:
        print(f"\n❌ Failed to import: {', '.join(failed)}")
        return False
    else:
        print("\n✅ All modules imported successfully!")
        return True


def test_adaptive_difficulty():
    """Test adaptive difficulty engine"""
    print("\n" + "="*60)
    print("TEST 2: Adaptive Difficulty Engine")
    print("="*60)
    
    try:
        from adaptive_difficulty import get_adaptive_engine, PerformanceLevel
        
        engine = get_adaptive_engine()
        
        # Create a test session
        student_id = "test_student_001"
        session_id = "test_session_001"
        
        engine.register_session(session_id, student_id, "medium")
        print(f"✓ Registered session for {student_id}")
        
        # Simulate performance
        adjustment, reason, config = engine.analyze_performance_and_adjust(
            session_id=session_id,
            argument_score=85,
            argument_quality="excellent",
            fallacies=[],
            evidence_used=True,
            logical_coherence=0.9
        )
        
        print(f"✓ Analyzed performance: {adjustment.value}")
        print(f"  Reason: {reason}")
        print(f"  New config: {config.level}")
        
        # Get student summary
        summary = engine.get_student_summary(student_id)
        print(f"✓ Student summary generated")
        print(f"  Performance level: {summary['performance_level']}")
        print(f"  Average score: {summary['average_score']:.1f}")
        
        # Get personalized hints
        hints = engine.get_personalized_hints(session_id)
        print(f"✓ Generated {len(hints)} personalized hints")
        
        print("\n✅ Adaptive Difficulty Engine working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Adaptive Difficulty Engine failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_multi_student_debate():
    """Test multi-student debate engine"""
    print("\n" + "="*60)
    print("TEST 3: Multi-Student Debate Engine")
    print("="*60)
    
    try:
        from multi_student_debate import get_multi_debate_engine, DebateMode, DebateRole
        
        engine = get_multi_debate_engine()
        
        # Create peer debate
        session = engine.create_debate(
            mode=DebateMode.PEER,
            topic="AI Ethics in Healthcare",
            subject="computer_science",
            difficulty="medium",
            creator_id="student_001",
            creator_name="Alice"
        )
        
        print(f"✓ Created peer debate: {session.session_id}")
        print(f"  Mode: {session.mode.value}")
        print(f"  Topic: {session.topic}")
        print(f"  Participants: {len(session.participants)}")
        
        # Add another student
        participant = engine.join_debate(
            session_id=session.session_id,
            name="Bob",
            role=DebateRole.OPPOSITION,
            student_id="student_002"
        )
        
        print(f"✓ Added participant: {participant.name}")
        
        # Submit argument
        result = engine.submit_argument(
            session_id=session.session_id,
            participant_id=participant.participant_id,
            argument="AI in healthcare improves diagnostic accuracy significantly"
        )
        
        print(f"✓ Submitted argument")
        print(f"  Score: {result.get('argument_score', 0)}")
        print(f"  Current turn: {result.get('current_turn', 'N/A')}")
        
        # Get status
        status = engine.get_debate_status(session.session_id)
        print(f"✓ Debate status retrieved")
        print(f"  Active: {status.get('is_active', False)}")
        print(f"  Round: {status.get('current_round', 0)}/{status.get('max_rounds', 0)}")
        
        print("\n✅ Multi-Student Debate Engine working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Multi-Student Debate Engine failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_smart_notes():
    """Test smart note processor"""
    print("\n" + "="*60)
    print("TEST 4: Smart Note Processor")
    print("="*60)
    
    try:
        from smart_notes import get_note_processor
        
        processor = get_note_processor()
        
        # Sample notes
        sample_notes = """
        Newton's Laws of Motion
        
        1. First Law (Inertia): An object at rest stays at rest unless acted upon by force
        2. Second Law: F = ma (Force equals mass times acceleration)
        3. Third Law: For every action, there is an equal and opposite reaction
        
        Key concepts: inertia, force, acceleration, action-reaction pairs
        
        These laws form the foundation of classical mechanics.
        """
        
        # Process notes
        analysis = processor.process_text(
            text=sample_notes,
            filename="test_physics_notes.txt",
            student_id="test_student_001"
        )
        
        print(f"✓ Processed notes: {analysis.note_id}")
        print(f"  Word count: {analysis.word_count}")
        print(f"  Subject: {analysis.subject_area}")
        print(f"  Difficulty: {analysis.difficulty_level}")
        print(f"  Key concepts: {len(analysis.key_concepts)}")
        
        # Generate debate prompts
        prompts = processor.generate_debate_prompts(analysis.note_id)
        print(f"✓ Generated {len(prompts)} debate prompts")
        
        # Get context for debate
        context = processor.get_context_for_debate("test_student_001", "physics")
        print(f"✓ Generated context for debate")
        print(f"  Context length: {len(context)} chars")
        
        print("\n✅ Smart Note Processor working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Smart Note Processor failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_debate_engine():
    """Test core debate engine"""
    print("\n" + "="*60)
    print("TEST 5: Core Debate Engine")
    print("="*60)
    
    try:
        from debate_engine_enhanced import DebateEngine
        from ai_personas import Subject
        
        engine = DebateEngine(llm_client=None)
        
        # Create debate session
        session = engine.create_session(
            subject=Subject.PHYSICS,
            topic="Newton's Laws of Motion",
            difficulty="medium",
            student_context="Testing debate engine"
        )
        
        print(f"✓ Created debate session: {session.session_id}")
        print(f"  Subject: {session.subject.value}")
        print(f"  Topic: {session.topic}")
        print(f"  State: {session.state.value}")
        
        # Get opening message
        opening = session.messages[0].content
        print(f"✓ Opening message generated")
        print(f"  Length: {len(opening)} chars")
        
        print("\n✅ Core Debate Engine working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Core Debate Engine failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_concept_doctor():
    """Test Concept-Doctor AI Tutor"""
    print("\n" + "="*60)
    print("TEST 6: Concept-Doctor AI Tutor")
    print("="*60)
    
    try:
        from concept_doctor import create_concept_doctor
        from concept_doctor_models import Subject
        
        doctor = create_concept_doctor(llm_client=None, storage_path="./test_profiles")
        
        # Test mistake diagnosis
        diagnosis = doctor.diagnose(
            question="What is the force on a 5kg object at 2m/s²?",
            student_answer="F = 5 + 2 = 7N",
            correct_answer="F = ma = 5 × 2 = 10N",
            subject=Subject.PHYSICS,
            topic="Newton's Second Law",
            student_id="test_student_001"
        )
        
        print(f"✓ Diagnosed mistake: {diagnosis.mistake_analysis.mistake_type.value}")
        print(f"  Confidence: {diagnosis.mistake_analysis.confidence:.1%}")
        print(f"  Root cause: {diagnosis.root_cause[:80]}...")
        print(f"  Recommended styles: {[s.value for s in diagnosis.recommended_styles]}")
        
        # Test quick check
        quick = doctor.quick_check(
            question="What is 2 + 2?",
            student_answer="5",
            correct_answer="4",
            subject=Subject.MATHEMATICS
        )
        
        print(f"✓ Quick check completed")
        print(f"  Mistake type: {quick['mistake_type']}")
        print(f"  Tip: {quick['quick_tip']}")
        
        print("\n✅ Concept-Doctor AI Tutor working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Concept-Doctor AI Tutor failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests and generate report"""
    print("\n" + "="*70)
    print("🧪 AI-POWERED PEER DEBATE SIMULATOR - TEST SUITE")
    print("="*70)
    
    tests = [
        ("Module Imports", test_imports),
        ("Adaptive Difficulty", test_adaptive_difficulty),
        ("Multi-Student Debate", test_multi_student_debate),
        ("Smart Notes", test_smart_notes),
        ("Core Debate Engine", test_debate_engine),
        ("Concept-Doctor", test_concept_doctor)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Test '{name}' crashed: {str(e)}")
            results.append((name, False))
    
    # Generate report
    print("\n" + "="*70)
    print("📊 TEST REPORT")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print("\n" + "-"*70)
    print(f"Total: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    print("="*70)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! System is ready for demo!")
        print("\nNext steps:")
        print("1. Start server: python main.py")
        print("2. Open browser: http://localhost:8000/frontend/demo-ultimate.html")
        print("3. Demo the features!")
    else:
        print("\n⚠️ Some tests failed. Check errors above.")
        print("Try: pip install -r requirements.txt --upgrade")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
