"""Demo backup mode: save real results once, replay them if the API fails on stage.

Owner: roadkill. gateway.ask() calls these; see "Demo backup mode" in AGENTS.md.
DEMO_RECORD=1 saves each result; DEMO_MODE=1 replays them with no API calls.
"""

import os
from pathlib import Path

from pydantic import BaseModel

SAVED = Path(__file__).parent / "demo_saved"


def replaying() -> bool:
    return os.environ.get("DEMO_MODE") == "1"


def recording() -> bool:
    return os.environ.get("DEMO_RECORD") == "1"


def save(name: str, result: BaseModel) -> None:
    """Save a result under a name, but only while DEMO_RECORD=1."""
    if recording():
        SAVED.mkdir(exist_ok=True)
        (SAVED / f"{name}.json").write_text(result.model_dump_json(indent=2))


def load[T: BaseModel](name: str, model: type[T]) -> T:
    """Return the saved result for a name, as the given Pydantic model."""
    path = SAVED / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(
            f"No saved demo result for '{name}'. Run the flow once with DEMO_RECORD=1."
        )
    return model.model_validate_json(path.read_text())
