"""
DVC Pipeline Stage 2: Data Validation
Validate the loaded Cookie Cats dataset for quality and integrity.
"""
import sys
from pathlib import Path
import pandas as pd
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data.validator import CookieCatsValidator


def main():
    """Validate loaded data."""
    print("=" * 60)
    print("STAGE 2: DATA VALIDATION")
    print("=" * 60)

    # Load data from previous stage
    input_path = Path("data/intermediate/loaded_data.csv")
    print(f"\n📂 Loading data from: {input_path}")
    df = pd.read_csv(input_path)
    print(f"   Records: {len(df):,}")

    # Validate
    print("\n🔍 Running validation checks...")
    validator = CookieCatsValidator()
    is_valid, errors = validator.validate(df)

    # Report results
    if is_valid:
        print("\n✅ VALIDATION PASSED")
        print("   All data quality checks successful!")
    else:
        print("\n❌ VALIDATION FAILED")
        print(f"   Found {len(errors)} issues:")
        for i, error in enumerate(errors, 1):
            print(f"   {i}. {error}")

    # Save validation report
    report = {
        "is_valid": is_valid,
        "errors": errors,
        "record_count": len(df),
        "column_count": len(df.columns),
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_count": df.duplicated().sum()
    }

    report_path = Path("data/intermediate/validation_report.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)

    print(f"\n📊 Validation report saved to: {report_path}")

    # Save validated data for next stage
    if is_valid:
        output_path = Path("data/intermediate/validated_data.csv")
        df.to_csv(output_path, index=False)
        print(f"💾 Validated data saved to: {output_path}")

    print("\n" + "=" * 60)
    print("✓ DATA VALIDATION COMPLETE")
    print("=" * 60)

    # Exit with error code if validation failed
    if not is_valid:
        sys.exit(1)


if __name__ == "__main__":
    main()
