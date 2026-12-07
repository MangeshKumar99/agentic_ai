from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from dotenv import load_dotenv
import os

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
pdf_path = Path(__file__).parent/"docker_beginner_guide_for_rag.pdf"

#Load this file into python program
loader = PyPDFLoader(file_path=pdf_path, mode="page")
pages = loader.load()

# print(pages[8].page_content)

#Split the docs into smaller chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,    # target chunk size (characters)
    chunk_overlap=200,  # overlap between adjacent chunks (characters)
)

chunks = splitter.split_documents(documents=pages)
#Vector embeddings
embedding_model = OpenAIEmbeddings(
    model="gemini-embedding-001",
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    check_embedding_ctx_length=False
)
vector_store = QdrantVectorStore.from_documents(
    documents=chunks,
    embedding=embedding_model,
    url="http://localhost:6333",
    collection_name="learning_rag"
)
print("Indexing phase completed...")