"""
MistakeClassifier - AI-Powered Error Reasoning Engine
Analyzes student answers to classify mistake types and identify root causes
"""

import json
import re
from typing import List, Dict, Any, Optional, Tuple
from concept_doctor_models import (
    MistakeType, MistakeAnalysis, Subject, generate_diagnosis_id
)


class MistakeClassifier:
    """
    Classifies student mistakes using pattern recognition and LLM analysis.
    
    Detects:
    - Conceptual flaws (doesn't understand the idea)
    - Procedural mistakes (wrong steps but understands concept)
    - Careless/calculation errors (simple slips)
    - Misconceptions (active wrong beliefs)
    - Knowledge gaps (missing prerequisites)
    - Incorrect assumptions (made wrong assumptions)
    """
    
    # Subject-specific mistake patterns
    SUBJECT_PATTERNS: Dict[Subject, Dict[MistakeType, List[str]]] = {
        Subject.MATHEMATICS: {
            MistakeType.CARELESS_ERROR: [
                r"sign error", r"arithmetic mistake", r"copied wrong", 
                r"transposition error", r"calculation slip"
            ],
            MistakeType.PROCEDURAL_MISTAKE: [
                r"wrong order", r"skipped step", r"incorrect method",
                r"applied wrong formula", r"sequence error"
            ],
            MistakeType.CONCEPTUAL_FLAW: [
                r"doesn't understand", r"misunderstands", r"confused about",
                r"fundamental error", r"core misconception"
            ],
            MistakeType.INCORRECT_ASSUMPTION: [
                r"assumed incorrectly", r"false premise", r"wrong assumption",
                r"presumed without justification"
            ]
        },
        Subject.PHYSICS: {
            MistakeType.CARELESS_ERROR: [
                r"unit conversion error", r"sign error", r"calculation mistake",
                r"numerical slip"
            ],
            MistakeType.PROCEDURAL_MISTAKE: [
                r"wrong formula selection", r"incorrect substitution",
                r"skipped conversion", r"wrong sequence"
            ],
            MistakeType.CONCEPTUAL_FLAW: [
                r"confuses velocity and acceleration", r"misunderstands force",
                r"doesn't grasp conservation", r"fundamental physics error"
            ],
            MistakeType.MISCONCEPTION: [
                r"thinks heavier objects fall faster", r"believes force is needed",
                r"common misconception about"
            ]
        },
        Subject.CHEMISTRY: {
            MistakeType.CARELESS_ERROR: [
                r"wrong coefficient", r"balancing slip", r"formula typo"
            ],
            MistakeType.PROCEDURAL_MISTAKE: [
                r"wrong reaction mechanism", r"incorrect steps",
                r"misapplied rule"
            ],
            MistakeType.CONCEPTUAL_FLAW: [
                r"doesn't understand bonding", r"confuses equilibrium",
                r"misunderstands thermodynamics"
            ]
        },
        Subject.BIOLOGY: {
            MistakeType.CARELESS_ERROR: [
                r"wrong terminology", r"spelling error in term", r"minor factual slip"
            ],
            MistakeType.PROCEDURAL_MISTAKE: [
                r"wrong sequence in process", r"incorrect classification"
            ],
            MistakeType.CONCEPTUAL_FLAW: [
                r"doesn't understand evolution", r"confuses mitosis and meiosis",
                r"misunderstands natural selection"
            ],
            MistakeType.MISCONCEPTION: [
                r"teleological reasoning", r"thinks evolution is goal-directed"
            ]
        },
        Subject.COMPUTER_SCIENCE: {
            MistakeType.CARELESS_ERROR: [
                r"off-by-one", r"typo in code", r"syntax error", r"semicolon missing"
            ],
            MistakeType.PROCEDURAL_MISTAKE: [
                r"wrong algorithm choice", r"incorrect implementation steps",
                r"misapplied pattern"
            ],
            MistakeType.CONCEPTUAL_FLAW: [
                r"doesn't understand recursion", r"confuses time and space complexity",
                r"misunderstands pointers"
            ]
        }
    }
    
    # General patterns across all subjects
    GENERAL_PATTERNS: Dict[MistakeType, List[str]] = {
        MistakeType.CARELESS_ERROR: [
            r"simple mistake", r"slip", r"accidental", r"careless",
            r"attention error", r"rushed", r"minor error"
        ],
        MistakeType.PROCEDURAL_MISTAKE: [
            r"wrong procedure", r"incorrect method", r"steps out of order",
            r"skipped necessary step", r"applied wrong approach"
        ],
        MistakeType.CONCEPTUAL_FLAW: [
            r"doesn't understand", r"fundamental misunderstanding",
            r"core concept error", r"lacks understanding of"
        ],
        MistakeType.KNOWLEDGE_GAP: [
            r"missing knowledge", r"hasn't learned", r"prerequisite missing",
            r"gap in knowledge", r"never covered"
        ],
        MistakeType.MISCONCEPTION: [
            r"wrong belief", r"incorrect mental model", "thinks incorrectly",
            r"active misconception", r"firmly believes wrong"
        ],
        MistakeType.INCORRECT_ASSUMPTION: [
            r"assumed incorrectly", r"false premise", r"unjustified assumption",
            r"took for granted"
        ]
    }
    
    def __init__(self, llm_client=None):
        """
        Initialize classifier.
        
        Args:
            llm_client: Optional LLM client for advanced analysis.
                       Falls back to rule-based if not provided.
        """
        self.llm_client = llm_client
        self._pattern_cache = {}
    
    def classify(
        self,
        question: str,
        student_answer: str,
        correct_answer: str,
        subject: Subject = Subject.GENERAL,
        context: str = ""
    ) -> MistakeAnalysis:
        """
        Classify the type of mistake in a student's answer.
        
        Args:
            question: The original question/problem
            student_answer: What the student answered
            correct_answer: The correct answer
            subject: Academic subject
            context: Additional context (previous attempts, hints given, etc.)
            
        Returns:
            MistakeAnalysis with classification and reasoning
        """
        # Try LLM-based classification first if available
        if self.llm_client:
            try:
                return self._classify_with_llm(
                    question, student_answer, correct_answer, subject, context
                )
            except Exception as e:
                print(f"LLM classification failed: {e}, falling back to rule-based")
        
        # Fallback to rule-based classification
        return self._classify_rule_based(
            question, student_answer, correct_answer, subject, context
        )
    
    def _classify_with_llm(
        self,
        question: str,
        student_answer: str,
        correct_answer: str,
        subject: Subject,
        context: str
    ) -> MistakeAnalysis:
        """Use LLM for sophisticated mistake classification"""
        
        prompt = f"""You are an expert educational diagnostician. Analyze this student's mistake and classify it.

SUBJECT: {subject.value}
QUESTION: {question}
STUDENT'S ANSWER: {student_answer}
CORRECT ANSWER: {correct_answer}
CONTEXT: {context if context else "None provided"}

Classify the mistake into ONE of these categories:
1. CONCEPTUAL_FLAW - Student doesn't understand the core idea
2. PROCEDURAL_MISTAKE - Student knows the concept but applied wrong steps
3. CARELESS_ERROR - Simple slip, calculation error, attention lapse
4. MISCONCEPTION - Student has an active wrong belief
5. KNOWLEDGE_GAP - Missing prerequisite knowledge
6. INCORRECT_ASSUMPTION - Made a wrong assumption

Respond in JSON format:
{{
    "mistake_type": "one of the six types above",
    "confidence": 0.0-1.0,
    "description": "Clear explanation of what went wrong",
    "evidence": ["specific evidence from answer"],
    "affected_concepts": ["list of concepts misunderstood"],
    "severity": "low|medium|high"
}}

Be precise and evidence-based."""

        response = self.llm_client.generate(prompt, temperature=0.3)
        
        # Parse JSON response
        try:
            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(response)
            
            mistake_type = MistakeType(result.get("mistake_type", "conceptual_flaw"))
            
            return MistakeAnalysis(
                mistake_type=mistake_type,
                confidence=float(result.get("confidence", 0.7)),
                description=result.get("description", "Error in student's answer"),
                evidence=result.get("evidence", []),
                affected_concepts=result.get("affected_concepts", []),
                severity=result.get("severity", "medium")
            )
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Failed to parse LLM response: {e}")
            raise Exception("LLM response parsing failed")
    
    def _classify_rule_based(
        self,
        question: str,
        student_answer: str,
        correct_answer: str,
        subject: Subject,
        context: str
    ) -> MistakeAnalysis:
        """Rule-based classification using pattern matching"""
        
        combined_text = f"{question} {student_answer} {correct_answer} {context}".lower()
        
        # Get subject-specific patterns
        subject_patterns = self.SUBJECT_PATTERNS.get(subject, {})
        
        # Score each mistake type
        scores: Dict[MistakeType, Tuple[int, List[str]]] = {}
        
        for mistake_type in MistakeType:
            score = 0
            evidence = []
            
            # Check general patterns
            patterns = self.GENERAL_PATTERNS.get(mistake_type, [])
            for pattern in patterns:
                if re.search(pattern, combined_text, re.IGNORECASE):
                    score += 2
                    evidence.append(f"Matched pattern: {pattern}")
            
            # Check subject-specific patterns
            subject_pats = subject_patterns.get(mistake_type, [])
            for pattern in subject_pats:
                if re.search(pattern, combined_text, re.IGNORECASE):
                    score += 3  # Subject-specific patterns weighted higher
                    evidence.append(f"Subject pattern: {pattern}")
            
            scores[mistake_type] = (score, evidence)
        
        # Find best match
        best_type = max(scores.keys(), key=lambda x: scores[x][0])
        best_score, best_evidence = scores[best_type]
        
        # Calculate confidence based on score
        if best_score == 0:
            # No pattern matched - default to conceptual flaw with low confidence
            best_type = MistakeType.CONCEPTUAL_FLAW
            confidence = 0.4
            best_evidence = ["No specific error patterns detected"]
        else:
            confidence = min(0.5 + (best_score * 0.15), 0.95)
        
        # Generate description
        description = self._generate_description(
            best_type, student_answer, correct_answer, subject
        )
        
        # Determine severity
        severity = self._determine_severity(best_type, confidence, subject)
        
        return MistakeAnalysis(
            mistake_type=best_type,
            confidence=confidence,
            description=description,
            evidence=best_evidence,
            affected_concepts=self._infer_affected_concepts(best_type, subject),
            severity=severity
        )
    
    def _generate_description(
        self,
        mistake_type: MistakeType,
        student_answer: str,
        correct_answer: str,
        subject: Subject
    ) -> str:
        """Generate human-readable description of the mistake"""
        
        descriptions = {
            MistakeType.CARELESS_ERROR: (
                "This appears to be a careless error or calculation slip. "
                "The student likely understands the concept but made a minor mistake "
                "in execution, such as a sign error, arithmetic mistake, or copying error."
            ),
            MistakeType.PROCEDURAL_MISTAKE: (
                "The student made a procedural error - they seem to understand the "
                "underlying concept but applied the wrong method, formula, or sequence "
                "of steps to solve the problem."
            ),
            MistakeType.CONCEPTUAL_FLAW: (
                "There's a fundamental conceptual misunderstanding here. The student "
                "doesn't grasp the core idea or principle needed to solve this type "
                "of problem correctly."
            ),
            MistakeType.MISCONCEPTION: (
                "The student appears to have an active misconception - a firmly held "
                "but incorrect belief about how this concept works. This needs to be "
                "directly addressed and corrected."
            ),
            MistakeType.KNOWLEDGE_GAP: (
                "This error suggests a gap in prerequisite knowledge. The student "
                "may not have learned or retained the foundational information "
                "needed for this problem."
            ),
            MistakeType.INCORRECT_ASSUMPTION: (
                "The student made an incorrect assumption that led them astray. "
                "They need help identifying unjustified premises and checking "
                "assumptions before proceeding."
            )
        }
        
        return descriptions.get(mistake_type, "An error occurred in the student's answer.")
    
    def _determine_severity(
        self,
        mistake_type: MistakeType,
        confidence: float,
        subject: Subject
    ) -> str:
        """Determine severity of the mistake"""
        
        # Conceptual issues are generally high severity
        if mistake_type in [MistakeType.CONCEPTUAL_FLAW, MistakeType.MISCONCEPTION]:
            return "high"
        
        # Knowledge gaps are medium-high
        if mistake_type == MistakeType.KNOWLEDGE_GAP:
            return "medium" if confidence < 0.7 else "high"
        
        # Procedural and assumption errors are medium
        if mistake_type in [MistakeType.PROCEDURAL_MISTAKE, MistakeType.INCORRECT_ASSUMPTION]:
            return "medium"
        
        # Careless errors are low severity
        return "low"
    
    def _infer_affected_concepts(
        self,
        mistake_type: MistakeType,
        subject: Subject
    ) -> List[str]:
        """Infer which concepts are affected based on mistake type and subject"""
        
        concept_map = {
            Subject.MATHEMATICS: {
                MistakeType.CONCEPTUAL_FLAW: ["algebraic reasoning", "mathematical logic"],
                MistakeType.PROCEDURAL_MISTAKE: ["problem-solving procedure", "formula application"],
                MistakeType.CARELESS_ERROR: ["computational accuracy"]
            },
            Subject.PHYSICS: {
                MistakeType.CONCEPTUAL_FLAW: ["physical principles", "cause-effect relationships"],
                MistakeType.PROCEDURAL_MISTAKE: ["formula selection", "unit conversion"],
                MistakeType.CARELESS_ERROR: ["calculation", "measurement"]
            }
        }
        
        return concept_map.get(subject, {}).get(
            mistake_type,
            ["topic understanding"]
        )
    
    def detect_similar_mistakes(
        self,
        student_answer: str,
        previous_attempts: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """
        Detect if student made similar mistakes in previous attempts.
        
        Args:
            student_answer: Current answer
            previous_attempts: List of previous {answer, analysis} dicts
            
        Returns:
            List of similar mistakes found
        """
        similar = []
        
        for attempt in previous_attempts:
            prev_analysis = attempt.get("analysis", {})
            prev_mistake = prev_analysis.get("mistake_type")
            
            if prev_mistake:
                # Check if mistake types match
                if prev_mistake in str(student_answer).lower():
                    similar.append({
                        "previous_answer": attempt.get("answer"),
                        "mistake_type": prev_mistake,
                        "pattern": "recurring_error"
                    })
        
        return similar
