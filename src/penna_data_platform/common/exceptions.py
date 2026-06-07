"""Domain exceptions used by the platform."""


class PennaDataPlatformError(Exception):
    """Base exception for platform errors."""


class ContractError(PennaDataPlatformError):
    """Raised when a data contract is invalid."""


class SourceSchemaError(PennaDataPlatformError):
    """Raised when the source schema does not match the contract."""


class DataFrameValidationError(PennaDataPlatformError):
    """Raised when extracted data does not match the contract."""


class StorageError(PennaDataPlatformError):
    """Raised when cloud/object storage operations fail."""


class LoadError(PennaDataPlatformError):
    """Raised when loading extracted data to the target database fails."""
