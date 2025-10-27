"""
DVC Pipeline Stage 3: Data Preprocessing
Preprocess and split the validated Cookie Cats dataset.
"""
import sys
from pathlib import Path
import pandas as pd
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data.preprocessor import CookieCatsPreprocessor


def main():
    """Preprocess validated data."""
    print("=" * 60)
    print("STAGE 3: DATA PREPROCESSING")
    print("=" * 60)

    # Load validated data from previous stage
    input_path = Path("data/intermediate/validated_data.csv")
    print(f"\n📂 Loading validated data from: {input_path}")
    df = pd.read_csv(input_path)
    print(f"   Records: {len(df):,}")
    print(f"   Columns: {', '.join(df.columns)}")

    # Preprocess
    print("\n⚙️  Preprocessing data...")
    print("   - Creating features")
    print("   - Splitting train/test (80/20)")
    print("   - Computing statistics")

    preprocessor = CookieCatsPreprocessor(test_size=0.2, random_state=42)
    df_processed, train_df, test_df = preprocessor.preprocess(df)

    print(f"\n✅ Preprocessing complete!")
    print(f"   Total processed: {len(df_processed):,}")
    print(f"   Training set: {len(train_df):,} ({len(train_df)/len(df_processed)*100:.1f}%)")
    print(f"   Test set: {len(test_df):,} ({len(test_df)/len(df_processed)*100:.1f}%)")

    # Check for new features
    new_cols = set(df_processed.columns) - set(df.columns)
    if new_cols:
        print(f"   New features created: {', '.join(new_cols)}")

    # Save outputs
    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    processed_path = output_dir / "processed_data.csv"
    train_path = output_dir / "train_data.csv"
    test_path = output_dir / "test_data.csv"

    df_processed.to_csv(processed_path, index=False)
    train_df.to_csv(train_path, index=False)
    test_df.to_csv(test_path, index=False)

    print(f"\n💾 Saved processed data:")
    print(f"   - Full dataset: {processed_path}")
    print(f"   - Training set: {train_path}")
    print(f"   - Test set: {test_path}")

    # Create preprocessing report
    report = {
        "input_records": len(df),
        "output_records": len(df_processed),
        "train_records": len(train_df),
        "test_records": len(test_df),
        "test_size_ratio": 0.2,
        "random_seed": 42,
        "original_columns": list(df.columns),
        "processed_columns": list(df_processed.columns),
        "new_features": list(new_cols),
        "splits": {
            "train": {
                "gate_30": int((train_df["version"] == "gate_30").sum()),
                "gate_40": int((train_df["version"] == "gate_40").sum())
            },
            "test": {
                "gate_30": int((test_df["version"] == "gate_30").sum()),
                "gate_40": int((test_df["version"] == "gate_40").sum())
            }
        },
        "retention_rates": {
            "train": {
                "1_day": float(train_df["retention_1"].mean()),
                "7_day": float(train_df["retention_7"].mean())
            },
            "test": {
                "1_day": float(test_df["retention_1"].mean()),
                "7_day": float(test_df["retention_7"].mean())
            }
        }
    }

    report_path = Path("data/intermediate/preprocessing_report.json")
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)

    print(f"📊 Preprocessing report saved to: {report_path}")

    print("\n" + "=" * 60)
    print("✓ DATA PREPROCESSING COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
