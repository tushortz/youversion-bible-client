"""Python client for the official YouVersion Platform API."""

from . import auth
from .client import Client, YouVersionError
from .usfm import UsfmReference, get_adjacent_chapter, parse_usfm_reference

__all__ = [
    "Client",
    "UsfmReference",
    "YouVersionError",
    "auth",
    "get_adjacent_chapter",
    "parse_usfm_reference",
]
