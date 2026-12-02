"""
Configuracao do log de execucao.

Cada execucao reescreve logs/pipeline.log, para que o arquivo mostre
apenas a ultima execucao completa. As mensagens tambem aparecem na tela.
"""

import logging


def configurar_log(caminho_log):
    """
    Cria o logger da pipeline.

    Parametros:
        caminho_log (Path): arquivo onde o log sera gravado.
    Retorno:
        logging.Logger configurado para arquivo e tela.
    """
    caminho_log.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("pipeline_limpeza")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()  # evita mensagens duplicadas em reexecucoes no notebook
    logger.propagate = False

    formato = logging.Formatter(
        "%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    arquivo = logging.FileHandler(caminho_log, mode="w", encoding="utf-8")
    arquivo.setFormatter(formato)
    tela = logging.StreamHandler()
    tela.setFormatter(formato)

    logger.addHandler(arquivo)
    logger.addHandler(tela)
    return logger
