"""Synchronous notebook DAG invalidation; execution state never grants data rights."""

from collections.abc import Callable
from typing import Any

PARENTS = {
    "environment": (),
    "drive": ("environment",),
    "folders": ("drive",),
    "preflight": ("folders",),
    "download": ("preflight",),
    "integrity": ("download",),
    "extraction": ("integrity",),
    "audit": ("extraction",),
    "annotations": ("audit",),
    "quality": ("annotations",),
    "viewer": ("quality",),
    "report": ("quality",),
}


class InspectionSession:
    def __init__(self) -> None:
        self.state = dict.fromkeys(PARENTS, False)
        self.values: dict[str, Any] = {}

    def invalidate(self, name: str) -> None:
        if name not in PARENTS:
            raise ValueError("Unknown inspection step.")
        affected = {name}
        while True:
            expanded = affected | {
                step for step, parents in PARENTS.items() if affected.intersection(parents)
            }
            if expanded == affected:
                break
            affected = expanded
        for step in affected:
            self.state[step] = False
            self.values.pop(step, None)

    def run(self, name: str, function: Callable[[], Any]) -> bool:
        self.invalidate(name)
        if not all(self.state[parent] for parent in PARENTS[name]):
            return False
        try:
            result = function()
        except Exception:
            # Notebook prints only fixed diagnostics, never private paths/media.
            return False
        self.values[name] = result
        self.state[name] = True
        return True
