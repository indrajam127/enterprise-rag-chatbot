
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_postgres import PGVector

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from your .env file")

# Local Hugging Face embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

# Use a NEW collection because Hugging Face embeddings
# have a different vector dimension from OpenAI embeddings.
vector_store = PGVector(
    embeddings=embeddings,
    collection_name="company_documents_hf",
    connection=DATABASE_URL,
    use_jsonb=True,
)
