from typing import Literal

from pydantic import BaseModel


class Ticket(BaseModel):
    """The structure we want the model to return for every support message."""

    category: Literal["billing", "bug", "feature", "other"]
    priority: Literal["low", "medium", "high"]
    summary: str
