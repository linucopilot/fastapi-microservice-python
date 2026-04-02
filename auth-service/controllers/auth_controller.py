from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["auth"])

class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/login")
def login(credentials: LoginRequest, request: Request):
    auth_repository = request.app.state.auth_repository
    create_access_token = request.app.state.create_access_token
    access_token_expire_minutes = request.app.state.access_token_expire_minutes

    user = auth_repository.find_user_by_username(credentials.username)
    if user is None or user["password"] != credentials.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token(credentials.username, user["roles"])
    return {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": access_token_expire_minutes * 60,
        "user": {
            "username": credentials.username,
            "roles": user["roles"],
        },
    }
