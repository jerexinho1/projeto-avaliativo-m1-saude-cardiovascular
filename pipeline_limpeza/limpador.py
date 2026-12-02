"""Limpeza e tratamento dos dados."""

import numpy as np
import pandas as pd

from . import config


class LimpadorDados:
    """
    Aplica as regras de limpeza em duas fases:

    1. Antes da divisao: regras fixas, tiradas do dicionario da base
       (nao dependem dos dados): remover copias exatas e marcar codigos
       invalidos como ausentes.
    2. Depois da divisao: regras aprendidas (medianas e modas), calculadas
       SOMENTE no treino com `ajustar` e aplicadas igualmente ao treino e
       ao teste com `aplicar`. Isso evita vazamento de informacao do teste.
    """

    def __init__(self, logger):
        """
        Parametros:
            logger (logging.Logger): logger da pipeline.
        """
        self.logger = logger
        self.valores_imputacao = {}  # preenchido por ajustar(), so com o treino

    # ---------- Fase 1: regras fixas (antes da divisao) ----------

    def remover_copias_exatas(self, df):
        """
        Remove linhas identicas em todas as colunas, inclusive o ID.

        Respostas iguais com IDs diferentes NAO sao removidas: podem ser
        participantes diferentes com as mesmas respostas.

        Parametros:
            df (DataFrame): dados brutos.
        Retorno:
            DataFrame sem as copias exatas.
        """
        antes = len(df)
        df = df.drop_duplicates(keep="first").reset_index(drop=True)
        self.logger.info(
            f"LIMPEZA | copias exatas (ID + respostas) | antes: {antes} | "
            f"removidas: {antes - len(df)} | depois: {len(df)}"
        )
        return df

    def marcar_invalidos(self, df):
        """
        Converte em ausente (NaN) todo valor fora do dominio documentado,
        e os valores de BMI fora da faixa de 12 a 98.

        Parametros:
            df (DataFrame): dados sem copias exatas.
        Retorno:
            DataFrame com os valores invalidos marcados como NaN.
        """
        df = df.copy()

        for coluna, validos in config.DOMINIOS.items():
            invalidos = df[coluna].notna() & ~df[coluna].isin(validos)
            self._marcar(df, coluna, invalidos, "fora do dominio")

        minimo, maximo = config.LIMITE_DIAS
        for coluna in config.DIAS:
            serie = df[coluna]
            invalidos = serie.notna() & ((serie < minimo) | (serie > maximo) | (serie % 1 != 0))
            self._marcar(df, coluna, invalidos, "fora de 0 a 30 dias")

        minimo, maximo = config.LIMITE_BMI
        invalidos = df["BMI"].notna() & ((df["BMI"] < minimo) | (df["BMI"] > maximo))
        self._marcar(df, "BMI", invalidos, f"fora da faixa {minimo} a {maximo}")
        return df

    def _marcar(self, df, coluna, mascara, motivo):
        """Marca como NaN as linhas da mascara e registra a quantidade no log."""
        qtd = int(mascara.sum())
        if qtd:
            valores = df.loc[mascara, coluna].value_counts().head(5).to_dict()
            df.loc[mascara, coluna] = np.nan
            self.logger.info(
                f"LIMPEZA | {coluna}: {qtd} valores {motivo} -> ausente | "
                f"valores encontrados: {valores}"
            )

    # ---------- Fase 2: regras aprendidas (depois da divisao) ----------

    def ajustar(self, treino):
        """
        Aprende os valores de imputacao usando SOMENTE o treino.

        - Numericas (BMI, MentHlth, PhysHlth): mediana, robusta a extremos.
        - Categoricas: moda (categoria mais frequente).

        Parametros:
            treino (DataFrame): conjunto de treino.
        """
        for coluna in config.IMPUTAR_MEDIANA:
            self.valores_imputacao[coluna] = float(treino[coluna].median())

        categoricas = [c for c in config.DOMINIOS if c != config.COLUNA_ALVO]
        for coluna in categoricas:
            self.valores_imputacao[coluna] = float(treino[coluna].mode().iloc[0])

        aprendidos = {c: v for c, v in self.valores_imputacao.items()
                      if c in config.IMPUTAR_MEDIANA or treino[c].isna().any()}
        self.logger.info(f"AJUSTE (somente treino) | valores de imputacao: {aprendidos}")

    def aplicar(self, df, nome):
        """
        Aplica as regras aprendidas: imputa ausentes, padroniza tipos e
        cria a coluna derivada.

        Parametros:
            df (DataFrame): treino ou teste.
            nome (str): nome do conjunto, para o log.
        Retorno:
            DataFrame tratado.
        """
        if not self.valores_imputacao:
            raise RuntimeError("Chame ajustar() com o treino antes de aplicar().")

        df = df.copy()
        preenchidos = {}
        for coluna, valor in self.valores_imputacao.items():
            qtd = int(df[coluna].isna().sum())
            if qtd:
                df[coluna] = df[coluna].fillna(valor)
                preenchidos[coluna] = qtd
        self.logger.info(f"IMPUTACAO | {nome} | valores preenchidos por coluna: {preenchidos}")

        df = self._padronizar_tipos(df, nome)
        df = self._criar_coluna_derivada(df)
        return df

    def _padronizar_tipos(self, df, nome):
        """
        Converte todas as colunas para inteiro, preservando os codigos
        originais (1.0 vira 1). Registra conversoes que falharem.
        """
        falhas = {}
        for coluna in df.columns:
            convertida = pd.to_numeric(df[coluna], errors="coerce")
            # falha: valor nao numerico ou com casas decimais
            mascara_falha = convertida.isna() | (convertida % 1 != 0)
            if mascara_falha.any():
                falhas[coluna] = int(mascara_falha.sum())
                continue
            df[coluna] = convertida.astype("int64")

        if falhas:
            self.logger.warning(f"TIPOS | {nome} | conversoes que falharam: {falhas}")
        else:
            self.logger.info(f"TIPOS | {nome} | {df.shape[1]} colunas convertidas para inteiro")
        return df

    def _criar_coluna_derivada(self, df):
        """
        Cria SomaDiasSaudeRuim = MentHlth + PhysHlth (0 a 60).

        Limitacao: e apenas a soma dos dias relatados; os dias de saude
        fisica e mental podem coincidir, entao NAO representa dias distintos.
        """
        df[config.COLUNA_DERIVADA] = df["MentHlth"] + df["PhysHlth"]
        return df
