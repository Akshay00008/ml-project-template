"""Evaluation harness. Build it BEFORE modelling and use it for every experiment.

Workflow phase: 03 (see docs/phases/).
This is a template stub: replace each NotImplementedError with your project code.
"""
from typing import Any


def evaluate(*args: Any, **kwargs: Any) -> Any:
    """Score one candidate on one split and return all metrics."""
    raise NotImplementedError("evaluate: implement in Phase 03")


if __name__ == "__main__":
    raise SystemExit("eval harness not implemented yet")
