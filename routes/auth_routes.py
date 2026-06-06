from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from database import get_db
from services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/login")
async def login_page(request: Request):
    return request.app.state.templates.TemplateResponse("auth/login.html", {"request": request})


@router.api_route("/api/login", methods=["GET", "POST"])
async def api_login(
    request: Request,
    username: str = Form(None),
    password: str = Form(None),
    db: Session = Depends(get_db),
):
    if request.method == "GET":
        return JSONResponse(content={"detail": "Please use POST method"})

    user = UserService.authenticate(db, username, password)
    if not user:
        return request.app.state.templates.TemplateResponse(
            "auth/login.html",
            {"request": request, "error": "用户名或密码错误"},
            status_code=401,
        )

    token = UserService.create_token({"sub": user.username, "user_id": user.id, "role": user.role})
    request.session["access_token"] = token
    request.session["username"] = user.username
    request.session["user_role"] = user.role
    return RedirectResponse(url="/dashboard", status_code=302)


@router.get("/api/logout")
async def api_logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/auth/login", status_code=302)