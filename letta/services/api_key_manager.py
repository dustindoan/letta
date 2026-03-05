import hashlib
import secrets
from typing import List, Optional

from sqlalchemy import select

from letta.log import get_logger
from letta.orm.api_key import ApiKey as ApiKeyModel
from letta.orm.errors import NoResultFound
from letta.otel.tracing import trace_method
from letta.schemas.api_key import ApiKey as PydanticApiKey, ApiKeyCreate, ApiKeyCreateResponse
from letta.server.db import db_registry
from letta.utils import enforce_types

logger = get_logger(__name__)

KEY_PREFIX = "sk-let-"
KEY_RANDOM_BYTES = 32  # 256-bit entropy


class ApiKeyManager:
    """Manager class for API key CRUD and lookup."""

    @staticmethod
    def _generate_key() -> str:
        """Generate a key in format sk-let-<random hex>."""
        return f"{KEY_PREFIX}{secrets.token_hex(KEY_RANDOM_BYTES)}"

    @staticmethod
    def _hash_key(key: str) -> str:
        """SHA-256 hash of the plaintext key."""
        return hashlib.sha256(key.encode("utf-8")).hexdigest()

    @enforce_types
    @trace_method
    async def create_api_key_async(self, request: ApiKeyCreate) -> ApiKeyCreateResponse:
        """Create a new API key for a user. Returns the plaintext key once."""
        plaintext = self._generate_key()
        key_hash = self._hash_key(plaintext)
        key_prefix = plaintext[:12]  # "sk-let-XXXXX"

        pydantic_key = PydanticApiKey(
            user_id=request.user_id,
            key_hash=key_hash,
            key_prefix=key_prefix,
            name=request.name,
        )

        async with db_registry.async_session() as session:
            orm_key = ApiKeyModel(**pydantic_key.model_dump(to_orm=True))
            await orm_key.create_async(session)
            result = orm_key.to_pydantic()

        return ApiKeyCreateResponse(**result.model_dump(), key=plaintext)

    @enforce_types
    @trace_method
    async def get_user_id_by_api_key_async(self, key: str) -> Optional[str]:
        """Resolve an API key to a user_id. Returns None if not found."""
        key_hash = self._hash_key(key)
        async with db_registry.async_session() as session:
            stmt = select(ApiKeyModel).where(
                ApiKeyModel.key_hash == key_hash,
                ApiKeyModel.is_deleted == False,  # noqa: E712
            )
            result = await session.execute(stmt)
            orm_key = result.scalar_one_or_none()
            if orm_key is None:
                return None
            return orm_key.user_id

    @enforce_types
    @trace_method
    async def list_api_keys_for_user_async(self, user_id: str) -> List[PydanticApiKey]:
        """List all API keys for a user (never returns plaintext)."""
        async with db_registry.async_session() as session:
            stmt = select(ApiKeyModel).where(
                ApiKeyModel.user_id == user_id,
                ApiKeyModel.is_deleted == False,  # noqa: E712
            )
            result = await session.execute(stmt)
            keys = result.scalars().all()
            return [k.to_pydantic() for k in keys]

    @enforce_types
    @trace_method
    async def delete_api_key_async(self, key_id: str) -> PydanticApiKey:
        """Hard-delete an API key by ID."""
        async with db_registry.async_session() as session:
            orm_key = await ApiKeyModel.read_async(db_session=session, identifier=key_id)
            result = orm_key.to_pydantic()
            await orm_key.hard_delete_async(session)
            return result
