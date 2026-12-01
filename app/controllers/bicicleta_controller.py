"""Controller para gerenciamento de bicicletas e conversão JSON <-> Domínio."""

from app.data.repositorio import Repositorio
from app.data.repositorio_json import RepositorioJson
from app.models import (
    Bicicleta,
    Cargueira,
    Comum,
    ConflitoError,
    DadoInvalidoError,
    Eletrica,
    NaoEncontradoError,
)


class BicicletaController:
    """Orquestra operações de CRUD e regras de bicicletas com persistência."""

    TIPOS_DISPONIVEIS = {
        "comum": Comum,
        "cargueira": Cargueira,
        "eletrica": Eletrica,
    }

    def __init__(self, repositorio: Repositorio | None = None):
        self._repo = repositorio or RepositorioJson("app/data/bicicletas.json")

    def _para_dict(self, bike: Bicicleta) -> dict:
        """Serializa um objeto Bicicleta para dicionário JSON."""
        dados = {
            "identificador": bike.identificador,
            "tipo": bike.TIPO,
            "em_uso": bike.em_uso,
            "status": bike.status,
        }
        if isinstance(bike, Eletrica):
            dados["bateria"] = bike.bateria
        return dados

    def reconstituir_objeto(self, dados: dict) -> Bicicleta:
        """Reconstrói a instância concreta do domínio a partir do dicionário JSON."""
        tipo = str(dados.get("tipo", "")).lower()
        classe = self.TIPOS_DISPONIVEIS.get(tipo)
        if not classe:
            raise DadoInvalidoError(
                f"Tipo de bicicleta inválido: '{tipo}'. Use comum, cargueira ou eletrica."
            )

        if classe is Eletrica:
            bateria = dados.get("bateria", 100)
            bike = Eletrica(dados["identificador"], bateria=bateria)
        else:
            bike = classe(dados["identificador"])

        # Restaura estado salvo em disco sem disparar nova validação de saída
        if dados.get("em_uso", False):
            bike._em_uso = True
        return bike

    def listar(self, tipo: str | None = None) -> list[dict]:
        """Lista todas as bicicletas, filtrando opcionalmente por ?tipo=."""
        registros = self._repo.listar()
        if tipo is None:
            return registros

        tipo_normalizado = tipo.strip().lower()
        if tipo_normalizado not in self.TIPOS_DISPONIVEIS:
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

    def criar(self, identificador: int, tipo: str, bateria: int | None = None) -> dict:
        """Instancia a bicicleta adequada (factory), valida regras e persiste."""
        if self._repo.buscar_por_id(identificador) is not None:
            raise ConflitoError(f"Já existe uma bicicleta com ID {identificador}.")

        dados_entrada = {"identificador": identificador, "tipo": tipo}
        if bateria is not None:
            dados_entrada["bateria"] = bateria

        bike = self.reconstituir_objeto(dados_entrada)
        return self._repo.criar(self._para_dict(bike))

    def atualizar(self, identificador: int, bateria: int | None = None) -> dict:
        """Atualiza atributos permitidos (ex.: recarga de bateria) validando via model."""
        registro = self.buscar_por_id(identificador)
        bike = self.reconstituir_objeto(registro)

        if bateria is not None:
            if not isinstance(bike, Eletrica):
                raise DadoInvalidoError("Apenas bicicletas elétricas possuem nível de bateria.")
            bike.bateria = bateria  # aciona o setter com validação 0..100 no model

        dados_atualizados = self._para_dict(bike)
        self._repo.atualizar(identificador, dados_atualizados)
        return dados_atualizados

    def remover(self, identificador: int) -> None:
        """Remove a bicicleta se ela não estiver em uso (regra validada no model)."""
        registro = self.buscar_por_id(identificador)
        bike = self.reconstituir_objeto(registro)
        bike.validar_remocao()  # lança ConflitoError (409) se _em_uso == True
        self._repo.remover(identificador)
