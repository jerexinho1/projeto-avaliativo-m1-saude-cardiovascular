"""Divisao em treino e teste."""

from sklearn.model_selection import train_test_split

from . import config


class DivisorDados:
    """Divide os dados em treino (80%) e teste (20%), com semente fixa."""

    def __init__(self, logger):
        """
        Parametros:
            logger (logging.Logger): logger da pipeline.
        """
        self.logger = logger

    def dividir(self, df):
        """
        Divide estratificando pela variavel alvo, para manter a mesma
        proporcao de casos positivos (cerca de 9%) nos dois conjuntos.

        Parametros:
            df (DataFrame): dados sem copias exatas.
        Retorno:
            tupla (treino, teste).
        """
        treino, teste = train_test_split(
            df,
            test_size=config.PROPORCAO_TESTE,
            random_state=config.SEMENTE,
            stratify=df[config.COLUNA_ALVO],
        )
        treino = treino.reset_index(drop=True)
        teste = teste.reset_index(drop=True)

        self.logger.info(
            f"DIVISAO | semente: {config.SEMENTE} | estratificada por {config.COLUNA_ALVO} | "
            f"treino: {len(treino)} ({len(treino) / len(df):.1%}) | "
            f"teste: {len(teste)} ({len(teste) / len(df):.1%})"
        )
        self.logger.info(
            f"DIVISAO | proporcao do alvo = 1 | treino: "
            f"{treino[config.COLUNA_ALVO].mean():.4f} | teste: {teste[config.COLUNA_ALVO].mean():.4f}"
        )
        return treino, teste
