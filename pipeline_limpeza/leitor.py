"""Leitura do arquivo bruto."""

import pandas as pd


class LeitorDados:
    """Responsavel apenas por ler a base original, sem altera-la."""

    def __init__(self, logger):
        """
        Parametros:
            logger (logging.Logger): logger da pipeline.
        """
        self.logger = logger

    def ler(self, caminho):
        """
        Le a base bruta. O pandas aceita o CSV puro ou compactado em .zip.

        Parametros:
            caminho (Path): caminho do arquivo (.csv ou .zip).
        Retorno:
            pandas.DataFrame com os dados originais.
        """
        if not caminho.exists():
            self.logger.error(f"Arquivo nao encontrado: {caminho}")
            raise FileNotFoundError(
                f"Coloque a base original em {caminho} (veja o README)."
            )

        df = pd.read_csv(caminho)
        self.logger.info(
            f"LEITURA | entrada: {caminho.name} | "
            f"{df.shape[0]} linhas x {df.shape[1]} colunas"
        )
        return df
