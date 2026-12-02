"""Graficos da etapa de inspecao (feitos sobre os dados brutos)."""

import matplotlib

matplotlib.use("Agg")  # gera arquivos sem precisar de tela
import matplotlib.pyplot as plt

from . import config

# Paleta fixa: azul para dados validos, vermelho para problemas
COR_VALIDO = "#257de0"
COR_PROBLEMA = "#ec4647"
COR_SECUNDARIA = "#f47230"
COR_TEXTO = "#191919"
COR_TEXTO_SUAVE = "#666666"


class VisualizadorDados:
    """Gera e salva em PNG os graficos usados na inspecao."""

    def __init__(self, logger, pasta=config.PASTA_GRAFICOS):
        """
        Parametros:
            logger (logging.Logger): logger da pipeline.
            pasta (Path): pasta onde os graficos serao salvos.
        """
        self.logger = logger
        self.pasta = pasta
        self.pasta.mkdir(parents=True, exist_ok=True)
        plt.rcParams.update({
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#cccccc",
            "axes.labelcolor": COR_TEXTO_SUAVE,
            "xtick.color": COR_TEXTO_SUAVE,
            "ytick.color": COR_TEXTO_SUAVE,
            "axes.titlecolor": COR_TEXTO,
            "axes.titlesize": 13,
        })

    def gerar_todos(self, df, relatorio):
        """
        Gera os quatro graficos da inspecao.

        Parametros:
            df (DataFrame): dados brutos.
            relatorio (dict): resultado de ValidadorDados.verificar_qualidade.
        Retorno:
            lista com os caminhos dos arquivos gerados.
        """
        arquivos = [
            self.grafico_alvo(df),
            self.grafico_bmi(df),
            self.grafico_idade(df),
            self.grafico_problemas(relatorio),
        ]
        self.logger.info(f"GRAFICOS | {len(arquivos)} arquivos salvos em {self.pasta.name}/")
        return arquivos

    def grafico_alvo(self, df):
        """Barras da variavel alvo, com quantidade e percentual."""
        contagem = df[config.COLUNA_ALVO].value_counts().sort_index()
        total = contagem.sum()

        fig, ax = plt.subplots(figsize=(7, 5))
        barras = ax.bar(["0 = sem historico", "1 = com historico"], contagem.values,
                        color=[COR_VALIDO, COR_SECUNDARIA], width=0.6)
        for barra, valor in zip(barras, contagem.values):
            ax.annotate(f"{valor:,}\n({valor / total:.1%})".replace(",", "."),
                        (barra.get_x() + barra.get_width() / 2, valor),
                        ha="center", va="bottom", color=COR_TEXTO, fontsize=10,
                        xytext=(0, 4), textcoords="offset points")
        ax.set_title("HeartDiseaseorAttack: base desbalanceada")
        ax.set_ylabel("Quantidade de registros")
        ax.set_ylim(0, contagem.max() * 1.18)
        return self._salvar(fig, "01_distribuicao_alvo.png")

    def grafico_bmi(self, df):
        """Distribuicao do BMI: base completa e faixa valida (12 a 98)."""
        minimo, maximo = config.LIMITE_BMI
        bmi = df["BMI"].dropna()
        validos = bmi[(bmi >= minimo) & (bmi <= maximo)]
        fora = bmi[(bmi < minimo) | (bmi > maximo)]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

        ax1.hist(validos, bins=range(-10, 165, 2), color=COR_VALIDO, label="Dentro de 12 a 98")
        ax1.hist(fora, bins=range(-10, 165, 2), color=COR_PROBLEMA,
                 label=f"Fora da faixa ({len(fora)} registros)")
        ax1.set_yscale("log")  # escala log para enxergar os poucos extremos
        ax1.set_title("BMI na base completa (escala log)")
        ax1.set_xlabel("BMI")
        ax1.set_ylabel("Quantidade de registros (log)")
        ax1.legend(frameon=False)

        ax2.hist(validos, bins=range(minimo, maximo + 2), color=COR_VALIDO)
        ax2.axvline(validos.median(), color=COR_TEXTO, linestyle="--", linewidth=1.5)
        ax2.annotate(f"mediana = {validos.median():.0f}", (validos.median(), 0),
                     xycoords=("data", "axes fraction"), xytext=(6, 200),
                     textcoords="offset points", color=COR_TEXTO)
        ax2.set_title("BMI na faixa valida (12 a 98)")
        ax2.set_xlabel("BMI")
        ax2.set_ylabel("Quantidade de registros")
        return self._salvar(fig, "02_distribuicao_bmi.png")

    def grafico_idade(self, df):
        """Barras das faixas de Age, destacando o codigo invalido 99."""
        contagem = df["Age"].value_counts().sort_index()
        rotulos = [str(int(v)) for v in contagem.index]
        cores = [COR_VALIDO if v in config.DOMINIOS["Age"] else COR_PROBLEMA
                 for v in contagem.index]

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(rotulos, contagem.values, color=cores)
        invalidos = contagem[~contagem.index.isin(config.DOMINIOS["Age"])]
        for codigo, valor in invalidos.items():
            ax.annotate(f"codigo {int(codigo)}: {valor} registros\n(fora do dominio 1 a 13)",
                        (rotulos.index(str(int(codigo))), valor), ha="center",
                        va="bottom", color=COR_TEXTO, fontsize=9,
                        xytext=(-20, 150), textcoords="offset points",
                        arrowprops={"arrowstyle": "-", "color": COR_TEXTO_SUAVE})
        ax.set_title("Faixas etarias (Age): 1 a 13 validas, 99 invalido")
        ax.set_xlabel("Codigo da faixa etaria (nao e idade em anos)")
        ax.set_ylabel("Quantidade de registros")
        return self._salvar(fig, "03_faixas_idade.png")

    def grafico_problemas(self, relatorio):
        """Resumo dos problemas encontrados, por tipo e coluna."""
        problemas = {f"Ausente: {c}": q for c, q in relatorio["ausentes"].items()}
        problemas.update({f"Codigo invalido: {c}": q
                          for c, q in relatorio["fora_do_dominio"].items()})
        problemas["BMI fora de 12 a 98"] = (relatorio["bmi"]["abaixo_do_limite"]
                                           + relatorio["bmi"]["acima_do_limite"])
        problemas["Copias exatas"] = relatorio["repeticoes"]["copias_exatas"]
        itens = sorted(problemas.items(), key=lambda item: item[1])

        fig, ax = plt.subplots(figsize=(10, 5))
        nomes = [nome for nome, _ in itens]
        valores = [valor for _, valor in itens]
        ax.barh(nomes, valores, color=COR_PROBLEMA, height=0.6)
        for posicao, valor in enumerate(valores):
            ax.annotate(f"{valor:,}".replace(",", "."), (valor, posicao), va="center",
                        xytext=(4, 0), textcoords="offset points", color=COR_TEXTO, fontsize=9)
        ax.set_title("Problemas encontrados na base bruta")
        ax.set_xlabel("Quantidade de registros afetados")
        ax.set_xlim(0, max(valores) * 1.12)
        return self._salvar(fig, "04_problemas_encontrados.png")

    def _salvar(self, fig, nome):
        """Salva a figura em PNG e libera a memoria."""
        caminho = self.pasta / nome
        fig.tight_layout()
        fig.savefig(caminho, dpi=150)
        plt.close(fig)
        return caminho
