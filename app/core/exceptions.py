"""Domain-level exceptions for controlled error handling."""


class ContractAnalyzerError(Exception):
    """Base class for application domain errors."""

    status_code: int = 500
    detail: str = "Internal error while analyzing the contract."

    def __init__(self, detail: str | None = None) -> None:
        if detail is not None:
            self.detail = detail
        super().__init__(self.detail)


class UnsupportedFileTypeError(ContractAnalyzerError):
    """Raised when an uploaded file type is not supported."""

    status_code = 415
    detail = "Unsupported file type."


class FileTooLargeError(ContractAnalyzerError):
    """Raised when an uploaded file exceeds the configured size limit."""

    status_code = 413
    detail = "Uploaded file exceeds the maximum allowed size."


class DocumentParsingError(ContractAnalyzerError):
    """Raised when the document text cannot be extracted."""

    status_code = 422
    detail = "The document could not be parsed."


class EmptyDocumentError(ContractAnalyzerError):
    """Raised when the extracted document contains no usable text."""

    status_code = 422
    detail = "The document does not contain extractable text."


class LLMProviderConfigError(ContractAnalyzerError):
    """Raised when the configured LLM provider is misconfigured."""

    status_code = 500
    detail = "The configured LLM provider is not properly set up."


class LLMInvocationError(ContractAnalyzerError):
    """Raised when an LLM call fails after retries."""

    status_code = 502
    detail = "The language model could not process the request."
