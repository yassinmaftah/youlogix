from fastapi import APIRouter, Depends

from app.modules.auth.dependencies import (
    get_auth_service,
    get_current_user,
    require_roles,
)
from app.modules.auth.enums import UserRole
from app.modules.auth.model import User
from app.modules.auth.schemas import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse,
    DriverAccountRequest,
)
from app.modules.auth.service import AuthService


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
)
def register(
    data: RegisterRequest,
    service: AuthService = Depends(get_auth_service),
) -> UserResponse:

    return service.register(data)


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:

    return service.login(data)


@router.get("/me", response_model=UserResponse)
def me(
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
) -> UserResponse:

    return service.me(user)


@router.post(
    "/drivers",
    response_model=UserResponse,
    status_code=201,
    dependencies=[
        Depends(require_roles(UserRole.GESTIONNAIRE))
    ],
)
def create_driver_account(
    data: DriverAccountRequest,
    service: AuthService = Depends(get_auth_service),
) -> UserResponse:

    return service.create_driver_account(data)