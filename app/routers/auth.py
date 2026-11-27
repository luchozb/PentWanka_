from fastapi import APIRouter, status

from app.schemas.auth import (
    GoogleRequest,
    LoginRequest,
    RecuperacionPasswordRequest,
    RecuperacionPasswordResponse,
    RegistroRequest,
    RegistroResponse,
    ReniecResponse,
    TokenResponse,
)
from app.schemas.common import Dni
from app.services import auth_service


router = APIRouter(prefix="/auth", tags=["Autenticación y Registro Cívico"])


@router.post("/registro", response_model=RegistroResponse, status_code=status.HTTP_201_CREATED)
def registro(payload: RegistroRequest) -> RegistroResponse:
    return auth_service.registrar(payload)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    return auth_service.login(payload)


@router.post("/google", response_model=TokenResponse)
def google(payload: GoogleRequest) -> TokenResponse:
    return auth_service.continuar_con_google(payload)


@router.post("/recuperar-password", response_model=RecuperacionPasswordResponse)
def recuperar_password(payload: RecuperacionPasswordRequest) -> RecuperacionPasswordResponse:
    return auth_service.recuperar_password(payload)


@router.get("/validar-reniec/{dni}", response_model=ReniecResponse)
def validar_reniec(dni: Dni) -> ReniecResponse:
    return auth_service.validar_reniec(dni)
