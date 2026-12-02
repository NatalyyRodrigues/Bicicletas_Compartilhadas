from fastapi import APIRouter

from app.controllers.viagem_controller import ViagemController
from app.routes.schemas import ViagemEntrada, ViagemFinalizar

router = APIRouter(prefix="/api/viagens", tags=["viagens"])
controller = ViagemController()


@router.post("", status_code=201)
def iniciar(dados: ViagemEntrada):
    return controller.iniciar_viagem(dados.identificador, dados.bicicleta_id, dados.usuario_id)


@router.get("/{id}")
def buscar(id: int):
    return controller.buscar_por_id(id)


@router.patch("/{id}/finalizar")
def finalizar(id: int, dados: ViagemFinalizar):
    return controller.finalizar_viagem(id, dados.minutos)


@router.get("/{id}/valor")
def valor(id: int):
    return controller.calcular_valor(id)