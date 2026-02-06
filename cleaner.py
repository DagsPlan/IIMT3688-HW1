"""
Data Cleaning Module

This module provides functions to clean raw scraped data including:
- Removing extra whitespace and HTML artifacts
- Normalizing text encoding
- Standardizing date formats to ISO format
- Handling special characters appropriately
"""

import re
import html
from datetime import datetime
from typing import Dict, Any, Optional


class DataCleaner:
    """Cleans raw scraped data to prepare it for validation and storage."""

    # Common date format patterns
    DATE_FORMATS = [
        "%Y-%m-%dT%H:%M:%S",           # 2024-01-15T10:30:00
        "%Y-%m-%dT%H:%M:%SZ",          # 2024-01-15T10:30:00Z
        "%Y-%m-%dT%H:%M:%S%z",         # 2024-01-15T10:30:00+00:00
        "%d-%m-%Y",                     # 15-02-2024
        "%Y/%m/%d %H:%M:%S",           # 2024/03/20 14:45:00
        "%Y-%m-%d",                     # 2024-04-10
        "%B %d, %Y",                    # May 15, 2024
        "%d-%m-%Y %H:%M",              # 20-07-2024 10:00
        "%m/%d/%Y",                     # 10/10/2024
    ]

    def clean_text(self, text: Optional[str]) -> str:
        """
        Clean text by removing HTML artifacts, extra whitespace, and normalizing encoding.

        Args:
            text: Raw text string to clean

        Returns:
            Cleaned text string
        """
        if not text or not isinstance(text, str):
            return ""

        # Decode HTML entities (e.g., &nbsp;, &amp;, &lt;, &gt;, &quot;)
        text = html.unescape(text)

        # Remove HTML tags (e.g., <br>, <p>, </p>, <br/>, etc.)
        text = re.sub(r'<[^>]+>', '', text)

        # Normalize whitespace (replace multiple spaces/tabs/newlines with single space)
        text = re.sub(r'\s+', ' ', text)

        # Strip leading and trailing whitespace
        text = text.strip()

        return text

    def clean_url(self, url: Optional[str]) -> str:
        """
        Clean and normalize URL.

        Args:
            url: Raw URL string to clean

        Returns:
            Cleaned URL string
        """
        if not url or not isinstance(url, str):
            return ""

        # Strip whitespace
        url = url.strip()

        # Ensure URL uses https if it uses http
        if url.startswith('http://'):
            url = url.replace('http://', 'https://', 1)

        return url

    def normalize_date(self, date_str: Optional[str]) -> Optional[str]:
        """
        Normalize date to ISO 8601 format (YYYY-MM-DDTHH:MM:SS).

        Args:
            date_str: Raw date string to normalize

        Returns:
            ISO formatted date string or None if parsing fails
        """
        if not date_str or not isinstance(date_str, str):
            return None

        date_str = date_str.strip()

        # Try each date format pattern
        for date_format in self.DATE_FORMATS:
            try:
                dt = datetime.strptime(date_str, date_format)
                # Return in ISO format without timezone info for consistency
                return dt.strftime("%Y-%m-%dT%H:%M:%S")
            except ValueError:
                continue

        # If no format matched, return None
        return None

    def clean_record(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clean a single data record.

        Args:
            record: Dictionary containing raw scraped data

        Returns:
            Dictionary with cleaned data
        """
        cleaned = {}

        # Clean text fields
        for field in ['title', 'content', 'author', 'category']:
            if field in record:
                cleaned[field] = self.clean_text(record.get(field))
            else:
                cleaned[field] = ""

        # Clean URL
        cleaned['url'] = self.clean_url(record.get('url'))

        # Normalize date
        published_date = self.normalize_date(record.get('published_date'))
        cleaned['published_date'] = published_date if published_date else ""

        return cleaned

    def clean_dataset(self, records: list) -> list:
        """
        Clean a list of data records.

        Args:
            records: List of dictionaries containing raw scraped data

        Returns:
            List of dictionaries with cleaned data
        """
        return [self.clean_record(record) for record in records]


def main():
    """Example usage of the DataCleaner class."""
    import json

    # Example raw data
    sample_record = {
        "title": "  Example Title   ",
        "content": "This is content&nbsp;with HTML&lt;br&gt;artifacts.   ",
        "url": "http://example.com/page",
        "published_date": "15-02-2024",
        "author": "John Doe  "
    }

    cleaner = DataCleaner()
    cleaned_record = cleaner.clean_record(sample_record)

    print("Original:")
    print(json.dumps(sample_record, indent=2))
    print("\nCleaned:")
    print(json.dumps(cleaned_record, indent=2))


if __name__ == "__main__":
    main()
