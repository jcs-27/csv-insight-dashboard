"""
Custom exceptions for csv_insight.

Using specific exception types (instead of generic Exception/ValueError
everywhere) makes error handling in the CLI predictable and makes the
codebase easier to extend later without breaking existing error handling.
"""


class CSVInsightError(Exception):
    """Base class for all csv_insight errors."""


class FileNotFoundOrUnreadableError(CSVInsightError):
    """Raised when the input path doesn't exist or can't be opened."""


class EmptyDataError(CSVInsightError):
    """Raised when the CSV has no rows, or no columns, to analyze."""


class UnsupportedFileTypeError(CSVInsightError):
    """Raised when the input file doesn't look like a CSV."""
