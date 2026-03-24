#!/usr/bin/env python3
"""Rebuild the vector index from scratch."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.embedding.vector_store import VectorStore


def rebuild_index(index_name: str = None, confirm: bool = False):
    """Rebuild the entire vector index.
    
    WARNING: This will delete all existing vectors!
    
    Args:
        index_name: Name of the index to rebuild
        confirm: Skip confirmation prompt
    """
    if not confirm:
        response = input("⚠️  WARNING: This will delete all existing vectors! Continue? (y/N): ")
        if response.lower() != 'y':
            print("Aborted.")
            return
    
    print("🔄 Starting index rebuild...")
    
    vector_store = VectorStore(index_name=index_name)
    
    # Delete existing index
    print("🗑️  Deleting existing index...")
    vector_store.delete_index()
    
    # Recreate index
    print("📋 Creating new index...")
    vector_store.create_index()
    
    print("✅ Index rebuilt successfully!")
    print("ℹ️  Use ingest_documents.py to add documents to the new index.")


def main():
    parser = argparse.ArgumentParser(description="Rebuild vector index")
    parser.add_argument(
        "--index-name",
        help="Name of the index to rebuild"
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip confirmation prompt"
    )
    
    args = parser.parse_args()
    
    try:
        rebuild_index(index_name=args.index_name, confirm=args.yes)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
