#!/usr/bin/env python3
"""
Data Cleaning and Validation Pipeline

This script orchestrates the complete data processing pipeline:
1. Load raw scraped data from sample_data.json
2. Clean the data using DataCleaner
3. Validate the cleaned data using DataValidator
4. Generate cleaned_output.json with valid records
5. Generate quality_report.txt with quality metrics
"""

import json
import sys
from pathlib import Path
from cleaner import DataCleaner
from validator import DataValidator


def load_json(filepath: str) -> list:
    """
    Load JSON data from a file.

    Args:
        filepath: Path to JSON file

    Returns:
        List of records from JSON file
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✓ Loaded {len(data)} records from {filepath}")
        return data
    except FileNotFoundError:
        print(f"✗ Error: File not found: {filepath}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"✗ Error: Invalid JSON in {filepath}: {e}")
        sys.exit(1)


def save_json(data: list, filepath: str):
    """
    Save data to a JSON file.

    Args:
        data: List of records to save
        filepath: Path to output JSON file
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved {len(data)} records to {filepath}")


def save_text(text: str, filepath: str):
    """
    Save text to a file.

    Args:
        text: Text content to save
        filepath: Path to output text file
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"✓ Saved report to {filepath}")


def run_pipeline(input_file: str = "sample_data.json",
                 output_file: str = "cleaned_output.json",
                 report_file: str = "quality_report.txt"):
    """
    Run the complete data cleaning and validation pipeline.

    Args:
        input_file: Path to input JSON file with raw data
        output_file: Path to output JSON file for cleaned data
        report_file: Path to output text file for quality report
    """
    print("=" * 70)
    print("DATA CLEANING AND VALIDATION PIPELINE")
    print("=" * 70)
    print()

    # Step 1: Load raw data
    print("Step 1: Loading raw data...")
    raw_data = load_json(input_file)
    print()

    # Step 2: Clean data
    print("Step 2: Cleaning data...")
    cleaner = DataCleaner()
    cleaned_data = cleaner.clean_dataset(raw_data)
    print(f"✓ Cleaned {len(cleaned_data)} records")
    print()

    # Step 3: Validate data
    print("Step 3: Validating data...")
    validator = DataValidator()
    validation_results = validator.validate_dataset(cleaned_data)
    print(f"✓ Validated {len(validation_results)} records")
    print()

    # Step 4: Separate valid and invalid records
    print("Step 4: Processing validation results...")
    valid_records = []
    invalid_records = []

    for result in validation_results:
        if result['is_valid']:
            valid_records.append(result['record'])
        else:
            invalid_records.append({
                'record': result['record'],
                'errors': result['errors']
            })

    print(f"✓ Found {len(valid_records)} valid records")
    print(f"✓ Found {len(invalid_records)} invalid records")
    print()

    # Step 5: Save cleaned output (valid records only)
    print("Step 5: Saving cleaned output...")
    save_json(valid_records, output_file)
    print()

    # Step 6: Generate and save quality report
    print("Step 6: Generating quality report...")
    report = validator.generate_quality_report()
    save_text(report, report_file)
    print()

    # Display summary
    print("=" * 70)
    print("PIPELINE SUMMARY")
    print("=" * 70)
    print(f"Input file: {input_file}")
    print(f"Output file: {output_file}")
    print(f"Report file: {report_file}")
    print()
    print(f"Total records processed: {len(raw_data)}")
    print(f"Valid records: {len(valid_records)}")
    print(f"Invalid records: {len(invalid_records)}")

    if len(raw_data) > 0:
        success_rate = (len(valid_records) / len(raw_data)) * 100
        print(f"Success rate: {success_rate:.2f}%")
    print()

    # Display sample of invalid records if any
    if invalid_records:
        print("Sample of validation errors:")
        print("-" * 70)
        for i, invalid in enumerate(invalid_records[:3], 1):
            title = invalid['record'].get('title', 'No title')
            print(f"\n{i}. Title: {title[:50]}...")
            print(f"   Errors:")
            for error in invalid['errors']:
                print(f"   - {error}")
        if len(invalid_records) > 3:
            print(f"\n... and {len(invalid_records) - 3} more invalid records")
        print()

    print("=" * 70)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 70)


def main():
    """Main entry point for the pipeline."""
    # Get the directory where this script is located
    script_dir = Path(__file__).parent

    # Define file paths
    input_file = script_dir / "sample_data.json"
    output_file = script_dir / "cleaned_output.json"
    report_file = script_dir / "quality_report.txt"

    # Run the pipeline
    run_pipeline(str(input_file), str(output_file), str(report_file))


if __name__ == "__main__":
    main()
