# Data Cleaning and Validation Pipeline

A robust Python pipeline for cleaning and validating raw scraped web data, ensuring high-quality structured output.

## Overview

This pipeline processes raw scraped data through two main stages:
1. **Data Cleaning**: Removes HTML artifacts, normalizes encoding, standardizes dates, and handles special characters
2. **Data Validation**: Validates required fields, URL formats, content length, and generates quality metrics

## Features

### Data Cleaning
- Removes extra whitespace and HTML artifacts (`<br>`, `<p>`, etc.)
- Decodes HTML entities (`&nbsp;`, `&amp;`, `&lt;`, `&quot;`, etc.)
- Normalizes text encoding and special characters
- Standardizes dates to ISO 8601 format (YYYY-MM-DDTHH:MM:SS)
- Upgrades HTTP URLs to HTTPS

### Data Validation
- Checks required fields: title, content, url
- Validates URL format (must be valid HTTPS URL)
- Enforces minimum content length (20+ characters)
- Enforces minimum title length (3+ characters)
- Validates date format compliance
- Flags invalid records with detailed error messages

### Quality Reporting
- Total records processed
- Valid vs. invalid counts
- Validation success rate percentage
- Field completeness percentages
- Common validation failure analysis

## Project Structure

```
data-cleaning-pipeline/
├── cleaner.py              # Data cleaning implementation
├── validator.py            # Data validation implementation
├── pipeline.py             # Main orchestration script
├── sample_data.json        # Sample input data (15 records)
├── cleaned_output.json     # Cleaned valid records output
├── quality_report.txt      # Quality metrics report
├── README.md              # This file
└── prompt-log.md          # AI-assisted development log
```

## Installation

No external dependencies required. Uses Python standard library only.

**Requirements**: Python 3.7+

## Usage

### Run the Complete Pipeline

```bash
python3 pipeline.py
```

This will:
1. Load data from `sample_data.json`
2. Clean all records
3. Validate cleaned records
4. Save valid records to `cleaned_output.json`
5. Generate quality report in `quality_report.txt`

### Use Individual Modules

**Cleaning Data:**
```python
from cleaner import DataCleaner

cleaner = DataCleaner()
cleaned_record = cleaner.clean_record(raw_record)
```

**Validating Data:**
```python
from validator import DataValidator

validator = DataValidator()
result = validator.validate_record(cleaned_record)
```

## Sample Results

From the included sample data (15 records):
- **Valid Records**: 8 (53.33%)
- **Invalid Records**: 7 (46.67%)

**Common Issues Found**:
- Missing required fields (3 occurrences)
- Invalid URL formats (2 occurrences)
- Missing dates (1 occurrence)
- Content too short (1 occurrence)

**Field Completeness**:
- URL: 100%
- Title: 93.33%
- Published Date: 93.33%
- Author: 93.33%
- Category: 93.33%
- Content: 86.67%

## Implementation Details

### Supported Date Formats

The pipeline automatically converts various date formats to ISO 8601:
- `2024-01-15T10:30:00`
- `15-02-2024`
- `2024/03/20 14:45:00`
- `May 15, 2024`
- `10/10/2024`

### Validation Rules

1. **Required Fields**: title, content, url must be non-empty
2. **URL Format**: Must match `https://domain.com/path` pattern
3. **Title Length**: Minimum 3 characters
4. **Content Length**: Minimum 20 characters
5. **Date Format**: Must be valid ISO 8601 after cleaning

## Author

Created as part of a data engineering assignment to demonstrate data cleaning and validation best practices.

## License

MIT License - Feel free to use and modify for your projects.
