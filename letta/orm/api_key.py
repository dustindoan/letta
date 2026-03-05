from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from letta.orm.mixins import UserMixin
from letta.orm.sqlalchemy_base import SqlalchemyBase
from letta.schemas.api_key import ApiKey as PydanticApiKey


class ApiKey(SqlalchemyBase, UserMixin):
    """API Key ORM class"""

    __tablename__ = "api_keys"
    __pydantic_model__ = PydanticApiKey

    key_hash: Mapped[str] = mapped_column(String, nullable=False, doc="SHA-256 hash of the API key.")
    key_prefix: Mapped[str] = mapped_column(String, nullable=False, doc="First 12 chars of key for display.")
    name: Mapped[str] = mapped_column(String, nullable=True, doc="Human-readable name for this key.")
