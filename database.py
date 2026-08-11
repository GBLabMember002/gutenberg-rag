import os
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_openai import OpenAIEmbeddings
import shutil

# Load environment variables from .env file
load_dotenv()

# Constants loaded from environment variables
CHROMA_PATH = os.getenv("CHROMA_PATH")  # Directory for Chroma vector store
DATA_PATH = os.getenv("DATA_PATH")  # Directory where processed text files are stored
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # OpenAI API key
MAX_BATCH_SIZE = int(os.getenv("MAX_BATCH_SIZE"))  # Set a batch size below the maximum limit
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE"))  # Size of each chunk
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP"))  # Overlap between chunks

def load_documents() -> list[Document]:
    """
    Load documents from the specified directory.

    Returns:
        list[Document]: A list of loaded documents.
    """
    loader = DirectoryLoader(DATA_PATH, glob="*.txt")  # Load all .txt files from the data path
    documents = loader.load()
    return documents

def split_text(documents: list[Document]) -> list[Document]:
    """
    Split documents into chunks using RecursiveCharacterTextSplitter.

    Args:
        documents (list[Document]): The documents to split.

    Returns:
        list[Document]: A list of document chunks.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,         # Size of each chunk
        chunk_overlap=CHUNK_OVERLAP,   # Overlap between chunks
        length_function=len,           # Function to determine the length of each chunk
        add_start_index=True,          # Add start index to chunks
    )
    chunks = text_splitter.split_documents(documents)
    return chunks

def save_to_chroma(chunks: list[Document]):
    """
    Save chunks to the Chroma vector store in smaller batches.

    Args:
        chunks (list[Document]): The document chunks to save.
    """
    # Remove existing Chroma directory if it exists
    if os.path.exists(CHROMA_PATH):
        shutil.rmtree(CHROMA_PATH)

    # Create and persist Chroma vector store with chunks
    for i in range(0, len(chunks), MAX_BATCH_SIZE):
        batch = chunks[i:i + MAX_BATCH_SIZE]
        texts = [chunk.page_content for chunk in batch]  # Extract text content from chunks
        metadatas = [chunk.metadata for chunk in batch]  # Extract metadata from chunks

        Chroma.from_texts(
            texts,
            OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY),
            metadatas=metadatas,
            persist_directory=CHROMA_PATH
        )
    
    print(f"Saved {len(chunks)} chunks to {CHROMA_PATH}.")

def generate_data_store():
    """
    Generate the data store by loading documents, splitting them into chunks, and saving to Chroma vector store.
    """
    documents = load_documents()  # Load documents from the directory
    chunks = split_text(documents)  # Split documents into chunks
    save_to_chroma(chunks)  # Save chunks to Chroma vector store

if __name__ == "__main__":
    generate_data_store()  # Generate the data store when the script is run