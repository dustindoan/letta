from starlette.datastructures import MutableHeaders
from starlette.middleware.base import BaseHTTPMiddleware

from letta.log import get_logger
from letta.services.api_key_manager import ApiKeyManager

logger = get_logger(__name__)

KEY_PREFIX = "sk-let-"


class ApiKeyResolverMiddleware(BaseHTTPMiddleware):
    """Resolve Bearer tokens that look like API keys to user_ids.

    If the Authorization header contains a token starting with ``sk-let-``,
    look it up in the ``api_keys`` table.  When found, inject the resolved
    ``user_id`` header so downstream dependencies (``get_headers()``) pick it
    up, and mark ``request.state.api_key_authenticated = True`` so that
    ``CheckPasswordMiddleware`` can skip password validation.

    Tokens that don't match the prefix (or aren't found) pass through
    unmodified – this middleware never rejects a request.
    """

    def __init__(self, app, api_key_manager: ApiKeyManager):
        super().__init__(app)
        self.api_key_manager = api_key_manager

    async def dispatch(self, request, call_next):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[len("Bearer "):]
            if token.startswith(KEY_PREFIX):
                user_id = await self.api_key_manager.get_user_id_by_api_key_async(token)
                if user_id:
                    # Inject the resolved user_id so get_headers() picks it up
                    headers = MutableHeaders(scope=request.scope)
                    headers["user_id"] = user_id
                    request.state.api_key_authenticated = True
                else:
                    logger.warning("API key lookup failed for prefix %s", token[:12])

        return await call_next(request)
