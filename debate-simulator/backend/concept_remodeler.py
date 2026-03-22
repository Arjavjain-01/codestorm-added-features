"""
ConceptRemodeler - Dynamic Teaching Style Generator
Re-explains concepts in multiple teaching styles tailored to student needs
"""

from typing import List, Dict, Any, Optional
from concept_doctor_models import (
    LearningStyle, RemodeledConcept, TeachingStyleConfig,
    TEACHING_STYLE_CONFIGS, Subject
)


class ConceptRemodeler:
    """
    Takes a concept and re-explains it in multiple teaching styles.
    
    Supports:
    - Visual Mode (diagrams, flowcharts)
    - Story Mode (narratives, analogies)
    - Step-by-Step Mode (sequential breakdown)
    - Exam Mode (formulas, practice questions)
    - Conceptual Mode (first principles)
    - Practice Mode (worked examples)
    """
    
    # Subject-specific explanation templates
    SUBJECT_TEMPLATES = {
        Subject.PHYSICS: {
            "visual": "Force diagram → Free body diagram → Vector representation",
            "story": "Imagine you're pushing a shopping cart...",
            "step_by_step": "1. Identify forces → 2. Draw diagram → 3. Apply F=ma",
            "exam": "Key Formula: F=ma | Common: inclined planes | Practice: [problem]",
            "conceptual": "From Newton's laws → We derive force relationships",
            "practice": "Example: Block on surface → Your turn: Similar problem"
        },
        Subject.MATHEMATICS: {
            "visual": "Graph → Function visualization → Geometric interpretation",
            "story": "Think of this equation as a recipe...",
            "step_by_step": "1. Simplify → 2. Isolate variable → 3. Solve",
            "exam": "Formula: [equation] | Type: [pattern] | Practice: [question]",
            "conceptual": "From axioms → We build the proof → This reveals",
            "practice": "Worked example → Guided practice → Independent problem"
        },
        Subject.CHEMISTRY: {
            "visual": "Molecular structure → Reaction diagram → Energy profile",
            "story": "Imagine atoms as dancers exchanging partners...",
            "step_by_step": "1. Balance equation → 2. Identify type → 3. Predict products",
            "exam": "Key reactions: [list] | Mechanism: [type] | Practice: [problem]",
            "conceptual": "From electron configuration → Bonding behavior emerges",
            "practice": "Example reaction → Your mechanism → Check answer"
        },
        Subject.BIOLOGY: {
            "visual": "Cell diagram → Process flowchart → System map",
            "story": "Journey through the cell as a bustling city...",
            "step_by_step": "1. Identify structure → 2. Understand function → 3. Connect to system",
            "exam": "Key terms: [list] | Process: [steps] | Practice: [question]",
            "conceptual": "From evolutionary pressure → Adaptation emerges",
            "practice": "Case study → Analyze → Apply to new scenario"
        },
        Subject.COMPUTER_SCIENCE: {
            "visual": "Flowchart → Data structure diagram → Complexity graph",
            "story": "Think of the algorithm as a recipe with ingredients...",
            "step_by_step": "1. Understand problem → 2. Design approach → 3. Implement",
            "exam": "Complexity: O(n) | Pattern: [type] | Practice: [problem]",
            "conceptual": "From computational model → We derive algorithm",
            "practice": "Code example → Modify → Debug challenge"
        }
    }
    
    def __init__(self, llm_client=None):
        """
        Initialize remodeler.
        
        Args:
            llm_client: Optional LLM client for generating explanations.
        """
        self.llm_client = llm_client
        self.configs = TEACHING_STYLE_CONFIGS
    
    def remodel(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        styles: List[LearningStyle],
        mistake_context: Optional[str] = None,
        student_level: str = "intermediate"
    ) -> Dict[LearningStyle, RemodeledConcept]:
        """
        Re-explain a concept in multiple teaching styles.
        
        Args:
            concept: The concept to re-explain
            topic: Broader topic this concept belongs to
            subject: Academic subject
            styles: List of teaching styles to generate
            mistake_context: Context about what mistake was made
            student_level: Student's current level (beginner/intermediate/advanced)
            
        Returns:
            Dictionary mapping LearningStyle → RemodeledConcept
        """
        results = {}
        
        for style in styles:
            if self.llm_client:
                remodeled = self._remodel_with_llm(
                    concept, topic, subject, style, mistake_context, student_level
                )
            else:
                remodeled = self._remodel_rule_based(
                    concept, topic, subject, style, mistake_context, student_level
                )
            
            results[style] = remodeled
        
        return results
    
    def _remodel_with_llm(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        style: LearningStyle,
        mistake_context: Optional[str],
        student_level: str
    ) -> RemodeledConcept:
        """Use LLM to generate styled explanation"""
        
        config = self.configs[style]
        
        # Build context-aware prompt
        context_addition = ""
        if mistake_context:
            context_addition = f"\nSTUDENT'S MISTAKE: {mistake_context}\nAddress this specific misunderstanding in your explanation."
        
        prompt = f"""You are an expert teacher specializing in {config.name.lower()}.

SUBJECT: {subject.value}
TOPIC: {topic}
CONCEPT TO EXPLAIN: {concept}
STUDENT LEVEL: {student_level}
{context_addition}

YOUR TEACHING APPROACH:
{config.system_prompt}

OUTPUT FORMAT: {config.output_format}

Generate a complete explanation that:
1. Directly addresses the concept
2. Uses your teaching style exclusively
3. Includes 2-3 concrete examples
4. Includes 2 practice questions to check understanding
5. Describes any visual aids that would help
6. Lists 3-5 key takeaways
7. Estimates time needed to understand

Respond in JSON format:
{{
    "content": "The main explanation text",
    "examples": ["example 1", "example 2", "example 3"],
    "practice_questions": ["question 1", "question 2"],
    "visual_aids": ["description of visual 1", "description of visual 2"],
    "key_takeaways": ["takeaway 1", "takeaway 2", "takeaway 3"],
    "estimated_time_minutes": 10
}}

Make it engaging, clear, and perfectly suited to {config.name.lower()}."""

        response = self.llm_client.generate(prompt, temperature=0.7)
        
        # Parse JSON response
        import re
        import json
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = json.loads(response)
            
            return RemodeledConcept(
                style=style,
                content=result.get("content", ""),
                examples=result.get("examples", []),
                practice_questions=result.get("practice_questions", []),
                visual_aids=result.get("visual_aids", []),
                key_takeaways=result.get("key_takeaways", []),
                estimated_time_minutes=result.get("estimated_time_minutes", 10)
            )
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Failed to parse LLM response: {e}")
            # Fallback to rule-based
            return self._remodel_rule_based(
                concept, topic, subject, style, mistake_context, student_level
            )
    
    def _remodel_rule_based(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        style: LearningStyle,
        mistake_context: Optional[str],
        student_level: str
    ) -> RemodeledConcept:
        """Generate styled explanation using templates (fallback)"""
        
        config = self.configs[style]
        templates = self.SUBJECT_TEMPLATES.get(subject, {})
        template = templates.get(style.value, "")
        
        # Generate content based on style
        content_generators = {
            LearningStyle.VISUAL: self._generate_visual_content,
            LearningStyle.STORY_BASED: self._generate_story_content,
            LearningStyle.STEP_BY_STEP: self._generate_step_by_step_content,
            LearningStyle.EXAM_ORIENTED: self._generate_exam_content,
            LearningStyle.CONCEPTUAL: self._generate_conceptual_content,
            LearningStyle.PRACTICE_BASED: self._generate_practice_content
        }
        
        generator = content_generators.get(style, self._generate_step_by_step_content)
        
        return generator(
            concept=concept,
            topic=topic,
            subject=subject,
            config=config,
            mistake_context=mistake_context,
            student_level=student_level
        )
    
    def _generate_visual_content(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        config: TeachingStyleConfig,
        mistake_context: Optional[str],
        student_level: str
    ) -> RemodeledConcept:
        """Generate visual-mode explanation"""
        
        content = f"""## Visual Explanation: {concept}

### Visual Overview
Imagine a diagram showing the key components of **{concept}**:

```
[Main Concept: {topic}]
        |
        ├──→ Component A (Input/Cause)
        |       └──→ Effect A1
        |
        ├──→ Component B (Process)
        |       └──→ Transformation
        |
        └──→ Component C (Output/Result)
```

### Visual Breakdown

**Figure 1: Relationship Map**
- Arrows show cause-and-effect relationships
- Boxes represent key components
- Colors indicate different categories

**Figure 2: Before/After Comparison**
- Left side: Initial state
- Right side: After applying {concept}

**Key Visual Patterns to Notice:**
1. The flow from input to output
2. How components interact
3. Where transformations occur"""

        return RemodeledConcept(
            style=LearningStyle.VISUAL,
            content=content,
            examples=[
                f"See how {concept} creates a visual pattern in the diagram above",
                f"Notice the relationship between components when visualized",
                f"Compare the before/after states visually"
            ],
            practice_questions=[
                f"Draw a diagram showing how {concept} works in your own words",
                f"Label the key components in a visual representation of {topic}"
            ],
            visual_aids=[
                "Flowchart showing the process",
                "Concept map with connections",
                "Before/after comparison diagram"
            ],
            key_takeaways=[
                f"Visual structure of {concept}",
                "Component relationships",
                "Input-process-output flow"
            ],
            estimated_time_minutes=8
        )
    
    def _generate_story_content(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        config: TeachingStyleConfig,
        mistake_context: Optional[str],
        student_level: str
    ) -> RemodeledConcept:
        """Generate story-mode explanation"""
        
        content = f"""## Story Explanation: {concept}

### The Story of {concept}

Imagine you're on a journey, and you encounter **{concept}**...

**Chapter 1: The Challenge**
Once upon a time, there was a problem that needed solving. This problem 
was like a locked door, and **{concept}** was the key.

**Chapter 2: The Discovery**
As you explore, you notice something interesting. When you apply {concept}, 
things start to make sense. It's like finding a map in a maze!

**Chapter 3: The Application**
Now you understand! Just like a hero uses their special tool, you can use 
**{concept}** to unlock solutions to similar problems.

### The Moral of the Story
**{concept}** is your tool for understanding **{topic}**. Whenever you see 
a similar challenge, remember this story and apply what you've learned."""

        return RemodeledConcept(
            style=LearningStyle.STORY_BASED,
            content=content,
            examples=[
                f"Like a detective using clues, {concept} helps you solve the mystery",
                f"Think of {concept} as a recipe - follow the steps and you get the result",
                f"Imagine {concept} as a bridge connecting what you know to what you need"
            ],
            practice_questions=[
                f"Write your own story explaining {concept} to a friend",
                f"What real-life situation reminds you of {concept}? Why?"
            ],
            visual_aids=[
                "Story storyboard with key scenes",
                "Character map showing relationships",
                "Journey timeline"
            ],
            key_takeaways=[
                f"Understanding {concept} through narrative",
                "Real-world connections",
                "Memorable mental model"
            ],
            estimated_time_minutes=10
        )
    
    def _generate_step_by_step_content(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        config: TeachingStyleConfig,
        mistake_context: Optional[str],
        student_level: str
    ) -> RemodeledConcept:
        """Generate step-by-step explanation"""
        
        content = f"""## Step-by-Step Explanation: {concept}

### Understanding {concept} One Step at a Time

**Step 1: Foundation**
First, let's understand what we're working with.
- What is {concept}? It's a way to understand {topic}.
- Why do we need it? It helps us solve problems systematically.

**Step 2: Building on Step 1**
Now that we know the basics, let's go deeper.
- The key principle is: [fundamental rule]
- This means: [explanation in simple terms]

**Step 3: Application**
Let's see how to use what we've learned.
- Identify when to apply {concept}
- Follow the procedure carefully
- Check your work at each step

**Step 4: Verification**
Always verify your understanding:
- Does the answer make sense?
- Can you explain each step?
- Would it work for similar problems?

### Summary of Steps
1. Understand the foundation
2. Learn the key principle
3. Apply the procedure
4. Verify your work"""

        return RemodeledConcept(
            style=LearningStyle.STEP_BY_STEP,
            content=content,
            examples=[
                f"Step-by-step walkthrough of {concept} with numbered instructions",
                f"Guided example showing each transition clearly",
                f"Practice problem with step hints"
            ],
            practice_questions=[
                f"List the steps to apply {concept} in order",
                f"Solve this problem showing each step explicitly"
            ],
            visual_aids=[
                "Numbered flowchart",
                "Step checklist",
                "Progress tracker"
            ],
            key_takeaways=[
                f"Sequential understanding of {concept}",
                "Clear procedure to follow",
                "Verification method"
            ],
            estimated_time_minutes=12
        )
    
    def _generate_exam_content(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        config: TeachingStyleConfig,
        mistake_context: Optional[str],
        student_level: str
    ) -> RemodeledConcept:
        """Generate exam-oriented explanation"""
        
        content = f"""## Exam Mode: {concept}

### 📝 Key Formula / Rule
```
{concept.upper()}
[Relevant formula or rule for {topic}]
```

### 🎯 What Examiners Look For
- ✓ Correct application of {concept}
- ✓ Clear working shown
- ✓ Proper units/notation
- ✓ Logical reasoning

### ⚡ Quick-Solving Technique
1. Identify the question type (usually takes form X)
2. Recall the relevant formula/rule
3. Substitute values carefully
4. Check answer against common traps

### 🚫 Common Mistakes to Avoid
- Forgetting to [common step]
- Confusing {concept} with similar concept
- Not showing working clearly
- Running out of time on this type

### 📊 Marking Scheme Insights
- Method marks: Show your approach
- Accuracy marks: Get the calculation right
- Quality marks: Clear explanation"""

        return RemodeledConcept(
            style=LearningStyle.EXAM_ORIENTED,
            content=content,
            examples=[
                f"Past exam question using {concept} with model answer",
                f"Typical exam pattern with step-by-step solution",
                f"Mark scheme breakdown for {topic} questions"
            ],
            practice_questions=[
                f"Exam-style question on {concept} (5 marks)",
                f"Timed practice: Solve in 3 minutes"
            ],
            visual_aids=[
                "Formula sheet layout",
                "Mark scheme annotations",
                "Time allocation pie chart"
            ],
            key_takeaways=[
                f"Essential formula for {concept}",
                "Exam technique for this topic",
                "Common traps to avoid"
            ],
            estimated_time_minutes=15
        )
    
    def _generate_conceptual_content(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        config: TeachingStyleConfig,
        mistake_context: Optional[str],
        student_level: str
    ) -> RemodeledConcept:
        """Generate conceptual/first-principles explanation"""
        
        content = f"""## Conceptual Understanding: {concept}

### First Principles Approach

**Fundamental Question:** What is {concept} at its core?

Let's derive our understanding from basic principles:

**Axiom 1: Foundation**
Starting from what we know for certain about {topic}...

**Axiom 2: Building Block**
We can observe that...

**Derivation:**
From these axioms, we can logically derive {concept}:
1. If [axiom 1] is true, and
2. If [axiom 2] is true,
3. Then {concept} must...

**Conclusion:**
Therefore, {concept} is fundamentally...

### Why This Matters
Understanding {concept} from first principles means:
- You can derive it when needed
- You understand when and why it applies
- You can adapt it to new situations
- You see connections to other concepts

### Deep Questions to Ponder
- Why does {concept} work this way and not another?
- What would happen if the underlying axioms were different?
- How does {concept} connect to broader principles?"""

        return RemodeledConcept(
            style=LearningStyle.CONCEPTUAL,
            content=content,
            examples=[
                f"Derivation of {concept} from fundamental principles",
                f"Proof showing why {concept} must be true",
                f"Connection to broader theoretical framework"
            ],
            practice_questions=[
                f"Derive {concept} starting from first principles",
                f"Explain why {concept} is necessary given the axioms"
            ],
            visual_aids=[
                "Logical derivation tree",
                "Concept hierarchy diagram",
                "Principle connection map"
            ],
            key_takeaways=[
                f"Fundamental nature of {concept}",
                "Derivation from axioms",
                "Deep theoretical understanding"
            ],
            estimated_time_minutes=15
        )
    
    def _generate_practice_content(
        self,
        concept: str,
        topic: str,
        subject: Subject,
        config: TeachingStyleConfig,
        mistake_context: Optional[str],
        student_level: str
    ) -> RemodeledConcept:
        """Generate practice-based explanation"""

        content = f"""## Practice-Based Learning: {concept}

### Learn by Doing

**Example 1: Worked Solution**
Problem: Apply {concept} to solve this...
Solution:
[Complete worked solution showing each step]
Key insight: Notice how {concept} is applied here.

**Example 2: Guided Practice**
Problem: Similar application of {concept}...
Hints:
- Start by identifying...
- Remember that {concept} means...
- Check your work by...

**Your Turn: Practice Problems**
Now you try! Apply what you've learned.

### Pattern Recognition
After working through these examples, notice:
- Problems involving {concept} often have pattern X
- The key step is usually...
- Common variations include..."""

        return RemodeledConcept(
            style=LearningStyle.PRACTICE_BASED,
            content=content,
            examples=[
                f"Fully worked example applying {concept}",
                f"Partially solved problem with hints",
                f"Progressive difficulty sequence"
            ],
            practice_questions=[
                f"Apply {concept} to solve this problem",
                f"Identify the pattern and solve"
            ],
            visual_aids=[
                "Solution pathway diagram",
                "Hint system cards",
                "Progressive difficulty ladder"
            ],
            key_takeaways=[
                f"Hands-on understanding of {concept}",
                "Pattern recognition skills",
                "Problem-solving confidence"
            ],
            estimated_time_minutes=20
        )
    
    def get_recommended_style_for_mistake(
        self,
        mistake_type,
        subject: Subject
    ) -> List[LearningStyle]:
        """
        Recommend teaching styles based on mistake type.
        
        Different mistake types benefit from different teaching approaches.
        """
        from concept_doctor_models import MistakeType
        
        recommendations = {
            MistakeType.CONCEPTUAL_FLAW: [
                LearningStyle.CONCEPTUAL,
                LearningStyle.STEP_BY_STEP,
                LearningStyle.VISUAL
            ],
            MistakeType.PROCEDURAL_MISTAKE: [
                LearningStyle.STEP_BY_STEP,
                LearningStyle.PRACTICE_BASED,
                LearningStyle.VISUAL
            ],
            MistakeType.CARELESS_ERROR: [
                LearningStyle.EXAM_ORIENTED,
                LearningStyle.PRACTICE_BASED
            ],
            MistakeType.MISCONCEPTION: [
                LearningStyle.CONCEPTUAL,
                LearningStyle.STORY_BASED,
                LearningStyle.VISUAL
            ],
            MistakeType.KNOWLEDGE_GAP: [
                LearningStyle.STEP_BY_STEP,
                LearningStyle.CONCEPTUAL
            ],
            MistakeType.INCORRECT_ASSUMPTION: [
                LearningStyle.CONCEPTUAL,
                LearningStyle.STEP_BY_STEP
            ]
        }
        
        return recommendations.get(mistake_type, [
            LearningStyle.STEP_BY_STEP,
            LearningStyle.VISUAL
        ])
