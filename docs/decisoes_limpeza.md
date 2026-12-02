# Decisões de limpeza

Este documento registra cada problema encontrado na base `Dataset_indicadores_cardiovasculares` (CSV compactado em `.zip`), a ação escolhida, a justificativa, o impacto e a alternativa considerada. Todas as quantidades vêm da execução da pipeline e podem ser conferidas em `logs/pipeline.log`.

## Resumo

| Etapa | Linhas |
| --- | --- |
| Base bruta | 254.880 |
| Após remover cópias exatas | 253.680 |
| Treino (80 %) | 202.944 |
| Teste (20 %) | 50.736 |

Nenhum registro foi excluído além das 1.200 cópias exatas. Os valores ausentes e inválidos foram imputados, e no total 9.630 linhas (3,8 % da base sem cópias) tiveram pelo menos um valor ajustado.

## Ordem das etapas e prevenção de vazamento

A ordem foi pensada para que nenhuma informação do teste influencie as regras de limpeza:

1. **Antes da divisão**, só foram aplicadas regras **fixas**, tiradas do dicionário da base e que não dependem dos dados: remover cópias exatas e marcar como ausentes os códigos fora do domínio.
2. **A divisão** em treino e teste foi feita **antes** de calcular qualquer valor a partir dos dados.
3. **Depois da divisão**, as regras **aprendidas** (medianas e modas) foram calculadas **somente no treino** e aplicadas da mesma forma ao treino e ao teste.

Se as medianas fossem calculadas com a base inteira, o teste teria influenciado o tratamento do treino, o que é vazamento de informação.

## Decisões por problema

### 1. Cópias exatas

| Item | Registro |
| --- | --- |
| Problema | 1.200 IDs aparecem duas vezes, com todas as respostas idênticas |
| Coluna / conjunto | Base inteira, todas as colunas |
| Ação | Remover a segunda ocorrência, antes da divisão |
| Justificativa | Mesmo ID e mesmas respostas indicam duplicação do mesmo registro. Remover antes da divisão evita que uma cópia fique no treino e a outra no teste |
| Impacto | 254.880 → 253.680 linhas, exatamente o tamanho da base original informado nas anotações |
| Alternativa considerada | Manter as cópias: daria peso dobrado a 1.200 registros e poderia colocar o mesmo registro nos dois conjuntos |

Não foram encontrados IDs repetidos com respostas diferentes, por isso não houve necessidade de escolher qual versão manter.

### 2. Respostas iguais com IDs diferentes

| Item | Registro |
| --- | --- |
| Problema | 22.806 linhas têm as mesmas respostas de outra linha, mas com ID diferente |
| Coluna / conjunto | Base inteira, todas as colunas exceto o ID |
| Ação | Manter |
| Justificativa | Com 21 variáveis categóricas ou de poucos valores, é esperado que pessoas diferentes deem as mesmas respostas. O enunciado alerta que não se deve presumir que sejam a mesma pessoa |
| Impacto | Nenhuma linha removida |
| Alternativa considerada | Remover: eliminaria cerca de 22.800 participantes possivelmente reais e distorceria a distribuição da base |

**Limitação:** se alguma dessas linhas for, na verdade, a mesma pessoa, não há como saber, porque o ID é artificial. Nesse caso, ela pode ter ficado nos dois conjuntos.

### 3. Códigos fora do domínio

| Item | Registro |
| --- | --- |
| Problema | `HighBP` = 9 em 650 linhas (o domínio é 0 ou 1) e `Age` = 99 em 400 linhas (o domínio é 1 a 13) |
| Coluna / conjunto | `HighBP` e `Age` |
| Ação | Converter em ausente antes da divisão e imputar com a moda do treino: `HighBP` = 0 e `Age` = 9 |
| Justificativa | 9 e 99 são os códigos que a pesquisa BRFSS usa para "não sabe" ou "recusou responder". Não são valores reais, e sim respostas ausentes |
| Impacto | `HighBP`: 529 valores imputados no treino e 121 no teste. `Age`: 327 no treino e 73 no teste. Menos de 0,3 % de cada coluna |
| Alternativa considerada | Excluir as 1.050 linhas: perderia as outras 21 respostas válidas desses participantes |

### 4. BMI fora da faixa

| Item | Registro |
| --- | --- |
| Problema | 200 linhas com BMI = −5 e 500 linhas com BMI entre 120 e 160 |
| Coluna / conjunto | `BMI` |
| Ação | Converter em ausente os valores fora da faixa de 12 a 98 e imputar com a mediana do treino (27) |
| Justificativa | BMI negativo é impossível. Os valores de 120 a 160 estão fora da faixa do recorte original da base (12 a 98) e, no gráfico `02_distribuicao_bmi.png`, aparecem separados da distribuição real por um intervalo vazio entre 99 e 119, o que indica erro de registro |
| Impacto | 700 valores convertidos. Os 273 valores reais entre 81 e 98 foram **mantidos**: um valor extremo não é necessariamente um erro |
| Alternativa considerada | Manter os valores acima de 98 como extremos legítimos: foi descartada porque estão fora da faixa da base original e isolados do restante da distribuição |

