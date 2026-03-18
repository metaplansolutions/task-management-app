"""Session-based authentication using itsdangerous signed cookies."""

from fastapi import HTTPException, Request, Response
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

SECRET_KEY = "task-management-app-secret-change-in-production"
COOKIE_NAME = "session"
MAX_AGE_SECONDS = 60 * 60 * 24 * 7  # 7 days


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(SECRET_KEY)


def create_session(response: Response, user_id: int) -> None:
    """Sign user_id into a cookie and attach it to the response."""
    token = _serializer().dumps({"user_id": user_id})
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        max_age=MAX_AGE_SECONDS,
        samesite="lax",
    )


def get_current_user_id(request: Request) -> int | None:
    """Read and validate the session cookie. Returns user_id or None."""
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    try:
        data = _serializer().loads(token, max_age=MAX_AGE_SECONDS)
        return data.get("user_id")
    except (BadSignature, SignatureExpired, Exception):
        return None


def require_auth(request: Request) -> int:
    """Return user_id or raise 401 if not authenticated."""
    user_id = get_current_user_id(request)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user_id
