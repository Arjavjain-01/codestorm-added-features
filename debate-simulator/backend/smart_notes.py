"""
Smart Note Uploader - AI-powered note processing for context-aware debates
Extracts key concepts, topics, and arguments from uploaded study materials
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import re
import uuid


@dataclass
class ExtractedConcept:
    """A concept extracted from student notes"""
    name: str
    definition: str
    related_terms: List[str] = field(default_factory=list)
    confidence: float = 0.0
    category: str = ""  # e.g., "formula", "theorem", "principle", "definition"


@dataclass
class NoteAnalysis:
    """Analysis results from uploaded notes"""
    note_id: str
    filename: str
    upload_time: datetime
    word_count: int
    key_concepts: List[ExtractedConcept] = field(default_factory=list)
    potential_debate_topics: List[str] = field(default_factory=list)
    subject_area: str = ""
    difficulty_level: str = "medium"
    summary: str = ""
    questions_raised: List[str] = field(default_factory=list)


class SmartNoteProcessor:
    """
    Processes uploaded student notes to extract debate-relevant content.
    
    Features:
    - Key concept extraction
    - Topic identification
    - Debate prompt generation
    - Subject classification
    - Difficulty assessment
    """
    
    # Subject-specific keywords for classification
    SUBJECT_KEYWORDS = {
        "physics": [
            "force", "energy", "momentum", "velocity", "acceleration", "mass",
            "gravity", "electromagnetic", "quantum", "relativity", "thermodynamics",
            "newton", "einstein", "planck", "maxwell", "f=ma", "kinetic", "potential"
        ],
        "mathematics": [
            "theorem", "proof", "equation", "function", "derivative", "integral",
            "algebra", "geometry", "calculus", "matrix", "vector", "polynomial",
            "pythagoras", "euclid", "fermat", "axiom", "lemma", "corollary"
        ],
        "biology": [
            "cell", "dna", "protein", "enzyme", "organism", "evolution", "species",
            "natural selection", "mutation", "gene", "chromosome", "metabolism",
            "darwin", "ecosystem", "photosynthesis", "mitochondria", "ribosome"
        ],
        "chemistry": [
            "atom", "molecule", "bond", "electron", "proton", "neutron", "reaction",
            "catalyst", "oxidation", "reduction", "acid", "base", "compound",
            "periodic", "valence", "orbital", "enthalpy", "entropy"
        ],
        "computer_science": [
            "algorithm", "data structure", "complexity", "recursion", "iteration",
            "object-oriented", "function", "variable", "loop", "array", "tree",
            "graph", "sorting", "searching", "dynamic programming", "big-o"
        ],
        "philosophy": [
            "ethics", "metaphysics", "epistemology", "logic", "existence", "knowledge",
            "reality", "truth", "morality", "consciousness", "free will", "determinism",
            "plato", "aristotle", "kant", "nietzsche", "descartes", "socrates"
        ]
    }
    
    # Concept patterns for extraction
    CONCEPT_PATTERNS = [
        r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:is|refers to|means|defined as)\s+([^.]+)',
        r'\b(?:The|A)\s+([a-z]+(?:\s+[a-z]+)*)\s+(?:is|are)\s+([^.]+)',
        r'\b([A-Z][a-z]+\'?[sS]?\s+(?:Law|Theorem|Principle|Rule|Equation))\s+(?:states|describes|explains)',
    ]
    
    def __init__(self):
        self.stored_notes: Dict[str, NoteAnalysis] = {}
        self.student_notes: Dict[str, List[str]] = {}  # student_id -> [note_ids]
    
    def process_text(
        self,
        text: str,
        filename: str = "uploaded_notes.txt",
        student_id: Optional[str] = None
    ) -> NoteAnalysis:
        """
        Process uploaded text and extract debate-relevant information.
        
        Args:
            text: The text content of the notes
            filename: Original filename
            student_id: Optional student ID for tracking
            
        Returns:
            NoteAnalysis with extracted information
        """
        note_id = f"note_{uuid.uuid4().hex[:8]}"
        
        # Basic analysis
        word_count = len(text.split())
        
        # Classify subject
        subject = self._classify_subject(text)
        
        # Extract concepts
        concepts = self._extract_concepts(text, subject)
        
        # Identify debate topics
        debate_topics = self._identify_debate_topics(text, subject, concepts)
        
        # Generate summary
        summary = self._generate_summary(text, concepts)
        
        # Extract questions
        questions = self._extract_questions(text)
        
        # Assess difficulty
        difficulty = self._assess_difficulty(text, concepts)
        
        # Create analysis result
        analysis = NoteAnalysis(
            note_id=note_id,
            filename=filename,
            upload_time=datetime.now(),
            word_count=word_count,
            key_concepts=concepts,
            potential_debate_topics=debate_topics[:10],
            subject_area=subject,
            difficulty_level=difficulty,
            summary=summary,
            questions_raised=questions
        )
        
        # Store analysis
        self.stored_notes[note_id] = analysis
        
        if student_id:
            if student_id not in self.student_notes:
                self.student_notes[student_id] = []
            self.student_notes[student_id].append(note_id)
        
        return analysis
    
    def _classify_subject(self, text: str) -> str:
        """Classify the subject area of the text"""
        text_lower = text.lower()
        scores = {}
        
        for subject, keywords in self.SUBJECT_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword.lower() in text_lower)
            scores[subject] = score
        
        if not scores or max(scores.values()) == 0:
            return "philosophy"  # Default fallback
        
        return max(scores, key=scores.get)
    
    def _extract_concepts(self, text: str, subject: str) -> List[ExtractedConcept]:
        """Extract key concepts from text"""
        concepts = []
        
        # Try pattern matching
        for pattern in self.CONCEPT_PATTERNS:
            matches = re.finditer(pattern, text, re.MULTILINE)
            for match in matches:
                try:
                    concept_name = match.group(1).strip()
                    definition = match.group(2).strip()
                    
                    # Clean up
                    if len(concept_name) > 3 and len(concept_name) < 100:
                        concepts.append(ExtractedConcept(
                            name=concept_name,
                            definition=definition,
                            confidence=0.8,
                            category=self._categorize_concept(concept_name, subject)
                        ))
                except (IndexError, AttributeError):
                    continue
        
        # Extract bold/capitalized terms
        capitalized_terms = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', text)
        term_counts = {}
        for term in capitalized_terms:
            if len(term) > 3 and len(term) < 50:
                term_counts[term] = term_counts.get(term, 0) + 1
        
        # Add frequent terms as concepts
        for term, count in sorted(term_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            if count >= 2 and not any(c.name == term for c in concepts):
                concepts.append(ExtractedConcept(
                    name=term,
                    definition=f"Key term in {subject}",
                    confidence=0.6,
                    category="term"
                ))
        
        return concepts[:15]  # Limit to top 15 concepts
    
    def _categorize_concept(self, concept_name: str, subject: str) -> str:
        """Categorize a concept based on its name"""
        name_lower = concept_name.lower()
        
        if any(word in name_lower for word in ["law", "principle", "rule"]):
            return "principle"
        elif any(word in name_lower for word in ["theorem", "lemma", "corollary"]):
            return "theorem"
        elif any(word in name_lower for word in ["equation", "formula"]):
            return "formula"
        elif any(word in name_lower for word in ["definition", "concept"]):
            return "definition"
        else:
            return "concept"
    
    def _identify_debate_topics(
        self,
        text: str,
        subject: str,
        concepts: List[ExtractedConcept]
    ) -> List[str]:
        """Identify potential debate topics from the text"""
        topics = []
        
        # Use concept names as topics
        for concept in concepts:
            if concept.confidence > 0.7:
                topics.append(concept.name)
        
        # Look for controversial/comparative language
        debate_indicators = [
            r"versus", r"vs\.", r"compared to", r"in contrast",
            r"however", r"on the other hand", r"debate", r"controversy",
            r"argue", r"claim", r"theory", r"hypothesis"
        ]
        
        for indicator in debate_indicators:
            matches = re.finditer(indicator, text, re.IGNORECASE)
            for match in matches:
                # Get surrounding context
                start = max(0, match.start() - 50)
                end = min(len(text), match.end() + 50)
                context = text[start:end].strip()
                
                # Clean and add as potential topic
                topic = re.sub(r'\s+', ' ', context)
                if len(topic) > 20 and len(topic) < 200:
                    topics.append(f"Debate: {topic}")
        
        # Generate topics from subject-specific prompts
        subject_prompts = {
            "physics": ["The nature of light", "Quantum vs classical mechanics", "Determinism in physics"],
            "mathematics": ["Proof methods", "Applied vs pure mathematics", "Infinity in math"],
            "biology": ["Nature vs nurture", "Evolution mechanisms", "Ethics in genetic engineering"],
            "chemistry": ["Chemical bond theories", "Green chemistry", "Molecular modeling approaches"],
            "computer_science": ["AI ethics", "Algorithm efficiency trade-offs", "Centralized vs distributed systems"],
            "philosophy": ["Free will vs determinism", "Ethical frameworks", "Mind-body problem"]
        }
        
        topics.extend(subject_prompts.get(subject, []))
        
        # Remove duplicates while preserving order
        seen = set()
        unique_topics = []
        for topic in topics:
            if topic not in seen and len(topic) > 10:
                seen.add(topic)
                unique_topics.append(topic)
        
        return unique_topics
    
    def _generate_summary(self, text: str, concepts: List[ExtractedConcept]) -> str:
        """Generate a brief summary of the notes"""
        # Simple extractive summary - first few sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        if not sentences:
            return "Notes uploaded successfully."
        
        # Take first 2-3 sentences
        summary_sentences = sentences[:3]
        summary = '. '.join(summary_sentences) + '.'
        
        # Add concept count
        if concepts:
            summary += f" Key concepts identified: {', '.join(c.name for c in concepts[:5])}."
        
        return summary
    
    def _extract_questions(self, text: str) -> List[str]:
        """Extract questions from the text"""
        questions = []
        
        # Look for question marks
        question_matches = re.finditer(r'([^?]+\?)', text)
        for match in question_matches:
            question = match.group(1).strip()
            if len(question) > 10 and len(question) < 200:
                questions.append(question)
        
        # Look for question words at start of sentences
        question_words = ["What", "How", "Why", "When", "Where", "Which", "Who", "Is", "Are", "Does", "Do"]
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            for qw in question_words:
                if sentence.startswith(qw + " "):
                    if len(sentence) > 10 and len(sentence) < 200:
                        questions.append(sentence + "?")
                    break
        
        return questions[:10]
    
    def _assess_difficulty(self, text: str, concepts: List[ExtractedConcept]) -> str:
        """Assess the difficulty level of the notes"""
        # Simple heuristics
        avg_word_length = sum(len(word) for word in text.split()) / len(text.split())
        concept_count = len(concepts)
        
        # Technical term density
        technical_terms = sum(1 for c in concepts if c.category in ["theorem", "principle", "formula"])
        
        score = 0
        
        # Longer words = more technical
        if avg_word_length > 6:
            score += 1
        if avg_word_length > 8:
            score += 1
        
        # More concepts = more complex
        if concept_count > 10:
            score += 1
        if concept_count > 20:
            score += 1
        
        # More technical terms = harder
        if technical_terms > 5:
            score += 1
        if technical_terms > 10:
            score += 1
        
        if score >= 5:
            return "expert"
        elif score >= 3:
            return "hard"
        elif score >= 1:
            return "medium"
        else:
            return "easy"
    
    def generate_debate_prompts(self, note_id: str) -> List[Dict]:
        """Generate debate prompts from analyzed notes"""
        if note_id not in self.stored_notes:
            return []
        
        analysis = self.stored_notes[note_id]
        prompts = []
        
        for topic in analysis.potential_debate_topics[:5]:
            prompt = {
                "topic": topic,
                "opening_question": self._generate_opening_question(topic, analysis.subject_area),
                "difficulty": analysis.difficulty_level,
                "related_concepts": [c.name for c in analysis.key_concepts[:3]]
            }
            prompts.append(prompt)
        
        return prompts
    
    def _generate_opening_question(self, topic: str, subject: str) -> str:
        """Generate an engaging opening question for a topic"""
        question_templates = [
            f"What is your position on {topic}?",
            f"How would you defend the claim that {topic}?",
            f"What evidence supports your view of {topic}?",
            f"Can you explain the mechanism behind {topic}?",
            f"What are the implications of {topic}?"
        ]
        
        return question_templates[0]  # Could be more sophisticated
    
    def get_notes_for_student(self, student_id: str) -> List[NoteAnalysis]:
        """Get all notes uploaded by a student"""
        note_ids = self.student_notes.get(student_id, [])
        return [self.stored_notes[nid] for nid in note_ids if nid in self.stored_notes]
    
    def get_context_for_debate(self, student_id: str, subject: str) -> str:
        """Get relevant context from student's notes for a debate"""
        note_ids = self.student_notes.get(student_id, [])
        
        if not note_ids:
            return ""
        
        # Find most relevant notes
        relevant_notes = []
        for note_id in note_ids:
            if note_id in self.stored_notes:
                analysis = self.stored_notes[note_id]
                if analysis.subject_area == subject:
                    relevant_notes.append(analysis)
        
        if not relevant_notes:
            # Return any notes if subject doesn't match
            relevant_notes = [self.stored_notes[nid] for nid in note_ids[:1] if nid in self.stored_notes]
        
        if not relevant_notes:
            return ""
        
        # Build context
        context_parts = []
        for note in relevant_notes:
            context_parts.append(f"From '{note.filename}': {note.summary}")
            for concept in note.key_concepts[:3]:
                context_parts.append(f"- {concept.name}: {concept.definition}")
        
        return "\n".join(context_parts)


# Singleton instance
_note_processor = SmartNoteProcessor()


def get_note_processor() -> SmartNoteProcessor:
    """Get the note processor instance"""
    return _note_processor
