"""Small reusable validation primitives; diagnostics never echo input values."""

from datetime import date
from typing import Any, cast


class RegistryError(ValueError):
    """A safe field-level diagnostic without echoing arbitrary input values."""


def require(condition: bool, path: str, reason: str) -> None:
    if not condition:
        raise RegistryError(f"{path}: {reason}")


def fields(value: Any, names: set[str], path: str) -> None:
    require(
        isinstance(value, dict) and set(cast(dict[str, Any], value)) == names,
        path,
        "missing/unknown fields",
    )


def text(value: Any, path: str, nullable: bool = False) -> None:
    require(
        (nullable and value is None) or (isinstance(value, str) and 0 < len(value) <= 3000),
        path,
        "expected nonempty bounded text or explicit null where allowed",
    )


def strings(value: Any, path: str, nonempty: bool = True) -> None:
    require(isinstance(value, list), path, "expected text list")
    require(not nonempty or bool(value), path, "empty list")
    for entry in value:
        text(entry, path)
    require(len(value) == len(set(value)), path, "duplicate entries")


def iso_date(value: Any, path: str) -> None:
    require(isinstance(value, str), path, "expected ISO date")
    try:
        require(date.fromisoformat(value).isoformat() == value, path, "expected ISO date")
    except ValueError as error:
        raise RegistryError(f"{path}: invalid ISO date") from error
