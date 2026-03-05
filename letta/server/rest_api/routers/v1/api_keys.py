from typing import TYPE_CHECKING, List

from fastapi import APIRouter, Body, Depends, Path, Query

from letta.schemas.api_key import ApiKey, ApiKeyCreate, ApiKeyCreateResponse
from letta.server.rest_api.dependencies import get_letta_server

if TYPE_CHECKING:
    from letta.server.server import SyncServer

router = APIRouter(prefix="/api-keys", tags=["api-keys", "admin"])


@router.post("/", tags=["admin"], response_model=ApiKeyCreateResponse, operation_id="create_api_key")
async def create_api_key(
    request: ApiKeyCreate = Body(...),
    server: "SyncServer" = Depends(get_letta_server),
):
    """Create a new API key for a user. The plaintext key is returned only once."""
    return await server.api_key_manager.create_api_key_async(request)


@router.get("/", tags=["admin"], response_model=List[ApiKey], operation_id="list_api_keys")
async def list_api_keys(
    user_id: str = Query(..., description="The user ID to list keys for."),
    server: "SyncServer" = Depends(get_letta_server),
):
    """List all API keys for a user (plaintext keys are never returned)."""
    return await server.api_key_manager.list_api_keys_for_user_async(user_id)


@router.delete("/{key_id}", tags=["admin"], response_model=ApiKey, operation_id="delete_api_key")
async def delete_api_key(
    key_id: str = Path(..., description="The API key ID to delete."),
    server: "SyncServer" = Depends(get_letta_server),
):
    """Delete an API key by ID."""
    return await server.api_key_manager.delete_api_key_async(key_id)
