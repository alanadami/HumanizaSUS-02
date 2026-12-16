# Tecendo Cuidado

**Ciência de dados aplicada ao acompanhamento preventivo da saúde no trabalho**

Este projeto transforma respostas de um questionário em indicadores de esgotamento ocupacional, ansiedade, depressão e hábitos de vida. A demonstração usa **50 respostas integralmente fictícias** em três unidades de trabalho. O objetivo é mostrar como uma equipe pode passar de uma planilha de respostas para uma análise rastreável, uma devolutiva individual e um relatório gerencial.

[Notebook de análise](eda_portfolio.ipynb) · [Relatório geral](relatorios/relatorio_geral_das_unidades.pdf) · [Devolutiva A](relatorios/devolutiva_individual_unidade_a.pdf) · [Devolutiva B](relatorios/devolutiva_individual_unidade_b.pdf) · [Base sintética](dados/respostas_sinteticas.xlsx)

## O que a simulação mostra

![Comparação das três unidades para alerta em exaustão e faixa de sintomas prováveis na HADS-A. Cada barra informa a contagem sobre o total de respostas válidas.](figuras/comparacao_unidades.svg)

- **A pergunta muda conforme o indicador.** A unidade C teve a maior proporção de alerta na dimensão de exaustão, com **6 de 16** respostas. A unidade A teve a maior proporção na faixa de sintomas prováveis da HADS-A, com **8 de 17**. Em uma aplicação real, esses recortes poderiam orientar conversas diferentes sobre organização do trabalho e acesso a acolhimento.
- **As dimensões ajudam a escolher um tema para investigar.** O IGHV médio foi **2,51 de 5**. A dimensão Comportamentos de saúde teve a menor média geral, **2,33 de 5**, seguida por Movimento e atividade física, **2,43 de 5**. Essa abertura ajuda a equipe a decidir sobre quais hábitos ouvir os trabalhadores.
- **Contagem e denominador dão escala à diferença.** Com 16 ou 17 registros por unidade, uma única resposta muda a proporção em cerca de 6 pontos percentuais. Por isso, os relatórios mostram quantidades junto aos percentuais, e o notebook apresenta a mediana e os quartis ao lado da média.

As diferenças são ilustrativas. A base é simulada, a análise é descritiva e o desenho não permite atribuir causas. As faixas do questionário são de rastreamento preventivo e não estabelecem diagnóstico. Em uso real, a equipe responsável precisaria validar a metodologia, a devolutiva e as regras de proteção antes de divulgar dados, especialmente em grupos pequenos.

## Como a análise funciona

1. **Preparar a base.** A leitura confere os identificadores sintéticos, as unidades e os códigos dos itens. A auditoria conta respostas ausentes e inválidas. Nesta simulação, os 53 itens auditados, incluindo HAB06, estavam preenchidos e dentro do domínio em todos os registros. Os PDFs individuais usam apenas os identificadores de demonstração.
2. **Converter alternativas em pontos.** Cada instrumento tem um dicionário explícito. A chave da HADS é específica por questão, e a HAB usa o rótulo da resposta mesmo quando há um prefixo numérico no Excel.
3. **Calcular e classificar.** A classificação é feita por pessoa antes da agregação. Um item obrigatório para o cálculo, quando ausente ou desconhecido, impede o escore do grupo correspondente. Em Movimento, é preciso ter HAB06 e HAB09 válidos, além das respostas de frequência e duração quando aplicáveis. BAT geral e IGHV exigem a cobertura completa dos itens ou dimensões que os compõem. A outra subescala da HADS pode continuar válida.
4. **Comparar recortes.** São calculados cobertura, média, mediana e quartis por unidade e no total. Os percentuais de faixa usam o número de registros válidos do indicador. O total geral é calculado sobre os registros individuais das três unidades.

| Instrumento | Cálculo | Como ler |
|---|---|---|
| **BAT** | 23 itens de 0 a 5, organizados em cinco dimensões. A soma de cada dimensão é dividida pelo máximo teórico de 20 ou 35 e multiplicada por 100. O BAT geral usa os 23 itens, com máximo de 115. | Nas dimensões, abaixo de 50% exibe-se o escore. De 50% a 60%, inclusive, é ponto de atenção. Acima de 60%, ponto de alerta. O BAT geral apresenta apenas o percentual da escala. |
| **HADS** | Sete itens ímpares para ansiedade (HADS-A) e sete pares para depressão (HADS-D). Cada item vale de 0 a 3 e cada subescala tem máximo de 21. | As faixas da adaptação usadas na demonstração são 0–7 (sintomas improváveis), 8–11 (possíveis) e 12–21 (prováveis). |
| **HAB / IGHV** | 15 itens pontuáveis em cinco dimensões. Movimento é a média de HAB07, HAB08 e HAB09. Se HAB06 for Não, HAB07 e HAB08 valem zero. Se HAB06 for Sim e HAB07 for Nenhum dia, HAB08 vale zero. HAB09 mantém os pontos da resposta. O IGHV combina as cinco médias exatas com 20% de peso para cada uma. | Após arredondar para uma casa decimal com metade para cima, as faixas são 0,0–1,0; 1,1–2,0; 2,1–3,0; 3,1–4,0; e 4,1–5,0. Valores maiores indicam hábitos mais favoráveis no questionário. |

As regras reproduzem a adaptação registrada no projeto Tecendo Cuidado. Para a HADS, a demonstração usa a chave v0.1 mantida pelo projeto a partir de `Escala_de_HAD1.pdf`. Para a HAB, usa a chave de `análise_HAB.pdf` com a regra revisada de Movimento. As alternativas e as fórmulas aplicadas estão em [analise.py](analise.py). Os itens qualitativos HAB17–HAB18 e a pergunta aberta opcional ficam fora dos escores.

## O que o projeto demonstra

- **Preparação e controle de qualidade:** validação de domínios, unicidade, cobertura e conciliação de denominadores.
- **Análise exploratória:** comparação entre unidades, leitura da dispersão e distribuição dos escores pelas faixas do questionário.
- **Reprodutibilidade:** funções de pontuação compartilhadas entre o notebook e os PDFs, com verificações de limites, arredondamento e dados insuficientes no notebook.
- **Comunicação:** resumo para gestores, visualizações com contagens e exemplos de devolutivas individuais. Para a demonstração, foi selecionado o menor identificador sintético de cada uma das unidades A e B.

## Projeto relacionado

**HumanizaSUS** aborda o diagnóstico de humanização em unidades de saúde. O **Tecendo Cuidado** explora o bem-estar dos trabalhadores da saúde por meio de indicadores de esgotamento ocupacional, ansiedade, depressão e hábitos de vida. [HumanizaSUS no GitHub](https://github.com/alanadami/humanizaSus)

## Reproduzir localmente

Na raiz desta pasta, com Python 3.14 e um ambiente virtual ativo:

```bash
python -m pip install -r requirements.txt
python gerar_relatorios.py
```

No VS Code, abra `eda_portfolio.ipynb`, selecione o mesmo ambiente como kernel e execute todas as células. O notebook contém as saídas da análise, e o script recria os três PDFs em `relatorios/` e a figura em `figuras/`.
