class PyCapCutError(Exception):
    """Base exception for all pycapcut errors."""


class TrackNotFoundError(PyCapCutError):
    """Raised when a track lookup by name fails."""


class MaterialNotFoundError(PyCapCutError):
    """Raised when a material lookup by id fails."""


class DuplicateTrackNameError(PyCapCutError):
    """Raised when adding a track whose name is already in use."""
