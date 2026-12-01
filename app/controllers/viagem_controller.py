"""Controller para ciclo de vida de viagens e cálculo polimórfico de tarifa."""

from app.controllers.bicicleta_controller import BicicletaController
from app.controllers.usuario_controller import UsuarioController
from app.data.repositorio import Repositorio
from app.data.repositorio_json import RepositorioJson
from app.models import ConflitoError, NaoEncontradoError, Viagem


class ViagemController:
    """Orquestra início, finalização e cálculo de valor das viagens."""

    def __init__(
        self,
        repositorio_viagens: Repositorio | None = None,
        bicicleta_controller: BicicletaController | None = None,
        usuario_controller: UsuarioController | None = None,
    ):
        self._repo = repositorio_viagens or RepositorioJson("app/data/viagens.json")
        self._bike_ctrl = bicicleta_controller or BicicletaController()
        self._user_ctrl = usuario_controller or UsuarioController()

    def _para_dict(self, viagem: Viagem) -> dict:
        return {
            "identificador": viagem.identificador,
            "bicicleta_id": viagem.bicicleta.identificador,
            "usuario_id": viagem.usuario.identificador,
            "minutos": viagem.minutos,
            "finalizada": viagem.finalizada,
        }

    def _reconstituir_viagem(self, dados: dict) -> Viagem:
        """Reconstrói a composição Viagem(Bicicleta, Usuario) a partir dos JSONs."""
        dados_bike = self._bike_ctrl.buscar_por_id(dados["bicicleta_id"])
        dados_user = self._user_ctrl.buscar_por_id(dados["usuario_id"])

        bike = self._bike_ctrl.reconstituir_objeto(dados_bike)
        usuario = self._user_ctrl.reconstituir_objeto(dados_user)
        viagem = Viagem(dados["identificador"], bike, usuario)

        # Restaura estado persistido de viagens já encerradas
        if dados.get("finalizada", False):
            viagem._minutos = dados.get("minutos", 0)
            viagem._finalizada = True
        return viagem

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

        dados_bike = self._bike_ctrl.buscar_por_id(bicicleta_id)
        dados_user = self._user_ctrl.buscar_por_id(usuario_id)

        bike = self._bike_ctrl.reconstituir_objeto(dados_bike)
        usuario = self._user_ctrl.reconstituir_objeto(dados_user)

        viagem = Viagem(identificador, bike, usuario)
        viagem.iniciar()  # valida em_uso (409) e bateria > 20% (422) no model

        # Persiste o novo estado da bicicleta (em_uso=True) e cria a viagem
        self._bike_ctrl._repo.atualizar(bicicleta_id, self._bike_ctrl._para_dict(bike))
        return self._repo.criar(self._para_dict(viagem))

    def finalizar_viagem(self, identificador: int, minutos: int) -> dict:
        """Finaliza a viagem, libera a bicicleta e persiste o resultado."""
        registro = self.buscar_por_id(identificador)
        viagem = self._reconstituir_viagem(registro)

        viagem.finalizar(minutos)  # valida minutos > 0, não finalizada e libera bike

        dados_viagem = self._para_dict(viagem)
        self._repo.atualizar(identificador, dados_viagem)
        self._bike_ctrl._repo.atualizar(
            viagem.bicicleta.identificador,
            self._bike_ctrl._para_dict(viagem.bicicleta),
        )
        return dados_viagem

    def calcular_valor(self, identificador: int) -> dict:
        """Calcula o valor da viagem via polimorfismo (sem if/isinstance por tipo)."""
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
