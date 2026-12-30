class TalkGPTError(Exception):
    """Base class for errors that are shown to the user without a traceback."""


class ConfigError(TalkGPTError):
    """Invalid or missing configuration, including missing optional packages."""


class ProviderError(TalkGPTError):
    """A speech or language provider failed while handling a request."""


class EndOfInput(Exception):
    """Raised by a listener when there will be no more input."""
