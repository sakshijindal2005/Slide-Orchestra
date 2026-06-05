from sentence_transformers import SentenceTransformer

# Load lightweight embedding model
model = SentenceTransformer(
    'all-MiniLM-L6-v2'
)

def generate_embedding(text):
    """
    Generate embedding vector
    from text.
    """

    return model.encode(text)