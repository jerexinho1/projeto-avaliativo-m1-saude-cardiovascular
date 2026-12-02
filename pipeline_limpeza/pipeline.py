"""Classe principal que coordena todas as etapas."""

import time

from . import config
from .divisor import DivisorDados
from .exportador import ExportadorDados, calcular_hash
from .leitor import LeitorDados
from .limpador import LimpadorDados
from .registro import configurar_log
from .validador import ValidadorDados
from .visualizador import VisualizadorDados


class PipelineLimpeza:
    """
    Coordena a pipeline, da leitura da base bruta a exportacao de treino
    e teste. Cada etapa e feita por uma classe com uma unica responsabilidade.
    """

    def __init__(self, caminho_bruto=config.ARQUIVO_BRUTO):
        """
        Parametros:
            caminho_bruto (Path): base original (.zip). Nunca e modificada.
        """
        self.caminho_bruto = caminho_bruto
        self.logger = configurar_log(config.ARQUIVO_LOG)
        self.leitor = LeitorDados(self.logger)
        self.validador = ValidadorDados(self.logger)
        self.visualizador = VisualizadorDados(self.logger)
        self.limpador = LimpadorDados(self.logger)
        self.divisor = DivisorDados(self.logger)
        self.exportador = ExportadorDados(self.logger)

    def executar(self):
        """
        Executa todas as etapas na ordem correta.

        Retorno:
            tupla (treino, teste) tratados.
        """
        inicio = time.time()
        self.logger.info("=" * 70)
        self.logger.info("INICIO DA PIPELINE")
        hash_entrada = calcular_hash(self.caminho_bruto)
        self.logger.info(f"ENTRADA | hash do arquivo bruto: {hash_entrada}")

        try:
            # Fase 1: leitura e inspecao
            df = self.leitor.ler(self.caminho_bruto)
            self.validador.inspecionar(df)
            relatorio = self.validador.verificar_qualidade(df)
            self.visualizador.gerar_todos(df, relatorio)

            # Fase 2 (parte fixa): regras do dicionario, antes da divisao
            df = self.limpador.remover_copias_exatas(df)
            df = self.limpador.marcar_invalidos(df)

            # Fase 4: divisao ANTES de aprender qualquer regra dos dados
            treino, teste = self.divisor.dividir(df)

            # Fases 2 e 3 (parte aprendida): ajusta no treino, aplica nos dois
            self.limpador.ajustar(treino)
            treino = self.limpador.aplicar(treino, "treino")
            teste = self.limpador.aplicar(teste, "teste")

            # Fase 6: verificacao, exportacao e conferencia
            self.validador.validar_saida(treino, "treino")
            self.validador.validar_saida(teste, "teste")
            self.exportador.exportar(treino, teste)
            conferido = self.exportador.conferir()

        except Exception as erro:
            self.logger.exception(f"ERRO | a pipeline foi interrompida: {erro}")
            raise

        preservada = calcular_hash(self.caminho_bruto) == hash_entrada
        nivel = self.logger.info if preservada else self.logger.error
        nivel(f"ENTRADA | arquivo bruto preservado sem alteracoes: {'OK' if preservada else 'FALHOU'}")
        if not conferido:
            self.logger.warning("FIM | a conferencia encontrou problemas; veja as linhas acima")
        self.logger.info(f"FIM DA PIPELINE | duracao: {time.time() - inicio:.1f} s")
        return treino, teste
