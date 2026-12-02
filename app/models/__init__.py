"""Camada de domínio: classes do tema e exceções de negócio."""

from app.models.bicicleta import Bicicleta, Cargueira, Comum, Eletrica, TIPOS_BICICLETA, criar_bicicleta
from app.models.excecoes import (
    ConflitoError,
    DadoInvalidoError,
    ErroNegocio,
    NaoEncontradoError
   
)
from app.models.usuario import Usuario
from app.models.viagem import Viagem

__all__ = [
    "Bicicleta",
    "Comum",
    "Eletrica",
    "Cargueira",
    "Usuario",
    "Viagem",
    "ErroNegocio",
    "NaoEncontradoError",
    "ConflitoError",
    "DadoInvalidoError",
    "TIPOS_BICICLETA",
    "criar_bicicleta",
]