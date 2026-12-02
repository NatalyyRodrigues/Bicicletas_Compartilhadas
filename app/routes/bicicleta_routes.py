from typing import Optional

from fastapi import APIRouter, Response

from app.controllers.bicicleta_controller import BicicletaController
from app.routes.schemas import BicicletaAlterar, BicicletaEntrada, TipoBicicleta

router = APIRouter(prefix="/api/bicicletas", tags=["bicicletas"])
controller = BicicletaController()


@router.get("")
def listar(tipo: Optional[TipoBicicleta] = None):
    return controller.listar(tipo.value if tipo else None)


@router.get("/{id}")
def buscar(id: int):
    return controller.buscar_por_id(id)


@router.post("", status_code=201)
def criar(dados: BicicletaEntrada):
    return controller.criar(dados.identificador, dados.tipo.value, dados.bateria)


@router.patch("/{id}")
def alterar(id: int, dados: BicicletaAlterar):
    return controller.atualizar(id, dados.bateria)


@router.delete("/{id}", status_code=204)
def remover(id: int):
    controller.remover(id)
    return Response(status_code=204)