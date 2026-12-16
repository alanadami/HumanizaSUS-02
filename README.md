# Tecendo Cuidado

**Análise de dados para o acompanhamento preventivo da saúde no trabalho**

O Tecendo Cuidado transforma respostas de um questionário em indicadores de esgotamento ocupacional, ansiedade, depressão e hábitos de vida. A demonstração usa **50 respostas fictícias** em três unidades de trabalho. O projeto mostra o caminho da planilha ao relatório, com regras de cálculo que podem ser conferidas e reaplicadas.

[Notebook da análise](eda_portfolio.ipynb) · [Relatório das três unidades](relatorios/relatorio_geral_das_unidades.pdf) · [Devolutiva individual da unidade A](relatorios/devolutiva_individual_unidade_a.pdf) · [Devolutiva individual da unidade B](relatorios/devolutiva_individual_unidade_b.pdf) · [Planilha de respostas fictícias](dados/respostas_sinteticas.xlsx)

## O que a simulação mostra

![Comparação das três unidades quanto ao alerta de exaustão e à faixa de sintomas prováveis de ansiedade. Cada barra mostra quantas respostas ficaram na faixa e quantas foram consideradas no cálculo.](figuras/comparacao_unidades.svg)

- **Exaustão e ansiedade apontam para perguntas diferentes.** A unidade C teve a maior proporção de respostas na faixa de alerta em exaustão (**6 de 16**). A unidade A teve a maior proporção na faixa de sintomas prováveis de ansiedade, medida pela HADS-A (**8 de 17**). Em uma aplicação real, o primeiro resultado poderia orientar uma conversa sobre carga de trabalho e pausas. O segundo poderia ajudar a investigar o acesso a acolhimento.
- **O resultado geral de hábitos de vida pode ser detalhado por tema.** O Indicador Geral de Hábitos de Vida (IGHV) teve média de **2,51 de 5**. As menores médias foram em Comportamentos de saúde (**2,33 de 5**) e Movimento e atividade física (**2,43 de 5**). Olhar essas dimensões ajuda a escolher quais hábitos e barreiras discutir com os trabalhadores.
- **Uma resposta faz diferença.** Com 16 ou 17 respostas por unidade, uma só pode mudar o resultado em cerca de 6 pontos percentuais. Por isso, o relatório mostra a contagem junto ao percentual. O notebook também mostra a média, a mediana (o valor central) e o intervalo entre o primeiro e o terceiro quartil, que reúne a metade central dos resultados.

Os resultados descrevem a simulação e ilustram como formular perguntas para investigar. As faixas servem ao rastreamento preventivo. Investigar causas ou fazer uma avaliação clínica exigiria informações e métodos próprios. Em uma aplicação real, a equipe responsável precisaria validar a metodologia, as devolutivas e as regras de proteção de dados antes da divulgação, especialmente para grupos pequenos.

## Como a análise funciona

1. **Conferir a planilha.** A análise verifica se cada código fictício aparece uma única vez, se a unidade está identificada e se os códigos das perguntas correspondem ao questionário. As 53 perguntas verificadas, incluindo HAB06, tinham uma resposta prevista no questionário em cada um dos 50 registros. As devolutivas identificam cada participante pelo código fictício.
2. **Atribuir pontos às respostas.** Uma tabela de pontuação indica quanto vale cada alternativa. Na HADS, essa tabela é específica para cada pergunta. No HAB, a pontuação vem do texto da alternativa, mesmo quando a planilha traz um número antes desse texto.
3. **Calcular os resultados individuais.** Se faltar uma resposta necessária ou se ela estiver fora das opções previstas, o indicador correspondente recebe a indicação **Dados insuficientes**. Os demais indicadores com respostas completas podem ser calculados normalmente. O BAT geral exige os 23 itens, e o IGHV exige as cinco dimensões.
4. **Comparar as unidades.** Para cada indicador, o notebook mostra quantas pessoas tiveram pontuação calculada, além da média, da mediana e dos quartis. O percentual de cada faixa usa como base as pessoas com pontuação válida naquele indicador. O resultado geral é calculado a partir dos registros individuais das três unidades.

