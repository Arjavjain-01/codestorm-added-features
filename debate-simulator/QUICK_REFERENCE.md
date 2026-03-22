# 🚀 Quick Reference Card - AI Debate Simulator

## ⚡ Start Commands

```bash
# Quick Start
cd debate-simulator/backend
python main.py

# Or use batch file (Windows)
start.bat

# Test everything
python test_backend.py
```

## 🌐 URLs (when server running)

| Page | URL |
|------|-----|
| **Main Demo** | http://localhost:8000/frontend/demo-ultimate.html |
| **Classic Demo** | http://localhost:8000/frontend/demo.html |
| **API Docs** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/debate/health |

## 📡 Key API Endpoints

```bash
# Start debate
curl -X POST http://localhost:8000/api/debate/start \
  -H "Content-Type: application/json" \
  -d '{"subject":"physics","topic":"Newtons Laws","difficulty":"medium"}'

# Upload notes
curl -X POST http://localhost:8000/api/notes/upload \
  -F "file=@notes.txt" \
  -F "student_id=student_001"

# Create peer debate
curl -X POST http://localhost:8000/api/multi-debate/create \
  -F "mode=peer" \
  -F "topic=AI Ethics" \
  -F "subject=computer_science" \
  -F "creator_name=Alice"

# Get student profile
curl http://localhost:8000/api/student/student_001/profile
```

## 🎯 Demo Flow (5 minutes)

```
1. Start server (30s)
   → python main.py

2. Open Ultimate Demo (10s)
   → http://localhost:8000/frontend/demo-ultimate.html

3. Setup debate (30s)
   → Select "Solo vs AI"
   → Choose Physics
   → Topic: "Newton's Laws"

4. Voice demo (60s)
   → Click "🎤 Voice Input"
   → Speak: "I believe Newton's First Law..."
   → Show AI response

5. Analytics (60s)
   → Switch to Analytics tab
   → Show real-time stats
   → Point out difficulty meter

6. Smart notes (60s)
   → Upload sample notes
   → Show extracted concepts
   → Start debate with context

7. Multi-student (60s)
   → Open incognito window
   → Create peer debate
   → Two students debate
   → AI moderates
```

## 🎨 Subject Personas

| Subject | Persona | Icon |
|---------|---------|------|
| Physics | Newton | ⚛️ |
| Mathematics | Euclid | ∑ |
| Biology | Darwin | 🧬 |
| Chemistry | Curie | 🧪 |
| CS | Turing | 💻 |
| Philosophy | Socrates | 🏛️ |

## 📊 Difficulty Levels

| Level | Challenge | Hints |
|-------|-----------|-------|
| Easy | 30% | Frequent |
| Medium | 50% | Balanced |
| Hard | 70% | Minimal |
| Expert | 90% | Rare |

## 🩺 Mistake Types (Concept-Doctor)

1. **Conceptual Flaw** - Doesn't understand core idea
2. **Procedural Mistake** - Wrong steps
3. **Careless Error** - Simple slip
4. **Misconception** - Active wrong belief
5. **Knowledge Gap** - Missing prerequisites
6. **Incorrect Assumption** - Made wrong assumption

## 🎯 Teaching Styles

1. **Visual** 📊 - Diagrams, flowcharts
2. **Story-Based** 📖 - Narratives, analogies
3. **Step-by-Step** 📝 - Sequential breakdowns
4. **Exam-Oriented** 📋 - Formula sheets
5. **Conceptual** 🧠 - First principles
6. **Practice-Based** ✏️ - Worked examples

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| Server won't start | Check Python 3.8+ |
| WebSocket fails | Use Chrome browser |
| Voice not working | Allow mic permissions |
| Notes upload fails | Check file size < 5MB |
| Port 8000 busy | Kill process or use different port |

## 📝 Test Commands

```bash
# Run all tests
python test_backend.py

# Test specific module
python -c "from adaptive_difficulty import get_adaptive_engine; print('OK')"

# Check imports
python -c "import main, debate_engine, smart_notes; print('All imports OK')"
```

## 🎤 Sample Debate Topics

### Physics
- Newton's Laws of Motion
- Quantum vs Classical Mechanics
- Theory of Relativity
- Conservation Laws

### Mathematics
- Pythagorean Theorem
- Calculus Fundamentals
- Proof by Induction
- Infinity and Limits

### Biology
- Evolution by Natural Selection
- DNA Structure and Function
- Cell Division
- Ecosystem Dynamics

### Computer Science
- AI Ethics and Safety
- Algorithms and Complexity
- Recursion vs Iteration
- Centralized vs Distributed Systems

### Philosophy
- Free Will vs Determinism
- Ethical Frameworks
- Mind-Body Problem
- Existence and Reality

## 💡 Quick Tips

### For Impressive Demo
✅ Use voice input - instant wow factor  
✅ Show adaptive difficulty meter moving  
✅ Upload notes for context-aware AI  
✅ Open 2 browsers for peer debate  
✅ Display real-time analytics  

### What Judges Care About
1. **Innovation** - First AI Socratic platform
2. **Technical** - Real-time AI, WebSockets, ML
3. **UX** - Beautiful UI, smooth flow
4. **Impact** - Educational transformation
5. **Complete** - Fully working prototype

### Common Questions
**Q: How is this different?**  
A: First platform combining AI + Socratic method + adaptive learning

**Q: Does it work without OpenAI?**  
A: Yes! Rule-based system works standalone

**Q: Can it scale?**  
A: Yes! Architecture supports 50+ concurrent users

**Q: What's the business model?**  
A: Freemium - free for students, premium for schools

## 📞 Emergency Backup

If live demo fails:
1. Show screenshots in `docs/screenshots/`
2. Play demo video (if available)
3. Walk through API docs
4. Explain architecture diagrams

## 🏆 Winning Points

- ✅ **Unique**: No direct competitors
- ✅ **Technical**: Advanced AI/ML
- ✅ **Beautiful**: Cyberpunk UI
- ✅ **Useful**: Real educational impact
- ✅ **Complete**: Production-ready code

---

**Remember:**
- Speak clearly during demo
- Highlight key features explicitly
- Show, don't just tell
- Keep to time limit
- Have fun!

**Good luck! 🚀**
