#!/usr/bin/env python3
"""Export Firestore data to JSON."""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.firebase.firestore_client import FirestoreClient


def export_collection(
    collection_name: str,
    output_file: str = None,
    limit: int = None
):
    """Export a Firestore collection to JSON.
    
    Args:
        collection_name: Name of the collection to export
        output_file: Output file path (default: stdout)
        limit: Maximum number of documents to export
    """
    print(f"📥 Exporting collection: {collection_name}")
    
    db = FirestoreClient()
    
    # Query collection
    query = db.collection(collection_name)
    if limit:
        query = query.limit(limit)
    
    docs = query.stream()
    
    # Convert to list
    data = []
    count = 0
    for doc in docs:
        doc_data = doc.to_dict()
        doc_data['_id'] = doc.id
        doc_data['_created'] = datetime.utcnow().isoformat()
        data.append(doc_data)
        count += 1
        
        if count % 100 == 0:
            print(f"   Exported {count} documents...")
    
    print(f"✅ Exported {count} documents")
    
    # Write to file or stdout
    output = {
        "collection": collection_name,
        "exported_at": datetime.utcnow().isoformat(),
        "count": count,
        "documents": data
    }
    
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2)
        print(f"💾 Saved to {output_file}")
    else:
        print(json.dumps(output, indent=2))
    
    return output


def main():
    parser = argparse.ArgumentParser(description="Export Firestore data")
    parser.add_argument(
        "collection",
        help="Collection name to export"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file path (default: stdout)"
    )
    parser.add_argument(
        "--limit", "-l",
        type=int,
        help="Maximum number of documents to export"
    )
    
    args = parser.parse_args()
    
    try:
        export_collection(
            collection_name=args.collection,
            output_file=args.output,
            limit=args.limit
        )
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
