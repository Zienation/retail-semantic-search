from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct, Filter, FieldCondition, Range, MatchValue
from qdrant_client.http.exceptions import UnexpectedResponse
from .config import QdrantConfig
from loguru import logger

class VectorDatabase:
    def __init__(self, config: QdrantConfig = None):
        self.config = config or QdrantConfig()
        self.client = QdrantClient(host=self.config.host, port=self.config.port)
        self._initialize_collection()

    def _initialize_collection(self):
        try:
            self.client.get_collection(self.config.collection_name)
            logger.info(f"Collection '{self.config.collection_name}' already exists.")
        except UnexpectedResponse as e:
            if e.status_code == 404:
                logger.info(f"Creating collection '{self.config.collection_name}'")
                # Di Qdrant 1.16.1, vectors_config harus berupa dict dengan nama field
                self.client.create_collection(
                    collection_name=self.config.collection_name,
                    vectors_config={
                        "vector": VectorParams(
                            size=self.config.vector_size,
                            distance=Distance[self.config.distance]
                        )
                    }
                )
            else:
                raise

    def upsert_products(self, products: list[dict], embeddings: list[list[float]]):
        if len(products) != len(embeddings):
            raise ValueError("Mismatch between products and embeddings length.")
        # Di Qdrant 1.16.1, vector harus dikirim sebagai dict dengan nama field
        points = [
            PointStruct(
                id=p["id"],
                vector={"vector": emb},  # <-- Nama field "vector" harus disebutkan
                payload=p
            )
            for p, emb in zip(products, embeddings)
        ]
        self.client.upsert(
            collection_name=self.config.collection_name,
            points=points
        )
        logger.info(f"Upserted {len(points)} products to Qdrant.")

    def _build_filter(self, filters: dict):
        conditions = []
        if "category" in filters:
            conditions.append(FieldCondition(key="category", match=MatchValue(value=filters["category"])))
        if "min_price" in filters:
            conditions.append(FieldCondition(key="price", range=Range(gte=filters["min_price"])))
        if "max_price" in filters:
            conditions.append(FieldCondition(key="price", range=Range(lte=filters["max_price"])))
        if filters.get("in_stock", True):
            conditions.append(FieldCondition(key="stock", range=Range(gte=1)))
        return Filter(must=conditions) if conditions else None

    def semantic_search(self, query_vector: list[float], limit: int = 5, filters: dict = None):
        qdrant_filter = self._build_filter(filters) if filters else None
        # Di Qdrant 1.16.1, gunakan query_points dengan using="vector"
        results = self.client.query_points(
            collection_name=self.config.collection_name,
            query=query_vector,
            query_filter=qdrant_filter,
            limit=limit,
            using="vector",  # <-- Nama field vektor
            with_payload=True
        )
        return results.points  # <-- query_points mengembalikan objek dengan .points