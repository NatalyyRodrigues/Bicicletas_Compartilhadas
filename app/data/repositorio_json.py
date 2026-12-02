"""Implementação de repositório persistindo dados em arquivos JSON."""

import json
from pathlib import Path

from app.data.repositorio import Repositorio

PASTA_DADOS = Path(__file__).resolve().parent  # app/data, não importa de onde o uvicorn foi iniciado


class RepositorioJson(Repositorio):
    """Persiste uma coleção de registros (dicionários) em um arquivo .json."""

    def __init__(self, caminho_arquivo: str):
        self._caminho = Path(caminho_arquivo)
        self._garantir_arquivo()

    def _garantir_arquivo(self) -> None:
        """Cria os diretórios e o arquivo JSON com lista vazia, caso não existam."""
        self._caminho.parent.mkdir(parents=True, exist_ok=True)
        if not self._caminho.exists():
            self._salvar_todos([])

    def _ler_todos(self) -> list[dict]:
        texto = self._caminho.read_text(encoding="utf-8").strip()
        return json.loads(texto) if texto else []

    def _salvar_todos(self, registros: list[dict]) -> None:
        with self._caminho.open("w", encoding="utf-8") as arquivo:
            json.dump(registros, arquivo, ensure_ascii=False, indent=2)

    def listar(self) -> list[dict]:
        return self._ler_todos()

    def buscar_por_id(self, identificador: int) -> dict | None:
        for item in self._ler_todos():
            if item.get("identificador") == identificador:
                return item
        return None

    def criar(self, dados: dict) -> dict:
        registros = self._ler_todos()
        registros.append(dados)
        self._salvar_todos(registros)
        return dados

    def atualizar(self, identificador: int, dados: dict) -> dict | None:
        registros = self._ler_todos()
        for indice, item in enumerate(registros):
            if item.get("identificador") == identificador:
                registros[indice] = dados
                self._salvar_todos(registros)
                return dados
        return None

    def remover(self, identificador: int) -> bool:
        registros = self._ler_todos()
        novos_registros = [
            item for item in registros if item.get("identificador") != identificador
        ]
        if len(novos_registros) == len(registros):
            return False
        self._salvar_todos(novos_registros)
        return True
