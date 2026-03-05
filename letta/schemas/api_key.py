from datetime import datetime
from typing import Optional

from pydantic import Field

from letta.schemas.letta_base import LettaBase


class ApiKeyBase(LettaBase):
    __id_prefix__ = "api_key"


class ApiKey(ApiKeyBase):
    """Representation of an API key (never includes the plaintext key)."""

    id: str = ApiKeyBase.generate_id_field()
    user_id: str = Field(..., description="The user this key belongs to.")
    key_hash: str = Field(..., description="SHA-256 hash of the API key.")
    key_prefix: str = Field(..., description="First 12 chars of key for identification.")
    name: Optional[str] = Field(None, description="Human-readable name for this key.")
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow, description="The creation date of the API key.")
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow, description="The update date of the API key.")
    is_deleted: bool = Field(False, description="Whether this API key is deleted or not.")


class ApiKeyCreate(ApiKeyBase):
    """Request body for creating an API key."""

    user_id: str = Field(..., description="The user to create the key for.")
    name: Optional[str] = Field(None, description="Human-readable name for the key.")


class ApiKeyCreateResponse(ApiKey):
    """Response returned only on creation — includes the plaintext key (shown once)."""

    key: str = Field(..., description="The plaintext API key. Only returned at creation time.")
