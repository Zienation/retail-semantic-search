from pydantic import BaseModel

class QdrantConfig(BaseModel):
    host: str = "localhost"
    port: int = 6333
    collection_name: str = "retail_products"
    vector_size: int = 384
    distance: str = "COSINE"

class EmbeddingConfig(BaseModel):
    model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"