from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

def create_faiss_index(text):
    embeddings = HuggingFaceEmbeddings(model_name = "sentence-transformers/all-mpnet-base-v2")
    return FAISS.from_texts(texts=text, embedding=embeddings)

def retrieve_similar_documents(faiss_index, query, k=4):
    """Retrieve similar documents from FAISS index. Note: Also aliased as retrive_similar_documents for backwards compatibility."""
    return faiss_index.similarity_search(query, k=k)

# Backwards compatibility alias (fixes the typo)
retrive_similar_documents = retrieve_similar_documents