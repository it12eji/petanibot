"""Script untuk build/rebuild Chroma vector store dari folder docs/.

Jalankan sekali sebelum menjalankan app:
    python ingest.py
Atau untuk rebuild dari nol:
    python ingest.py --rebuild
"""
import argparse

from rag import build_vectorstore


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rebuild", action="store_true", help="Hapus index lama dan re-index ulang")
    args = parser.parse_args()

    print("Membangun vector store...")
    vs = build_vectorstore(rebuild=args.rebuild)
    count = vs._collection.count()
    print(f"Selesai. Total chunks ter-index: {count}")


if __name__ == "__main__":
    main()
