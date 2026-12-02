# Pipeline de limpeza: saúde cardiovascular

Projeto Avaliativo Final do Módulo 1 do curso **Desenvolvimento de IA para Análise Preditiva (Turma 05)**.

**Autor:** Andres Jeremías Figueredo

## Objetivo

Preparar uma base de pesquisa de saúde cardiovascular com mais de 250 mil registros para futuras análises. A pipeline, orientada a objetos, lê a base bruta, inspeciona a qualidade, trata os problemas encontrados, divide os dados em treino e teste sem vazamento de informação e exporta os arquivos limpos, registrando cada etapa em log.

A variável alvo é `HeartDiseaseorAttack` (0 = sem histórico relatado; 1 = histórico autorrelatado de doença coronariana ou infarto). Ela é preservada nos arquivos finais. Este projeto termina na preparação dos dados: **não treina modelos**, e a base não deve ser usada para diagnóstico.

## Origem dos dados

- **Base:** cópia didática da *Heart Disease Health Indicators*, um recorte da pesquisa telefônica **BRFSS 2015** do CDC (Estados Unidos), com ruído controlado inserido para a atividade: 254.880 linhas e 23 colunas.
- **Fonte original:** <https://www.cdc.gov/brfss/annual_data/annual_2015.html>
- **Recorte original:** <https://www.kaggle.com/datasets/alexteboul/heart-disease-health-indicators-dataset>
- **Dicionário das variáveis:** `Anotacoes_Saude_Cardiovascular.docx`, disponibilizado no material da atividade.

