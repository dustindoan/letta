"""Add api_keys table for self-hosted key auth

Revision ID: c7d8e9f0a1b2
Revises: b2c3d4e5f6a8
Create Date: 2026-03-03

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from letta.settings import settings

# revision identifiers, used by Alembic.
revision: str = "c7d8e9f0a1b2"
down_revision: Union[str, None] = "b2c3d4e5f6a8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Skip this migration for SQLite
    if not settings.letta_pg_uri_no_default:
        return

    op.create_table(
        "api_keys",
        sa.Column("id", sa.VARCHAR(), nullable=False),
        sa.Column("user_id", sa.VARCHAR(), nullable=False),
        sa.Column("key_hash", sa.VARCHAR(), nullable=False),
        sa.Column("key_prefix", sa.VARCHAR(), nullable=False),
        sa.Column("name", sa.VARCHAR(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("is_deleted", sa.Boolean(), server_default=sa.text("FALSE")),
        sa.Column("_created_by_id", sa.VARCHAR(), nullable=True),
        sa.Column("_last_updated_by_id", sa.VARCHAR(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="api_keys_user_id_fkey"),
        sa.PrimaryKeyConstraint("id", name="api_keys_pkey"),
    )
    op.create_index("api_keys_idx_key_hash", "api_keys", ["key_hash"], unique=True)
    op.create_index("api_keys_idx_user_id", "api_keys", ["user_id"], unique=False)


def downgrade() -> None:
    # Skip this migration for SQLite
    if not settings.letta_pg_uri_no_default:
        return

    op.drop_index("api_keys_idx_user_id", table_name="api_keys")
    op.drop_index("api_keys_idx_key_hash", table_name="api_keys")
    op.drop_table("api_keys")
