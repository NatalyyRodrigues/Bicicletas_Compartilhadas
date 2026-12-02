"""Controller para gerenciamento de bicicletas (orquestra models e repositório)."""

from app.data import PASTA_DADOS, Repositorio, RepositorioJson
from app.models import (
    TIPOS_BICICLETA,
    Bicicleta,
    ConflitoError,
    DadoInvalidoError,
    NaoEncontradoError,
    criar_bicicleta,
)


class BicicletaController:
    """Orquestra operações de CRUD e regras de bicicletas com persistência."""

    def __init__(self, repositorio: Repositorio | None = None):
        self._repo = repositorio or RepositorioJson(PASTA_DADOS / "bicicletas.json")

    def listar(self, tipo: str | None = None) -> list[dict]:
        """Lista todas as bicicletas, filtrando opcionalmente por ?tipo=."""
        registros = self._repo.listar()
        if tipo is None:
            return registros

        tipo_normalizado = tipo.strip().lower()
        if tipo_normalizado not in TIPOS_BICICLETA:
            raise DadoInvalidoError(
                f"Tipo '{tipo}' inválido para filtro. Use comum, cargueira ou eletrica."
            )
        return [item for item in registros if item.get("tipo") == tipo_normalizado]

    def buscar_por_id(self, identificador: int) -> dict:
        """Busca uma bicicleta pelo ID ou lança NaoEncontradoError (404)."""
        registro = self._repo.buscar_por_id(identificador)
        if not registro:
            raise NaoEncontradoError(f"Bicicleta com ID {identificador} não encontrada.")
        return registro

    def obter(self, identificador: int) -> Bicicleta:
        """Devolve o OBJETO bicicleta (usado pelo ViagemController)."""
        return criar_bicicleta(self.buscar_por_id(identificador))

    def persistir(self, bicicleta: Bicicleta) -> None:
        """Grava o estado atual do objeto (usado pelo ViagemController)."""
        self._repo.atualizar(bicicleta.identificador, bicicleta.to_dict())

    def criar(self, identificador: int, tipo: str, bateria: int | None = None) -> dict:
        """Cria a bicicleta da classe certa, valida no model e persiste."""
        if self._repo.buscar_por_id(identificador) is not None:
            raise ConflitoError(f"Já existe uma bicicleta com ID {identificador}.")

        dados = {"identificador": identificador, "tipo": tipo}
        if bateria is not None:
            dados["bateria"] = bateria

        bicicleta = criar_bicicleta(dados)  # o model valida (422)
        return self._repo.criar(bicicleta.to_dict())

    def atualizar(self, identificador: int, bateria: int | None = None) -> dict:
        """Altera campos editáveis: cada tipo de bicicleta sabe o que aceita."""
        bicicleta = self.obter(identificador)
        bicicleta.alterar({"bateria": bateria})
        self.persistir(bicicleta)
        return bicicleta.to_dict()

    def remover(self, identificador: int) -> None:
        """Remove a bicicleta se ela não estiver em uso (regra validada no model)."""
        bicicleta = self.obter(identificador)
        bicicleta.validar_remocao()  # lança ConflitoError (409) se estiver em uso
        self._repo.remover(identificador)