from fastapi import APIRouter

from app.controllers.usuario_controller import UsuarioController
from app.routes.schemas import UsuarioEntrada

router = APIRouter(prefix="/api/usuarios", tags=["usuarios"])
controller = UsuarioController()


@router.post("", status_code=201)
def criar(dados: UsuarioEntrada):
    return controller.criar(dados.identificador, dados.nome)