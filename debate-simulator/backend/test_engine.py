import asyncio
from debate_engine_enhanced import DebateEngine

async def test():
    engine = DebateEngine()
    session = engine.create_session("philosophy", "consciousness")
    print("Session created:", session.session_id)
    
    try:
        response = await engine.submit_argument(session.session_id, "I believe consciousness is emergent.")
        print("Success:", response.success)
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
