"""Controller para ciclo de vida de viagens e cálculo polimórfico de tarifa."""

from app.controllers.bicicleta_controller import BicicletaController
from app.controllers.usuario_controller import UsuarioController
from app.data import PASTA_DADOS, Repositorio, RepositorioJson
from app.models import ConflitoError, NaoEncontradoError, Viagem


class ViagemController:
    """Orquestra início, finalização e cálculo de valor das viagens."""

    def __init__(
        self,
        repositorio_viagens: Repositorio | None = None,
        bicicleta_controller: BicicletaController | None = None,
        usuario_controller: UsuarioController | None = None,
    ):
        self._repo = repositorio_viagens or RepositorioJson(PASTA_DADOS / "viagens.json")
        self._bike_ctrl = bicicleta_controller or BicicletaController()
        self._user_ctrl = usuario_controller or UsuarioController()

    def _reconstituir_viagem(self, dados: dict) -> Viagem:
        """Monta a composição Viagem(Bicicleta, Usuario) a partir dos JSONs."""
        bike = self._bike_ctrl.obter(dados["bicicleta_id"])
        usuario = self._user_ctrl.obter(dados["usuario_id"])
        return Viagem.de_dict(dados, bike, usuario)

    def listar(self) -> list[dict]:
        return self._repo.listar()

    def buscar_por_id(self, identificador: int) -> dict:
        registro = self._repo.buscar_por_id(identificador)
        if not registro:
            raise NaoEncontradoError(f"Viagem com ID {identificador} não encontrada.")
        return registro

    def iniciar_viagem(
        self, identificador: int, bicicleta_id: int, usuario_id: int
    ) -> dict:
        """Inicia uma viagem validando regras no model e atualizando os JSONs."""
        if self._repo.buscar_por_id(identificador) is not None:
            raise ConflitoError(f"Já existe uma viagem com ID {identificador}.")

        bike = self._bike_ctrl.obter(bicicleta_id)  # 404 se não existe
        usuario = self._user_ctrl.obter(usuario_id)  # 404 se não existe

        viagem = Viagem(identificador, bike, usuario)
        viagem.iniciar()  # valida em_uso (409) e bateria > 20% (422) no model

        self._bike_ctrl.persistir(bike)  # a bicicleta agora está em uso
        return self._repo.criar(viagem.to_dict())

    def finalizar_viagem(self, identificador: int, minutos: int) -> dict:
        """Finaliza a viagem, libera a bicicleta e persiste o resultado."""
        registro = self.buscar_por_id(identificador)
        viagem = self._reconstituir_viagem(registro)

        viagem.finalizar(minutos)  # valida minutos > 0, não finalizada e libera bike

        self._repo.atualizar(identificador, viagem.to_dict())
        self._bike_ctrl.persistir(viagem.bicicleta)  # a bicicleta foi liberada
        return viagem.to_dict()

    def calcular_valor(self, identificador: int) -> dict:
        """Calcula o valor da viagem via polimorfismo (sem if por tipo)."""
        registro = self.buscar_por_id(identificador)
        viagem = self._reconstituir_viagem(registro)

        valor = viagem.calcular_valor()  # delega para self.bicicleta.tarifa(minutos)
        return {
            "viagem_id": viagem.identificador,
            "bicicleta_id": viagem.bicicleta.identificador,
            "tipo_bicicleta": viagem.bicicleta.TIPO,
            "minutos": viagem.minutos,
            "valor_total": valor,
        }