from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.models import ConflitoError, DadoInvalidoError, ErroNegocio, NaoEncontradoError

CODIGOS_HTTP = {
    NaoEncontradoError: 404,
    ConflitoError: 409,
    DadoInvalidoError: 422,
    ErroNegocio: 422,  # rede de segurança: regra de negócio nunca vira 500
}


def _criar_handler(codigo: int):
    async def handler(request: Request, erro: ErroNegocio):
        return JSONResponse(status_code=codigo, content={"detail": erro.mensagem})

    return handler


def registrar_handlers(app: FastAPI) -> None:
    for classe, codigo in CODIGOS_HTTP.items():
        app.add_exception_handler(classe, _criar_handler(codigo))