from loguru import logger
from .product_manager import ProductManager
from pathlib import Path


def main():
    logger.add("retail_search.log", rotation="10 MB")
    project_root = Path(__file__).parent.parent
    data_path = project_root / "data" / "products.json"
    manager = ProductManager(str(data_path))  # ← DIPERBAIKI: tanpa spasi
    
    logger.info("Starting data ingestion...")
    manager.ingest()
    logger.info("Data ingestion completed.")

    test_queries = [
        ("sepatu untuk jogging", {"category": "Sepatu Pria"}),
        ("aksesoris premium untuk hadiah", {"category": "Aksesoris", "min_price": 100000}),
        ("baju adem buat cuaca panas", {"category": "Pakaian Pria"}),
        ("tas untuk laptop", {}),
        ("barang murah di bawah 100 ribu", {"max_price": 100000})
    ]

    print("\n" + "=" * 80)
    print("HASIL PENGUJIAN SISTEM PENCARIAN SEMANTIK")
    print("=" * 80)

    for query, filters in test_queries:
        print(f"\n Query: '{query}' | Filter: {filters}")
        results = manager.search(query, limit=3, **filters)
        if not results:
            print("   Tidak ada hasil.")
        else:
            for i, hit in enumerate(results, 1):
                payload = hit.payload
                print(f"  {i}. {payload['name']} (Rp {payload['price']:,}) | Skor: {hit.score:.4f}")

    print("\n Semua pengujian selesai.\n")


if __name__ == "__main__":
    main()