| Instrumento | Como calculamos | Como interpretar |
|---|---|---|
| **BAT — Esgotamento ocupacional** | Os 23 itens valem de 0 a 5 e formam cinco dimensões. Em cada uma, dividimos a soma pelo máximo possível (20 ou 35 pontos) e multiplicamos por 100. Para o BAT geral, usamos os 23 itens e o máximo de 115 pontos. | Por dimensão, abaixo de 50% aparece apenas o percentual. De 50% a 60%, inclusive, é ponto de atenção. Acima de 60%, é ponto de alerta. O BAT geral apresenta apenas o percentual. |
| **HADS — Ansiedade e depressão** | Os sete itens ímpares formam a pontuação de ansiedade (HADS-A). Os sete pares formam a de depressão (HADS-D). Cada item vale de 0 a 3 e cada pontuação pode chegar a 21. | A adaptação usa as mesmas faixas para as duas pontuações. De 0 a 7, sintomas improváveis. De 8 a 11, sintomas possíveis. De 12 a 21, sintomas prováveis. |
| **HAB — Hábitos de vida e saúde** | Quinze itens recebem pontos e formam cinco dimensões. Cada dimensão é a média dos seus itens. O IGHV é a média das cinco dimensões antes do arredondamento, com peso de 20% para cada uma. | A escala vai de 0 a 5. Valores maiores representam hábitos mais favoráveis conforme o questionário. Após o arredondamento, as faixas são 0,0–1,0, 1,1–2,0, 2,1–3,0, 3,1–4,0 e 4,1–5,0. |

Na dimensão **Movimento e atividade física**, calculamos a média de HAB07 (dias de prática), HAB08 (duração) e HAB09 (tempo sentado). HAB06 indica se há prática. Se a resposta for **Não**, HAB07 e HAB08 recebem zero. Se for **Sim** e a pessoa responder **Nenhum dia** em HAB07, HAB08 recebe zero. HAB09 mantém os pontos da resposta. Para classificar as pontuações do HAB, arredondamos para uma casa decimal, com metade para cima. Por exemplo, 4,05 vira 4,1.

As chaves de pontuação indicam quantos pontos vale cada alternativa de resposta. Para a HADS, usamos a chave registrada no projeto com base em `Escala_de_HAD1.pdf`. Para o HAB, usamos a chave de `análise_HAB.pdf`. Os itens HAB17 e HAB18 e a pergunta aberta opcional são usados apenas como informações qualitativas. As tabelas de pontuação e as fórmulas estão em [analise.py](analise.py).

## O que o projeto demonstra

- **Controle de qualidade.** Conferimos se cada participante aparece uma única vez e se as respostas correspondem às alternativas do questionário. Também verificamos se a soma das pessoas em cada faixa, mais os casos sem pontuação, bate com o total de respostas da unidade.
- **Análise exploratória.** Comparação das unidades pela média, pela variação dos resultados e pela contagem de respostas em cada faixa.
- **Reprodução da análise.** O notebook e o script dos relatórios usam o mesmo código de pontuação. Assim, é possível refazer os cálculos a partir da planilha e obter os mesmos resultados.
- **Verificação das regras de cálculo.** O notebook testa, por exemplo, se a HADS muda de faixa ao passar de 7 para 8 pontos, se 4,05 arredonda para 4,1 no HAB e se uma resposta inválida de ansiedade impede o cálculo da HADS-A enquanto a HADS-D continua disponível quando suas respostas estão completas.
- **Comunicação dos resultados.** O relatório geral compara as unidades e mostra as contagens junto aos percentuais. As devolutivas mostram como apresentar os resultados de uma pessoa. Para montar os dois exemplos, foi escolhido o menor código fictício de cada uma das unidades A e B.

## Projeto relacionado

O **HumanizaSUS** analisa a humanização nas unidades de saúde. O **Tecendo Cuidado** complementa esse trabalho com um olhar para o bem-estar dos profissionais que atuam nessas unidades. [HumanizaSUS no GitHub](https://github.com/alanadami/humanizaSus)

## Reproduzir localmente

Use Python 3.14. Com um ambiente virtual ativo, execute os comandos na pasta que contém este README.

```bash
python -m pip install -r requirements.txt
python gerar_relatorios.py
```

O script recria os três PDFs na pasta `relatorios/` e o gráfico em `figuras/`. Para refazer a análise no VS Code, abra `eda_portfolio.ipynb`, selecione o mesmo ambiente Python para executar o notebook e rode todas as células. O notebook já inclui os resultados da execução para consulta.
