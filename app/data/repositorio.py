"""Contrato abstrato para persistência de dados."""

from abc import ABC, abstractmethod


class Repositorio(ABC):
    """Classe abstrata que define as operações básicas de CRUD."""

    @abstractmethod
    def listar(self) -> list[dict]:
        """Retorna todos os registros armazenados."""

    @abstractmethod
    def buscar_por_id(self, identificador: int) -> dict | None:
        """Retorna um registro pelo identificador, ou None se não existir."""

    @abstractmethod
    def criar(self, dados: dict) -> dict:
        """Salva um novo registro e o retorna."""

    @abstractmethod
    def atualizar(self, identificador: int, dados: dict) -> dict | None:
        """Atualiza um registro existente pelo identificador."""

    @abstractmethod
    def remover(self, identificador: int) -> bool:
        """Remove um registro pelo identificador. Retorna True se removeu."""
