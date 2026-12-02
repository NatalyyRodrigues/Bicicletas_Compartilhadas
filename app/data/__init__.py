"""Pacote da camada de persistência."""

from app.data.repositorio import Repositorio
from app.data.repositorio_json import PASTA_DADOS, RepositorioJson

__all__ = ["Repositorio", "RepositorioJson", "PASTA_DADOS"]

 