O critério não é um diagnóstico clínico: a faixa de 12 a 98 vem da própria base de origem.

### 5. Valores ausentes

| Item | Registro |
| --- | --- |
| Problema | Ausentes originais: `BMI` 5.000, `PhysHlth` 2.200 e `MentHlth` 800 linhas (contagem após remover as cópias) |
| Coluna / conjunto | `BMI`, `MentHlth`, `PhysHlth` |
| Ação | Imputar com a mediana calculada somente no treino: `BMI` = 27, `MentHlth` = 0 e `PhysHlth` = 0 |
| Justificativa | A mediana é robusta a valores extremos. A proporção de ausentes é praticamente igual entre quem tem e quem não tem histórico de doença cardíaca (por exemplo, BMI na base bruta: 1,96 % e 2,07 %), o que indica que os ausentes não seguem um padrão ligado ao alvo |
| Impacto | `BMI`: 5.700 valores imputados no total (5.000 ausentes originais e 700 inválidos). `MentHlth`: 638 no treino e 162 no teste. `PhysHlth`: 1.742 no treino e 458 no teste |
| Alternativa considerada | Excluir as linhas com ausentes: perderia cerca de 3 % dos registros e todas as outras respostas válidas deles |

**Limitação:** em `MentHlth` e `PhysHlth` a mediana é 0, porque a maioria das pessoas relatou zero dias (69 % e 62,5 %). A imputação reforça um pouco essa concentração em zero.

### 6. Padronização de tipos e nomes

| Item | Registro |
| --- | --- |
| Problema | 21 colunas de códigos inteiros estavam como decimal (por exemplo, `1.0`) |
| Coluna / conjunto | Todas, exceto `id_registro_didatico` e `HeartDiseaseorAttack`, que já eram inteiras |
| Ação | Converter todas as colunas para inteiro depois da imputação, registrando no log qualquer conversão que falhe |
| Justificativa | Os códigos são categorias inteiras. `1.0` vira `1`, sem mudar o significado |
| Impacto | 23 colunas inteiras nos dois conjuntos. Nenhuma conversão falhou |
| Alternativa considerada | Manter como decimal: funcionaria, mas sugeriria valores fracionários que não existem |

Os **nomes das colunas foram mantidos** como na base original, porque correspondem ao dicionário de variáveis e à documentação da pesquisa.

### 7. Coluna derivada

| Item | Registro |
| --- | --- |
| Problema | Não é um problema: é uma coluna nova opcional |
| Coluna / conjunto | `SomaDiasSaudeRuim` = `MentHlth` + `PhysHlth` |
| Ação | Criar a coluna depois da imputação, nos dois conjuntos |
| Justificativa | Resume em um único indicador a soma dos dias de saúde ruim relatados |
| Impacto | Valores de 0 a 60 |
| Alternativa considerada | Não criar a coluna |

**Limitação:** os dias de saúde física e mental podem coincidir. A soma **não** representa dias distintos e não deve ser interpretada como "dias doente no mês".

### 8. Divisão em treino e teste

| Item | Registro |
| --- | --- |
| Problema | Separar os dados para uso futuro em modelos |
| Coluna / conjunto | Base sem cópias exatas |
| Ação | 80 % treino e 20 % teste, com semente fixa 42 e estratificação por `HeartDiseaseorAttack` |
| Justificativa | Apenas 9,42 % dos registros têm alvo = 1. A estratificação mantém essa proporção nos dois conjuntos; a semente fixa garante a mesma divisão em toda execução |
| Impacto | Treino: 202.944 linhas. Teste: 50.736 linhas. Alvo = 1 em 9,42 % dos dois |
| Alternativa considerada | Divisão sem estratificação: a proporção do alvo poderia variar entre os conjuntos |

Como nenhuma linha foi excluída depois da divisão, a proporção final continua exatamente 80/20.

### 9. Identificador `id_registro_didatico`

| Item | Registro |
| --- | --- |
| Problema | Definir o papel do ID artificial |
| Coluna / conjunto | `id_registro_didatico` |
| Ação | Usado para encontrar as cópias exatas e para conferir que nenhum ID aparece nos dois conjuntos. Mantido nos arquivos finais |
| Justificativa | Permite rastrear cada linha até a base original. Não identifica uma pessoa real |
| Impacto | Os arquivos finais têm o ID na primeira coluna |
| Alternativa considerada | Remover o ID das saídas: perderia a rastreabilidade |

**Atenção:** o ID **não deve ser usado como variável preditora** em um modelo futuro, porque é um número artificial sem relação com a saúde.

### 10. Variável alvo

`HeartDiseaseorAttack` não teve ausentes nem valores fora do domínio. Foi preservada sem alterações nos dois conjuntos.

## Reprodutibilidade

- O arquivo bruto nunca é modificado: a pipeline calcula a impressão digital (hash) dele no início e no fim da execução e confere que é a mesma.
- Executar a pipeline novamente, a partir da base original, gera os mesmos arquivos de treino e teste, com os mesmos hashes registrados no log.
