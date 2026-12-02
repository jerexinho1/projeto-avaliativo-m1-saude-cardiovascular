"""Exportacao e conferencia dos arquivos finais."""

import hashlib

import pandas as pd

from . import config


def calcular_hash(caminho):
    """
    Calcula a impressao digital (SHA-256) de um arquivo.

    Se duas execucoes geram o mesmo hash, os arquivos sao identicos:
    e a prova de que a pipeline e reprodutivel.
    """
    sha = hashlib.sha256()
    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            sha.update(bloco)
    return sha.hexdigest()[:16]


class ExportadorDados:
    """Exporta treino e teste em arquivos separados e confere o resultado."""

    def __init__(self, logger):
        """
        Parametros:
            logger (logging.Logger): logger da pipeline.
        """
        self.logger = logger

    def exportar(self, treino, teste):
        """
        Salva os dois conjuntos em CSV.

        Parametros:
            treino (DataFrame): treino tratado.
            teste (DataFrame): teste tratado.
        """
        config.PASTA_PROCESSADOS.mkdir(parents=True, exist_ok=True)
        for df, caminho in [(treino, config.ARQUIVO_TREINO), (teste, config.ARQUIVO_TESTE)]:
            df.to_csv(caminho, index=False)
            self.logger.info(
                f"EXPORTACAO | saida: {caminho.name} | {df.shape[0]} linhas x "
                f"{df.shape[1]} colunas | hash: {calcular_hash(caminho)}"
            )

    def conferir(self):
        """
        Rele os arquivos exportados e confere a divisao.

        Retorno:
            True se todas as conferencias passaram.
        """
        treino = pd.read_csv(config.ARQUIVO_TREINO)
        teste = pd.read_csv(config.ARQUIVO_TESTE)
        total = len(treino) + len(teste)

        checagens = {
            "mesmas colunas nos dois arquivos": list(treino.columns) == list(teste.columns),
            "alvo preservado": config.COLUNA_ALVO in treino.columns,
            "sem ausentes": treino.isnull().sum().sum() == 0 and teste.isnull().sum().sum() == 0,
            "nenhum ID nos dois conjuntos": not set(treino[config.COLUNA_ID]) & set(teste[config.COLUNA_ID]),
            "proporcao proxima de 80/20": abs(len(teste) / total - config.PROPORCAO_TESTE) < 0.001,
        }
        for descricao, passou in checagens.items():
            nivel = self.logger.info if passou else self.logger.error
            nivel(f"CONFERENCIA | {descricao}: {'OK' if passou else 'FALHOU'}")

        self.logger.info(
            f"CONFERENCIA | treino: {len(treino)} | teste: {len(teste)} | total: {total} | "
            f"alvo=1 no treino: {treino[config.COLUNA_ALVO].mean():.4f} | "
            f"no teste: {teste[config.COLUNA_ALVO].mean():.4f}"
        )
        return all(checagens.values())
