"""Inspecao e verificacao de qualidade dos dados."""

from . import config


class ValidadorDados:
    """
    Inspeciona a estrutura da base e verifica problemas de qualidade.
    Nao altera os dados: apenas mede e registra.
    """

    def __init__(self, logger):
        """
        Parametros:
            logger (logging.Logger): logger da pipeline.
        """
        self.logger = logger

    def inspecionar(self, df):
        """
        Mostra a estrutura da base: tamanho, colunas, tipos e uma amostra.

        Parametros:
            df (DataFrame): dados a inspecionar.
        """
        print("\n=== INSPECAO DA ESTRUTURA ===")
        print(f"Linhas: {df.shape[0]} | Colunas: {df.shape[1]}")
        print(f"\nColunas e tipos:\n{df.dtypes.to_string()}")
        print(f"\nAmostra de 5 registros:\n{df.sample(5, random_state=config.SEMENTE).to_string()}")
        self.logger.info(
            f"INSPECAO | {df.shape[1]} colunas | tipos: "
            f"{df.dtypes.astype(str).value_counts().to_dict()}"
        )

    def verificar_qualidade(self, df):
        """
        Verifica ausentes, repeticoes, codigos fora do dominio e extremos.

        Parametros:
            df (DataFrame): dados a verificar.
        Retorno:
            dict com a contagem de cada problema encontrado.
        """
        relatorio = {
            "ausentes": self._ausentes(df),
            "repeticoes": self._repeticoes(df),
            "fora_do_dominio": self._fora_do_dominio(df),
            "bmi": self._extremos_bmi(df),
        }

        print("\n=== VERIFICACAO DE QUALIDADE ===")
        for nome, resultado in relatorio.items():
            print(f"{nome}: {resultado}")
            self.logger.info(f"QUALIDADE | {nome}: {resultado}")
        return relatorio

    def validar_saida(self, df, nome):
        """
        Confirma que um conjunto final nao tem ausentes nem codigos invalidos.

        Parametros:
            df (DataFrame): conjunto tratado (treino ou teste).
            nome (str): nome do conjunto, para o log.
        Retorno:
            True se o conjunto passou em todas as verificacoes.
        """
        ausentes = int(df.isnull().sum().sum())
        invalidos = sum(self._fora_do_dominio(df).values())
        bmi = self._extremos_bmi(df)
        bmi_fora = bmi["abaixo_do_limite"] + bmi["acima_do_limite"]

        valido = ausentes == 0 and invalidos == 0 and bmi_fora == 0
        nivel = self.logger.info if valido else self.logger.warning
        nivel(
            f"VALIDACAO FINAL | {nome} | ausentes: {ausentes} | "
            f"codigos invalidos: {invalidos} | BMI fora da faixa: {bmi_fora} | "
            f"{'OK' if valido else 'COM PROBLEMAS'}"
        )
        return valido

    # ----- verificacoes individuais -----

    def _ausentes(self, df):
        """Retorna as colunas com valores ausentes e suas contagens."""
        nulos = df.isnull().sum()
        return {coluna: int(qtd) for coluna, qtd in nulos.items() if qtd > 0}

    def _repeticoes(self, df):
        """Conta IDs repetidos, copias exatas e respostas iguais com IDs diferentes."""
        colunas_resposta = [c for c in df.columns if c != config.COLUNA_ID]
        copias_exatas = int(df.duplicated().sum())
        sem_copias = df.drop_duplicates()
        return {
            "ids_repetidos": int(df[config.COLUNA_ID].duplicated().sum()),
            "copias_exatas": copias_exatas,
            # IDs repetidos que NAO sao copias exatas (mesmo ID, respostas diferentes)
            "ids_repetidos_com_respostas_diferentes": int(
                sem_copias[config.COLUNA_ID].duplicated().sum()
            ),
            "respostas_iguais_ids_diferentes": int(
                sem_copias.duplicated(subset=colunas_resposta).sum()
            ),
        }

    def _fora_do_dominio(self, df):
        """Conta valores fora do dominio documentado, por coluna (ignora ausentes)."""
        resultado = {}
        for coluna, validos in config.DOMINIOS.items():
            serie = df[coluna].dropna()
            qtd = int((~serie.isin(validos)).sum())
            if qtd:
                resultado[coluna] = qtd

        minimo, maximo = config.LIMITE_DIAS
        for coluna in config.DIAS:
            serie = df[coluna].dropna()
            qtd = int(((serie < minimo) | (serie > maximo) | (serie % 1 != 0)).sum())
            if qtd:
                resultado[coluna] = qtd
        return resultado

    def _extremos_bmi(self, df):
        """Conta valores de BMI abaixo e acima da faixa do recorte original."""
        minimo, maximo = config.LIMITE_BMI
        serie = df["BMI"].dropna()
        return {
            "minimo": float(serie.min()),
            "maximo": float(serie.max()),
            "abaixo_do_limite": int((serie < minimo).sum()),
            "acima_do_limite": int((serie > maximo).sum()),
        }
