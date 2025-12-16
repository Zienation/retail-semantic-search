import json
from pathlib import Path
from .embedding import EmbeddingService
from .vector_db import VectorDatabase
from .config import QdrantConfig, EmbeddingConfig
from loguru import logger

class ProductManager:
    def __init__(self, data_path: str):
        self.data_path = Path(data_path)
        self.embedding_service = EmbeddingService(EmbeddingConfig())
        self.vector_db = VectorDatabase(QdrantConfig())

    def load_products(self) -> list[dict]:
        with open(self.data_path, "r", encoding="utf-8") as f:
            products = json.load(f)
        ids = [p["id"] for p in products]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplikasi product ID ditemukan!")
        logger.info(f"Loaded {len(products)} products from {self.data_path}")
        return products

    def ingest(self):
        products = self.load_products()
        embeddings = self.embedding_service.embed_products(products)
        self.vector_db.upsert_products(products, embeddings)

    def search(self, query: str, limit: int = 5, **filters):
        query_vector = self.embedding_service.embed_query(query)
        results = self.vector_db.semantic_search(query_vector, limit=limit, filters=filters)
        return results