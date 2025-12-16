from sentence_transformers import SentenceTransformer
from .config import EmbeddingConfig
from loguru import logger

class EmbeddingService:
    def __init__(self, config: EmbeddingConfig = None):
        self.config = config or EmbeddingConfig()
        logger.info(f"Loading embedding model: {self.config.model_name}")
        self.model = SentenceTransformer(self.config.model_name)
        logger.info("Embedding model loaded successfully.")

    def create_text_for_embedding(self, product: dict) -> str:
        name = product.get("name", "")
        brand = product.get("brand", "")
        category = product.get("category", "")
        description = product.get("description", "")
        tags = " ".join(product.get("tags", []))
        return f"{name} {brand} {category} {description} {tags}"

    def embed_products(self, products: list[dict]) -> list[list[float]]:
        texts = [self.create_text_for_embedding(p) for p in products]
        embeddings = self.model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    def embed_query(self, query: str) -> list[float]:
        embedding = self.model.encode(query, normalize_embeddings=True)
        return embedding.tolist()