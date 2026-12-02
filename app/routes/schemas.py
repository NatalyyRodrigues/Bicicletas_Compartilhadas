from enum import Enum
from typing import Optional

from pydantic import BaseModel


class TipoBicicleta(str, Enum):
    comum = "comum"
    eletrica = "eletrica"
    cargueira = "cargueira"


class BicicletaEntrada(BaseModel):
    identificador: int
    tipo: TipoBicicleta
    bateria: Optional[int] = None


class BicicletaAlterar(BaseModel):
    bateria: Optional[int] = None


class UsuarioEntrada(BaseModel):
    identificador: int
    nome: str


class ViagemEntrada(BaseModel):
    identificador: int
    bicicleta_id: int
    usuario_id: int


class ViagemFinalizar(BaseModel):
    minutos: int