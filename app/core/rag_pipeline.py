import os
import logging
from typing import List, Tuple
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings
from langchain.document_loaders import TextLoader
from langchain.schema import Document
from config.settings import settings

logger = logging.getLogger(__name__)


class RAGPipeline:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
        self.vector_store = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )
        
    async def initialize_vector_store(self):
        """Initialize or load existing vector store"""
        try:
            if os.path.exists(settings.vector_db_path):
                logger.info(f"Loading existing vector store from {settings.vector_db_path}")
                self.vector_store = Chroma(
                    persist_directory=settings.vector_db_path,
                    embedding_function=self.embeddings
                )
            else:
                logger.info("Creating new vector store")
                self.vector_store = Chroma(
                    persist_directory=settings.vector_db_path,
                    embedding_function=self.embeddings
                )
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
            raise
    
    async def process_documents(self, document_path: str = None):
        """Process and index documents from the specified path"""
        if not document_path:
            document_path = settings.documents_path
            
        try:
            documents = []
            bc_card_path = os.path.join(document_path, "bc_card")
            
            if os.path.exists(bc_card_path):
                for filename in os.listdir(bc_card_path):
                    if filename.endswith('.md') and filename != 'README.md':
                        file_path = os.path.join(bc_card_path, filename)
                        logger.info(f"Processing document: {file_path}")
                        
                        loader = TextLoader(file_path, encoding='utf-8')
                        loaded_docs = loader.load()
                        
                        # Split documents into chunks
                        chunks = self.text_splitter.split_documents(loaded_docs)
                        documents.extend(chunks)
            
            if documents:
                logger.info(f"Adding {len(documents)} document chunks to vector store")
                self.vector_store.add_documents(documents)
                self.vector_store.persist()
                logger.info("Documents successfully indexed")
            else:
                logger.warning("No documents found to process")
                
        except Exception as e:
            logger.error(f"Error processing documents: {e}")
            raise
    
    async def retrieve_relevant_docs(self, query: str, k: int = 5) -> List[Tuple[Document, float]]:
        """Retrieve relevant documents for a given query"""
        try:
            if not self.vector_store:
                await self.initialize_vector_store()
            
            results = self.vector_store.similarity_search_with_score(query, k=k)
            logger.info(f"Retrieved {len(results)} relevant documents")
            return results
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            return []
    
    async def get_context_from_docs(self, docs: List[Tuple[Document, float]]) -> str:
        """Extract context text from retrieved documents"""
        context_parts = []
        sources = []
        
        for doc, score in docs:
            context_parts.append(doc.page_content)
            if hasattr(doc, 'metadata') and 'source' in doc.metadata:
                sources.append(doc.metadata['source'])
        
        return "\n\n".join(context_parts), sources