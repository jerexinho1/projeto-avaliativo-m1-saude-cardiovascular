"""
Configuracoes centrais da pipeline.

Todos os caminhos, regras de dominio e parametros ficam aqui, para que
uma mudanca de regra seja feita em um unico lugar.
"""

from pathlib import Path

# ---------------------------------------------------------------
# Caminhos (relativos a raiz do repositorio)
# ---------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_BRUTO = RAIZ / "dados" / "brutos" / "Dataset_indicadores_cardiovasculares.zip"
PASTA_PROCESSADOS = RAIZ / "dados" / "processados"
ARQUIVO_TREINO = PASTA_PROCESSADOS / "treino_limpo.csv"
ARQUIVO_TESTE = PASTA_PROCESSADOS / "teste_limpo.csv"
PASTA_GRAFICOS = RAIZ / "saidas" / "graficos"
ARQUIVO_LOG = RAIZ / "logs" / "pipeline.log"

# ---------------------------------------------------------------
# Colunas especiais
# ---------------------------------------------------------------
COLUNA_ALVO = "HeartDiseaseorAttack"
COLUNA_ID = "id_registro_didatico"

# ---------------------------------------------------------------
# Dominios validos, conforme Anotacoes_Saude_Cardiovascular.docx
# ---------------------------------------------------------------
BINARIAS = [
    "HeartDiseaseorAttack", "HighBP", "HighChol", "CholCheck", "Smoker",
    "Stroke", "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump",
    "AnyHealthcare", "NoDocbcCost", "DiffWalk", "Sex",
]

DOMINIOS = {coluna: [0, 1] for coluna in BINARIAS}
DOMINIOS.update({
    "Diabetes": [0, 1, 2],
    "GenHlth": [1, 2, 3, 4, 5],
    "Age": list(range(1, 14)),       # faixas 1 a 13, nao idade em anos
    "Education": list(range(1, 7)),  # categorias 1 a 6
    "Income": list(range(1, 9)),     # categorias 1 a 8
})

# Colunas de contagem de dias: inteiros de 0 a 30
DIAS = ["MentHlth", "PhysHlth"]
LIMITE_DIAS = (0, 30)

# BMI: faixa observada no recorte original da base (Kaggle / BRFSS 2015).
# Valores fora dela sao tratados como erro de registro, nao como diagnostico.
LIMITE_BMI = (12, 98)

# ---------------------------------------------------------------
# Imputacao: regra aprendida SOMENTE no treino
# ---------------------------------------------------------------
IMPUTAR_MEDIANA = ["BMI", "MentHlth", "PhysHlth"]  # numericas
# As categoricas com ausentes recebem a moda (definidas em tempo de execucao)

# ---------------------------------------------------------------
# Divisao treino/teste
# ---------------------------------------------------------------
PROPORCAO_TESTE = 0.20
SEMENTE = 42

# ---------------------------------------------------------------
# Coluna derivada
# ---------------------------------------------------------------
COLUNA_DERIVADA = "SomaDiasSaudeRuim"
