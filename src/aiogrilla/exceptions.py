# src/aiogrilla/exceptions.py
class GrillaError(Exception):
    """Base error."""


class GrillaAuthError(GrillaError):
    """Login/token/credential failure that needs user reauth."""


class GrillaConnectionError(GrillaError):
    """Transient/cloud/network failure that is worth retrying."""


class GrillaDependencyError(GrillaError):
    """A required library (awscrt or awsiot) failed to import.

    This usually means the library was upgraded on disk while an older version was already
    loaded in this process. Retrying does not help; restarting the process does.
    """
