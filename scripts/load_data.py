"""
DVC Pipeline Stage 1: Data Loading
Load the Cookie Cats dataset from raw storage.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data.loader import load_cookie_cats_data
import pandas as pd


def main():
    """Load raw Cookie Cats data."""
    print("=" * 60)
    print("STAGE 1: DATA LOADING")
    print("=" * 60)

    # Load data
    print("\n📥 Loading Cookie Cats dataset...")
    df = load_cookie_cats_data()

    # Basic info
    print(f"✅ Loaded {len(df):,} records")
    print(f"   Columns: {', '.join(df.columns)}")
    print(f"   Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

    # Save to intermediate location for next stage
    output_path = Path("data/intermediate/loaded_data.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"\n💾 Saved to: {output_path}")

    print("\n" + "=" * 60)
    print("✓ DATA LOADING COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
