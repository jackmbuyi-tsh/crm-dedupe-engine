from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class Account(BaseModel):
    """A CRM account record as entered by users (messy on purpose)."""

    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    phone: str | None = None
    email: str | None = None  # main contact email
    website: str | None = None
    street: str | None = None
    city: str | None = None
    postal_code: str | None = None
