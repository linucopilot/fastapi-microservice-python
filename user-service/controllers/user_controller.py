from fastapi import APIRouter, Depends, HTTPException, Request

from dto.userlist_request import UserListRequest, UserRequest

router = APIRouter(prefix="/users", tags=["users"])

def get_user_repository(request: Request):
    return request.app.state.user_repository


def require_current_user(request: Request):
    security = request.app.state.security
    return security.require_current_user(request.headers.get("authorization"))


@router.post("/selectUser")
def list_users(
    payload: UserListRequest,
    current_user: dict = Depends(require_current_user),
    user_repository=Depends(get_user_repository),
):
    users = user_repository.select_users(
        username=payload.username,
        email=payload.email,
        page=payload.page,
        size=payload.size,
    )
    total = user_repository.count_users(
        username=payload.username,
        email=payload.email,
    )
    return {
        "items": users,
        "page": payload.page,
        "size": payload.size,
        "total": total,
    }


@router.post("/selectById")
def get_user(
    payload: UserRequest,
    # current_user: dict = Depends(require_current_user),
    user_repository=Depends(get_user_repository),
):
    user = user_repository.select_user_by_id(payload.user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
