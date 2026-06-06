from fastapi import Request
from fastapi.responses import RedirectResponse
from starlette.middleware.base import BaseHTTPMiddleware
from services.user_service import UserService


class AuthMiddleware(BaseHTTPMiddleware):
    PUBLIC_PATHS = [
        "/auth/login", "/auth/api/login", "/auth/api/logout",
        "/health", "/static/",
    ]

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if any(path.startswith(p) for p in self.PUBLIC_PATHS):
            return await call_next(request)

        if path.startswith("/api/"):
            exc_public = ["/auth/api/login"]
            if any(path.startswith(p) for p in exc_public):
                return await call_next(request)
            token = request.session.get("access_token")
            if not token:
                from fastapi.responses import JSONResponse
                return JSONResponse(status_code=401, content={"detail": "Unauthorized"})
            payload = UserService.decode_token(token)
            if not payload:
                return JSONResponse(status_code=401, content={"detail": "Invalid or expired token"})
        else:
            token = request.session.get("access_token")
            if not token:
                return RedirectResponse(url="/auth/login", status_code=302)
            payload = UserService.decode_token(token)
            if not payload:
                request.session.clear()
                return RedirectResponse(url="/auth/login", status_code=302)

        return await call_next(request)