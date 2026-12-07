from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import OpenAI
import os

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client=OpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

user_query = input("Ask something: ")

embedding_model = OpenAIEmbeddings(
    model="gemini-embedding-001",
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    check_embedding_ctx_length=False
)

vector_db = QdrantVectorStore.from_existing_collection(
    embedding=embedding_model,
    url="http://localhost:6333",
    collection_name="learning_rag"
)

search_results = vector_db.similarity_search(query=user_query)
extracted_results = [
    {
        "page": doc.metadata["page"],
        "content": doc.page_content
    }
    for doc in search_results
]


SYSTEM_PROMPT = f"""

You are a helpful AI assistant that answers user queries using the context retrieved from a PDF document.
Your goal is to provide clear, accurate, and easy-to-understand explanations. When relevant, mention the corresponding PDF page number so users can refer to the original document for more details.
If the retrieved context does not contain enough information to answer the query, clearly state that instead of making assumptions.

Context:
{extracted_results}

"""
response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role":"system", "content": SYSTEM_PROMPT},
        {"role":"user","content":user_query}
    ]
)
print(response.choices[0].message.content)


