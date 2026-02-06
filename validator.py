"""
Data Validation Module

This module provides functions to validate cleaned data including:
- Checking for required fields (title, content, url)
- Validating URL format
- Checking content length minimums
- Flagging invalid records with reasons
"""

import re
from typing import Dict, Any, List, Tuple
from collections import Counter


class DataValidator:
    """Validates cleaned data records and generates quality reports."""

    # Validation configuration
    MIN_TITLE_LENGTH = 3
    MIN_CONTENT_LENGTH = 20
    REQUIRED_FIELDS = ['title', 'content', 'url']

    # URL validation pattern
    URL_PATTERN = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)

    def __init__(self):
        """Initialize the validator with tracking for quality metrics."""
        self.total_records = 0
        self.valid_records = 0
        self.invalid_records = 0
        self.field_completeness = Counter()
        self.field_total = Counter()
        self.validation_failures = Counter()

    def validate_required_fields(self, record: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Check if all required fields are present and non-empty.

        Args:
            record: Dictionary containing cleaned data

        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []

        for field in self.REQUIRED_FIELDS:
            if field not in record or not record[field]:
                errors.append(f"Missing or empty required field: {field}")

        return len(errors) == 0, errors

    def validate_url(self, url: str) -> Tuple[bool, List[str]]:
        """
        Validate URL format.

        Args:
            url: URL string to validate

        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []

        if not url:
            errors.append("URL is empty")
        elif not self.URL_PATTERN.match(url):
            errors.append(f"Invalid URL format: {url}")
        elif not url.startswith('https://'):
            errors.append(f"URL must use HTTPS protocol: {url}")

        return len(errors) == 0, errors

    def validate_content_length(self, record: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate minimum content length requirements.

        Args:
            record: Dictionary containing cleaned data

        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []

        # Check title length
        title = record.get('title', '')
        if title and len(title) < self.MIN_TITLE_LENGTH:
            errors.append(f"Title too short (min {self.MIN_TITLE_LENGTH} chars): {len(title)} chars")

        # Check content length
        content = record.get('content', '')
        if content and len(content) < self.MIN_CONTENT_LENGTH:
            errors.append(f"Content too short (min {self.MIN_CONTENT_LENGTH} chars): {len(content)} chars")

        return len(errors) == 0, errors

    def validate_date(self, record: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate that published_date is present and in correct format.

        Args:
            record: Dictionary containing cleaned data

        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []

        published_date = record.get('published_date', '')
        if not published_date:
            errors.append("Missing published_date")
        else:
            # Check if it matches ISO format YYYY-MM-DDTHH:MM:SS
            iso_pattern = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$')
            if not iso_pattern.match(published_date):
                errors.append(f"Invalid date format (expected ISO format): {published_date}")

        return len(errors) == 0, errors

    def validate_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a single data record.

        Args:
            record: Dictionary containing cleaned data

        Returns:
            Dictionary with validation results including:
            - is_valid: boolean
            - errors: list of error messages
            - record: original record data
        """
        all_errors = []

        # Run all validation checks
        required_valid, required_errors = self.validate_required_fields(record)
        all_errors.extend(required_errors)

        url_valid, url_errors = self.validate_url(record.get('url', ''))
        all_errors.extend(url_errors)

        length_valid, length_errors = self.validate_content_length(record)
        all_errors.extend(length_errors)

        date_valid, date_errors = self.validate_date(record)
        all_errors.extend(date_errors)

        is_valid = len(all_errors) == 0

        # Update metrics
        self.total_records += 1
        if is_valid:
            self.valid_records += 1
        else:
            self.invalid_records += 1

        # Track field completeness
        for field in ['title', 'content', 'url', 'published_date', 'author', 'category']:
            self.field_total[field] += 1
            if record.get(field):
                self.field_completeness[field] += 1

        # Track validation failures
        for error in all_errors:
            # Extract the main error type
            error_type = error.split(':')[0]
            self.validation_failures[error_type] += 1

        return {
            'is_valid': is_valid,
            'errors': all_errors,
            'record': record
        }

    def validate_dataset(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Validate a list of data records.

        Args:
            records: List of dictionaries containing cleaned data

        Returns:
            List of validation results
        """
        return [self.validate_record(record) for record in records]

    def generate_quality_report(self) -> str:
        """
        Generate a quality metrics report.

        Returns:
            Formatted report string
        """
        report_lines = []
        report_lines.append("=" * 70)
        report_lines.append("DATA QUALITY REPORT")
        report_lines.append("=" * 70)
        report_lines.append("")

        # Overall statistics
        report_lines.append("OVERALL STATISTICS")
        report_lines.append("-" * 70)
        report_lines.append(f"Total records processed: {self.total_records}")
        report_lines.append(f"Valid records: {self.valid_records}")
        report_lines.append(f"Invalid records: {self.invalid_records}")

        if self.total_records > 0:
            valid_percentage = (self.valid_records / self.total_records) * 100
            report_lines.append(f"Validation success rate: {valid_percentage:.2f}%")
        report_lines.append("")

        # Field completeness
        report_lines.append("FIELD COMPLETENESS")
        report_lines.append("-" * 70)
        report_lines.append(f"{'Field':<20} {'Complete':<10} {'Total':<10} {'Percentage':<10}")
        report_lines.append("-" * 70)

        for field in ['title', 'content', 'url', 'published_date', 'author', 'category']:
            complete = self.field_completeness.get(field, 0)
            total = self.field_total.get(field, 0)
            percentage = (complete / total * 100) if total > 0 else 0
            report_lines.append(f"{field:<20} {complete:<10} {total:<10} {percentage:.2f}%")
        report_lines.append("")

        # Common validation failures
        report_lines.append("COMMON VALIDATION FAILURES")
        report_lines.append("-" * 70)

        if self.validation_failures:
            report_lines.append(f"{'Failure Type':<50} {'Count':<10}")
            report_lines.append("-" * 70)
            for failure, count in self.validation_failures.most_common():
                report_lines.append(f"{failure:<50} {count:<10}")
        else:
            report_lines.append("No validation failures detected.")
        report_lines.append("")

        report_lines.append("=" * 70)
        report_lines.append("END OF REPORT")
        report_lines.append("=" * 70)

        return "\n".join(report_lines)

    def reset_metrics(self):
        """Reset all metrics counters."""
        self.total_records = 0
        self.valid_records = 0
        self.invalid_records = 0
        self.field_completeness = Counter()
        self.field_total = Counter()
        self.validation_failures = Counter()


def main():
    """Example usage of the DataValidator class."""
    import json

    # Example cleaned data
    sample_records = [
        {
            "title": "Valid Article",
            "content": "This is a valid article with sufficient content length.",
            "url": "https://example.com/article",
            "published_date": "2024-01-15T10:30:00",
            "author": "John Doe",
            "category": "Technology"
        },
        {
            "title": "",
            "content": "Missing title",
            "url": "https://example.com/article2",
            "published_date": "2024-01-16T11:00:00",
            "author": "Jane Smith",
            "category": "Tech"
        },
        {
            "title": "Invalid URL",
            "content": "This article has an invalid URL format.",
            "url": "not-a-url",
            "published_date": "2024-01-17T12:00:00",
            "author": "Bob Johnson",
            "category": "News"
        }
    ]

    validator = DataValidator()
    results = validator.validate_dataset(sample_records)

    print("Validation Results:")
    for i, result in enumerate(results, 1):
        print(f"\nRecord {i}:")
        print(f"Valid: {result['is_valid']}")
        if result['errors']:
            print(f"Errors: {result['errors']}")

    print("\n" + validator.generate_quality_report())


if __name__ == "__main__":
    main()
