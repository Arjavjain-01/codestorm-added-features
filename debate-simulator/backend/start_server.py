"""
Quick Start Script for Debate Simulator Backend
Run this to start the server
"""

import uvicorn
import os

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🎓 SOCRATIC DEBATE SIMULATOR - Backend Server")
    print("="*60)
    print("\n📍 Starting server at http://localhost:8000")
    print("🔌 WebSocket endpoint: ws://localhost:8000/api/debate/ws")
    print("\n📚 Available API endpoints:")
    print("   GET  /api/subjects           - List all subjects")
    print("   POST /api/debate/start        - Start new debate")
    print("   GET  /api/debate/{id}         - Get debate status")
    print("   POST /api/debate/{id}/argument - Submit argument")
    print("   GET  /api/debate/{id}/analytics - Get analytics")
    print("   WS   /api/debate/ws           - WebSocket connection")
    print("\n📖 API Docs: http://localhost:8000/docs")
    print("="*60 + "\n")
    
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info",
        access_log=True
    )
