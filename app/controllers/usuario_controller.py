"""Controller para gerenciamento de usuários."""

from app.data.repositorio import Repositorio
from app.data.repositorio_json import RepositorioJson
from app.models import ConflitoError, NaoEncontradoError, Usuario


class UsuarioController:
    """Orquestra criação, busca e listagem de usuários."""

    def __init__(self, repositorio: Repositorio | None = None):
        self._repo = repositorio or RepositorioJson("app/data/usuarios.json")

    def _para_dict(self, usuario: Usuario) -> dict:
        return {
            "identificador": usuario.identificador,
            "nome": usuario.nome,
        }

    def reconstituir_objeto(self, dados: dict) -> Usuario:
        return Usuario(dados["identificador"], dados["nome"])

    def listar(self) -> list[dict]:
        return self._repo.listar()

    def buscar_por_id(self, identificador: int) -> dict:
        registro = self._repo.buscar_por_id(identificador)
        if not registro:
            raise NaoEncontradoError(f"Usuário com ID {identificador} não encontrado.")
        return registro

    def criar(self, identificador: int, nome: str) -> dict:
        if self._repo.buscar_por_id(identificador) is not None:
            raise ConflitoError(f"Já existe um usuário com ID {identificador}.")

        usuario = Usuario(identificador, nome)  # valida ID > 0 e nome não vazio no model
        return self._repo.criar(self._para_dict(usuario))
