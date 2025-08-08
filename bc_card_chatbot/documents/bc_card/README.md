# BC Card Documents

This directory contains BC Card terms of service and related documents.

## Instructions

1. Place your `BC카드(신용카드 업무처리 안내).md`, `BC카드(카드이용안내).md` file in this directory
2. The system will automatically process and index the document
3. You can add multiple `.md` files - all will be processed

## File Format

- Supported format: Markdown (.md)
- Encoding: UTF-8
- The documents will be chunked and vectorized for RAG retrieval

## Reindexing

After adding new documents, you can trigger reindexing by:
- Using the `/api/v1/documents/reindex` endpoint
- Running the setup script: `python scripts/setup.py`