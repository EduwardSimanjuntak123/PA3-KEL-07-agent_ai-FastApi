import chromadb
from sentence_transformers import SentenceTransformer

# load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# buat client chroma
client = chromadb.Client()

# buat collection
collection = client.get_or_create_collection(
    name="knowledge_vokasitera"
)

def add_document(text, metadata=None):

    embedding = model.encode(text).tolist()

    collection.add(
        documents=[text],
        embeddings=[embedding],
        metadatas=[metadata or {}],
        ids=[str(hash(text))]
    )


def search_document(query):

    embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[embedding],
        n_results=3
    )

    return results["documents"][0]