A base bruta já está no repositório em `dados/brutos/Dataset_indicadores_cardiovasculares.zip`. O CSV (24 MB) foi compactado em `.zip` (3 MB) para caber no limite de upload do GitHub; o pandas lê o `.zip` diretamente, sem precisar descompactar. Caso precise baixá-la de novo, use o link da pasta da atividade (<https://drive.google.com/drive/folders/15bagiIt2SeZ_EyRaU-1euQY_719w97wc>), compacte o CSV em `.zip` com o mesmo nome e salve em `dados/brutos/`.

## Estrutura do projeto

```
projeto-avaliativo-m1-saude-cardiovascular/
├── README.md
├── requirements.txt
├── main.py                        # ponto de entrada (python main.py)
├── projeto.ipynb                  # execução completa no Google Colab
├── dados/
│   ├── brutos/                    # base original (.zip), nunca modificada
│   └── processados/
│       ├── treino_limpo.csv
│       └── teste_limpo.csv
├── pipeline_limpeza/              # classes da pipeline
│   ├── config.py                  # caminhos, domínios e parâmetros
│   ├── registro.py                # configuração do log
│   ├── leitor.py                  # LeitorDados
│   ├── validador.py               # ValidadorDados
│   ├── visualizador.py            # VisualizadorDados
│   ├── limpador.py                # LimpadorDados
│   ├── divisor.py                 # DivisorDados
│   ├── exportador.py              # ExportadorDados
│   └── pipeline.py                # PipelineLimpeza (coordena tudo)
├── docs/
│   └── decisoes_limpeza.md        # justificativas das decisões
├── logs/
│   └── pipeline.log               # etapas e resultados da última execução
└── saidas/
    └── graficos/                  # gráficos da inspeção
```

## Classes

Cada classe tem uma única responsabilidade, e a `PipelineLimpeza` coordena a ordem:

| Classe | Responsabilidade |
| --- | --- |
| `LeitorDados` | Ler a base bruta (.zip) |
| `ValidadorDados` | Inspecionar a estrutura, verificar a qualidade e validar as saídas |
| `VisualizadorDados` | Gerar os gráficos da inspeção |
| `LimpadorDados` | Remover cópias exatas, marcar inválidos, aprender (só no treino) e aplicar a imputação, padronizar tipos e criar a coluna derivada |
| `DivisorDados` | Dividir em treino e teste (80/20, estratificado, semente 42) |
| `ExportadorDados` | Exportar os dois conjuntos e conferir os arquivos |
| `PipelineLimpeza` | Executar todas as etapas na ordem correta e registrar o log |

## Ambiente e instalação

Testado com **Python 3.12 e 3.13**. As versões das bibliotecas estão em `requirements.txt`.

### Localmente

```bash
git clone https://github.com/jerexinho1/projeto-avaliativo-m1-saude-cardiovascular.git
cd projeto-avaliativo-m1-saude-cardiovascular
python -m venv venv
# Windows: venv\Scripts\activate   |   Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Google Colab

Abra o notebook `projeto.ipynb` no Colab e execute as células em ordem, ou, em um notebook novo, execute em uma célula:

```
!git clone https://github.com/jerexinho1/projeto-avaliativo-m1-saude-cardiovascular.git
%cd projeto-avaliativo-m1-saude-cardiovascular
!pip install -q -r requirements.txt
!python main.py
```

## Execução e saídas esperadas

O comando `python main.py` executa a pipeline completa em poucos segundos e gera:

| Arquivo | Conteúdo |
| --- | --- |
| `dados/processados/treino_limpo.csv` | 202.944 linhas x 24 colunas |
| `dados/processados/teste_limpo.csv` | 50.736 linhas x 24 colunas |
| `logs/pipeline.log` | etapas, data e hora, quantidades antes e depois, avisos e conferências |
| `saidas/graficos/01_distribuicao_alvo.png` | barras de `HeartDiseaseorAttack` |
| `saidas/graficos/02_distribuicao_bmi.png` | distribuição do BMI, com os valores fora da faixa |
| `saidas/graficos/03_faixas_idade.png` | barras das faixas de `Age`, com o código inválido 99 |
| `saidas/graficos/04_problemas_encontrados.png` | resumo dos problemas da base bruta |

Uma execução correta termina com a linha `FIM DA PIPELINE` no log, e todas as linhas de `CONFERENCIA` aparecem como `OK`.

## Principais achados da inspeção

- **Base desbalanceada:** só 9,42 % dos registros têm alvo = 1. Por isso a divisão é estratificada.
- **1.200 cópias exatas** (mesmo ID e mesmas respostas).
- **Ausentes:** `BMI` (5.025), `PhysHlth` (2.209) e `MentHlth` (804).
- **Códigos fora do domínio:** `HighBP` = 9 (652) e `Age` = 99 (402).
- **BMI impossível ou fora da faixa:** −5 (201) e valores de 120 a 160 (505), isolados da distribuição real, que termina em 98.

As decisões tomadas para cada problema, com justificativas e impactos, estão em [`docs/decisoes_limpeza.md`](docs/decisoes_limpeza.md).

## Reprodutibilidade

- Semente fixa (42) na divisão.
- O arquivo bruto nunca é alterado: o log confere a impressão digital (hash) dele no início e no fim.
- Executar a pipeline novamente gera arquivos idênticos, com os mesmos hashes registrados no log. Hashes esperados: `treino_limpo.csv` = `ea12ea37ec06e7ac` e `teste_limpo.csv` = `0aa8c11e4228cc76` (confirmados em execuções no Google Colab e em outra máquina).

## Organização do trabalho

O desenvolvimento seguiu o fluxo de branches pedido no enunciado: a branch `develop` saiu de `main`, e cada tarefa teve sua própria branch, criada a partir de `develop` e integrada por Pull Request.

| Branch | Tarefa | Pull Request |
| --- | --- | --- |
| `feat/leitura-inspecao` | Configurações, log, leitura e inspeção | #1 |
| `feat/graficos` | Gráficos da inspeção | #2 |
| `feat/limpieza` | Limpeza e imputação | #3 |
| `feat/divisao-exportacao` | Divisão, exportação, classe principal e saídas | #4 |
| `docs/readme-decisoes` | README e decisões de limpeza | #5 |
| `feat/notebook-colab` | Notebook `projeto.ipynb` para execução no Colab | #7 |

`develop` foi integrada em `main` pelos PRs #6 e #8; `main` contém a versão final.

## Limitações e melhorias futuras

- **Limitações:** respostas iguais com IDs diferentes foram mantidas e podem, eventualmente, ser a mesma pessoa; a imputação de `MentHlth` e `PhysHlth` com a mediana (0) reforça a concentração em zero; a coluna `SomaDiasSaudeRuim` não representa dias distintos.
- **Melhorias:** criar testes automatizados para cada classe; permitir escolher a estratégia de imputação por configuração; adicionar uma coluna indicadora de "valor imputado" para que um modelo futuro saiba quais valores foram preenchidos; gerar um relatório HTML da inspeção.

## Uso de Inteligência Artificial

Conforme a seção 8 do enunciado, informo como a IA foi utilizada:

- Utilizei o **Claude** (Anthropic) como apoio durante todo o projeto.
- A IA ajudou a **inspecionar a base**, a **propor as estratégias de limpeza**, a **escrever o código** das classes e a **redigir a documentação** (este README e `docs/decisoes_limpeza.md`).
- Eu **revisei e aprovei as decisões de limpeza**, **executei a pipeline**, conferi os resultados, os gráficos e o log, organizei o repositório e o versionamento no GitHub, e **estudei cada classe e cada decisão** para conseguir explicá-las.
- O vídeo foi gravado por mim, sem ferramentas de criação de vídeo com IA.

## Vídeo de demonstração

[inserir aqui o link do Google Drive]
