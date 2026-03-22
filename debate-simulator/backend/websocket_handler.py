"""
WebSocket Handler for Real-Time Debate Communication
"""

from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Optional
import json
import asyncio
from datetime import datetime

from debate_engine import DebateEngine, DebateSession, DebateResponse
from ai_personas import Subject


class ConnectionManager:
    """Manages WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.session_to_connection: Dict[str, str] = {}  # session_id -> connection_id
    
    async def connect(self, websocket: WebSocket, connection_id: str):
        """Accept and register a new connection"""
        await websocket.accept()
        self.active_connections[connection_id] = websocket
    
    def disconnect(self, connection_id: str):
        """Remove a connection"""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        # Clean up session mapping
        session_to_remove = None
        for session_id, conn_id in self.session_to_connection.items():
            if conn_id == connection_id:
                session_to_remove = session_id
                break
        
        if session_to_remove:
            del self.session_to_connection[session_to_remove]
    
    async def send_personal_message(self, message: dict, connection_id: str):
        """Send a message to a specific connection"""
        if connection_id in self.active_connections:
            websocket = self.active_connections[connection_id]
            await websocket.send_json(message)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connections"""
        for connection in self.active_connections.values():
            try:
                await connection.send_json(message)
            except:
                pass  # Connection might be closed
    
    def map_session_to_connection(self, session_id: str, connection_id: str):
        """Map a debate session to a connection"""
        self.session_to_connection[session_id] = connection_id
    
    def get_connection_for_session(self, session_id: str) -> Optional[str]:
        """Get connection ID for a session"""
        return self.session_to_connection.get(session_id)


