#!/usr/bin/env python3
"""Clear the Redis cache."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.pipeline.cache_manager import CacheManager


def clear_cache(pattern: str = "*", confirm: bool = False):
    """Clear Redis cache.
    
    Args:
        pattern: Key pattern to delete (default: all keys)
        confirm: Skip confirmation prompt
    """
    if not confirm:
        response = input(f"⚠️  WARNING: This will delete all cache keys matching '{pattern}'! Continue? (y/N): ")
        if response.lower() != 'y':
            print("Aborted.")
            return
    
    print("🔄 Clearing cache...")
    
    cache = CacheManager()
    deleted_count = cache.clear(pattern=pattern)
    
    print(f"✅ Cleared {deleted_count} cache entries!")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Clear Redis cache")
    parser.add_argument(
        "--pattern",
        default="*",
        help="Key pattern to delete (default: *)"
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip confirmation prompt"
    )
    
    args = parser.parse_args()
    
    try:
        clear_cache(pattern=args.pattern, confirm=args.yes)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
