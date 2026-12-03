from app.integrations.embedding_model import get_embedding_model

def generate_embeddings(chunks):
    model = get_embedding_model()

    texts = [chunk.page_content for chunk in chunks]

    embeddings = model.embed_documents(texts)

    return embeddings