class WebSocketDebateHandler:
    """Handles WebSocket communication for debates"""
    
    def __init__(self, engine: DebateEngine):
        self.engine = engine
        self.manager = ConnectionManager()
    
    async def handle_websocket(
        self,
        websocket: WebSocket,
        session_id: Optional[str] = None
    ):
        """Handle WebSocket connection for a debate session"""
        
        # Generate connection ID
        connection_id = f"{session_id or 'new'}_{id(websocket)}_{datetime.now().timestamp()}"
        
        await self.manager.connect(websocket, connection_id)
        
        try:
            # Send connection confirmation
            await self.manager.send_personal_message({
                "type": "connected",
                "connection_id": connection_id,
                "message": "Connected to debate server"
            }, connection_id)
            
            # If session_id provided, map it
            if session_id:
                self.manager.map_session_to_connection(session_id, connection_id)
                session = self.engine.get_session(session_id)
                if session:
                    await self.manager.send_personal_message({
                        "type": "session_restored",
                        "session_id": session_id,
                        "topic": session.topic,
                        "subject": session.subject.value,
                        "turn": session.current_turn.value,
                        "message_history": [
                            {
                                "role": msg.role,
                                "content": msg.content,
                                "timestamp": msg.timestamp.isoformat()
                            }
                            for msg in session.messages
                        ]
                    }, connection_id)
            
            # Listen for messages
            while True:
                data = await websocket.receive_text()
                
                try:
                    message = json.loads(data)
                    response = await self.process_message(
                        message=message,
                        connection_id=connection_id,
                        session_id=session_id
                    )
                    
                    if response:
                        await self.manager.send_personal_message(response, connection_id)
                
                except json.JSONDecodeError:
                    await self.manager.send_personal_message({
                        "type": "error",
                        "message": "Invalid JSON format"
                    }, connection_id)
        
        except WebSocketDisconnect:
            self.manager.disconnect(connection_id)
        except Exception as e:
            try:
                await self.manager.send_personal_message({
                    "type": "error",
                    "message": f"Server error: {str(e)}"
                }, connection_id)
            except:
                pass
            self.manager.disconnect(connection_id)
    
    async def process_message(
        self,
        message: dict,
        connection_id: str,
        session_id: Optional[str]
    ) -> Optional[dict]:
        """Process incoming WebSocket message"""
        
        msg_type = message.get("type")
        
        if msg_type == "start_debate":
            return await self.handle_start_debate(message, connection_id)
        
        elif msg_type == "submit_argument":
            if not session_id:
                return {
                    "type": "error",
                    "message": "No active session"
                }
            return await self.handle_submit_argument(
                message,
                session_id,
                connection_id
            )
        
        elif msg_type == "get_analytics":
            if not session_id:
                return {
                    "type": "error",
                    "message": "No active session"
                }
            return await self.handle_get_analytics(session_id)
        
        elif msg_type == "end_debate":
            if not session_id:
                return {
                    "type": "error",
                    "message": "No active session"
                }
            return await self.handle_end_debate(session_id)
        
        elif msg_type == "ping":
            return {"type": "pong", "timestamp": datetime.now().isoformat()}
        
        return {
            "type": "error",
            "message": f"Unknown message type: {msg_type}"
        }
    
    async def handle_start_debate(
        self,
        message: dict,
        connection_id: str
    ) -> dict:
        """Handle debate start request"""
        
        subject = message.get("subject", "philosophy")
        topic = message.get("topic", "")
        difficulty = message.get("difficulty", "medium")
        context = message.get("context", "")
        
        if not topic:
            return {
                "type": "error",
                "message": "Topic is required"
            }
        
        try:
            session = self.engine.create_session(
                subject=subject,
                topic=topic,
                difficulty=difficulty,
                student_context=context
            )
            
            # Map session to connection
            self.manager.map_session_to_connection(
                session.session_id,
                connection_id
            )
            
            return {
                "type": "debate_started",
                "session_id": session.session_id,
                "subject": session.subject.value,
                "topic": session.topic,
                "difficulty": session.difficulty,
                "opening_message": session.messages[0].content,
                "max_turns": session.max_turns
            }
        
        except Exception as e:
            return {
                "type": "error",
                "message": f"Failed to start debate: {str(e)}"
            }
    
    async def handle_submit_argument(
        self,
        message: dict,
        session_id: str,
        connection_id: str
    ) -> dict:
        """Handle student argument submission"""
        
        argument = message.get("argument", "")
        
        if not argument:
            return {
                "type": "error",
                "message": "Argument is required"
            }
        
        try:
            # Send "thinking" status
            await self.manager.send_personal_message({
                "type": "ai_thinking",
                "message": "Analyzing your argument..."
            }, connection_id)
            
            # Process argument
            response = await self.engine.submit_argument(
                session_id=session_id,
                argument=argument
            )
            
            if response.success:
                # Send AI response
                result = {
                    "type": "argument_processed",
                    "ai_response": response.ai_response,
                    "analysis": {
                        "quality": response.analysis.quality.value,
                        "score": response.analysis.score,
                        "strengths": response.analysis.strengths,
                        "weaknesses": response.analysis.weaknesses,
                        "suggestions": response.suggestions
                    },
                    "debate_state": response.debate_state.value if response.debate_state else None,
                    "turn_count": self.engine.get_session(session_id).turn_count if self.engine.get_session(session_id) else 0
                }
                
                # Check if debate ended
                if response.debate_state and response.debate_state.value == "completed":
                    result["type"] = "debate_completed"
                    result["final_analytics"] = self.engine.get_analytics(session_id)
                
                return result
            
            else:
                return {
                    "type": "error",
                    "message": response.message
                }
        
        except Exception as e:
            return {
                "type": "error",
                "message": f"Failed to process argument: {str(e)}"
            }
    
    async def handle_get_analytics(
        self,
        session_id: str
    ) -> dict:
        """Get debate analytics"""
        
        analytics = self.engine.get_analytics(session_id)
        
        return {
            "type": "analytics",
            "analytics": analytics
        }
    
    async def handle_end_debate(
        self,
        session_id: str
    ) -> dict:
        """End a debate session"""
        
        success = self.engine.end_session(session_id)
        
        if success:
            analytics = self.engine.get_analytics(session_id)
            
            return {
                "type": "debate_ended",
                "session_id": session_id,
                "final_analytics": analytics,
                "message": "Debate completed successfully"
            }
        else:
            return {
                "type": "error",
                "message": "Failed to end debate"
            }
