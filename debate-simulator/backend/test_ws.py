import asyncio
import websockets
import json

async def test_backend():
    uri = "ws://127.0.0.1:8000/api/debate/ws"
    async with websockets.connect(uri) as ws:
        # Wait for connected message
        msg = await ws.recv()
        print(f"Server: {msg}")
        
        # Start a debate
        start_msg = {
            "type": "start_debate",
            "subject": "philosophy",
            "topic": "The nature of consciousness",
            "difficulty": "medium",
            "student_name": "TestUser"
        }
        await ws.send(json.dumps(start_msg))
        
        # Receive debate_started
        msg = await ws.recv()
        print(f"Server: {msg}")
        
        data = json.loads(msg)
        session_id = data.get("session_id")
        
        if not session_id:
            print("Failed to start debate")
            return
            
        # Submit an argument
        arg_msg = {
            "type": "submit_argument",
            "session_id": session_id,
            "argument": "I believe consciousness is an emergent property of complex systems."
        }
        await ws.send(json.dumps(arg_msg))
        
        try:
            # We expect 'ai_thinking' then 'argument_processed'
            while True:
                msg = await ws.recv()
                print(f"Server: {msg}")
        except websockets.exceptions.ConnectionClosed as e:
            print(f"Connection closed by server: {e}")

if __name__ == "__main__":
    asyncio.run(test_backend())
