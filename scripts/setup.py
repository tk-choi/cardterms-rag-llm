#!/usr/bin/env python3
"""Setup script for BC Card Chatbot"""

import os
import sys
import asyncio
from pathlib import Path

# Add parent directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import settings
from app.services import ChatService


async def setup_system():
    """Initialize the system and process documents"""
    print("Setting up BC Card Chatbot System...")
    
    # Create necessary directories
    os.makedirs(settings.vector_db_path, exist_ok=True)
    os.makedirs(os.path.dirname(settings.vector_db_path), exist_ok=True)
    
    # Initialize chat service
    chat_service = ChatService()
    await chat_service.initialize()
    
    # Process documents if they exist
    bc_card_docs_path = Path(settings.documents_path) / "bc_card"
    if bc_card_docs_path.exists() and any(bc_card_docs_path.glob("*.md")):
        print("Processing BC Card documents...")
        await chat_service.process_documents()
        print("Documents processed and indexed successfully!")
    else:
        print(f"No BC Card documents found in {bc_card_docs_path}")
        print("Please add your BC카드.md file to the documents/bc_card/ directory")
    
    print("Setup completed!")


if __name__ == "__main__":
    asyncio.run(setup_system())