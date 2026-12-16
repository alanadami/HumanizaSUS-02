"""Gera as duas devolutivas fictícias, o relatório coletivo e a figura do README."""

from xml.sax.saxutils import escape

import pandas as pd
from reportlab.graphics import renderSVG
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from analise import (
    FAIXAS_HADS, FAIXAS_IGHV, GRUPOS_BAT, GRUPOS_HAB, INSUFICIENTE, METRICAS,
    RAIZ, SEM_SINAL_BAT, UNIDADES, arredondar_hab, calcular_escores, carregar,
    classificar, codificar, distribuir, resumir,
)


INK = colors.HexColor("#15314A")
MUTED = colors.HexColor("#496176")
TEAL = colors.HexColor("#116968")
PALE = colors.HexColor("#EDF5F6")
GRID = colors.HexColor("#D7E2EB")
AMARELO = colors.HexColor("#FFF0CD")
VERMELHO = colors.HexColor("#F9E2DE")
MARGEM = 40
LARGURA = int(A4[0]) - 2 * MARGEM - 12
ESTILOS = {
    "titulo": ParagraphStyle("Titulo", fontName="Helvetica-Bold", fontSize=26, leading=29, textColor=INK, spaceAfter=8),
    "intro": ParagraphStyle("Intro", fontSize=11, leading=15, textColor=MUTED, spaceAfter=12),
    "secao": ParagraphStyle("Secao", fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=TEAL, spaceBefore=15, spaceAfter=6, keepWithNext=True),
    "texto": ParagraphStyle("Texto", fontSize=10, leading=14, textColor=INK, spaceAfter=8),
    "nota": ParagraphStyle("Nota", fontSize=9, leading=12, textColor=MUTED, spaceBefore=6, spaceAfter=5),
    "celula": ParagraphStyle("Celula", fontSize=9, leading=11, textColor=INK),
    "cabecalho": ParagraphStyle("Cabecalho", fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=colors.white),
}


def numero(valor, casas=1):
    if pd.isna(valor):
        return "–"
    return f"{valor:.{casas}f}".replace(".", ",")


def par(texto, estilo="texto"):
    return Paragraph(escape(str(texto)), ESTILOS[estilo])


def tabela(linhas, larguras, sinais=False):
    definicoes = [
        ("BACKGROUND", (0, 0), (-1, 0), INK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALE, colors.white]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, -1), (-1, -1), 0.5, GRID),
    ]
    if sinais:
        for linha, (_, _, rotulo) in enumerate(linhas[1:], 1):
            if rotulo.startswith(("Ponto de atenção", "Ponto de alerta")):
                cor = AMARELO if rotulo.startswith("Ponto de atenção") else VERMELHO
                definicoes.append(("BACKGROUND", (-1, linha), (-1, linha), cor))
    celulas = [[par(c, "cabecalho" if i == 0 else "celula") for c in linha] for i, linha in enumerate(linhas)]
    return Table(celulas, colWidths=larguras, hAlign="LEFT", repeatRows=1, style=TableStyle(definicoes))


def moldura(canvas, documento):
    largura, altura = documento.pagesize
    canvas.setFillColor(TEAL)
    canvas.rect(0, altura - 9, largura, 9, fill=1, stroke=0)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(MARGEM + 6, altura - 35, "TECENDO CUIDADO")
    canvas.setFont("Helvetica", 9)
    canvas.drawRightString(largura - MARGEM - 6, altura - 35, "DADOS SINTÉTICOS  /  PORTFÓLIO")
    canvas.setStrokeColor(GRID)
    canvas.line(MARGEM + 6, 48, largura - MARGEM - 6, 48)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGEM + 6, 33, "Demonstração de análise preventiva")
    canvas.drawRightString(largura - MARGEM - 6, 33, str(documento.page))


def salvar_pdf(caminho, titulo, elementos, paginas_esperadas):
    documento = SimpleDocTemplate(
        str(caminho), pagesize=A4, leftMargin=MARGEM, rightMargin=MARGEM,
        topMargin=57, bottomMargin=56, title=titulo, author="Tecendo Cuidado | Portfólio",
    )
    documento.build(elementos, onFirstPage=moldura, onLaterPages=moldura)
    if documento.page != paginas_esperadas:
        raise RuntimeError(f"{caminho.name}: {documento.page} páginas; esperadas {paginas_esperadas}.")


def criar_individual(caminho, participante, resultado, faixas, exatos):
    elementos = [
        par("Devolutiva individual", "titulo"),
        par(f"{participante}  •  {resultado['Unidade']}  •  Caso ilustrativo", "intro"),
        par("BAT | Esgotamento ocupacional", "secao"),
    ]
    bat = [("Dimensão", "Escore (0–100%)", "Faixa")]
    textos_bat = {
        SEM_SINAL_BAT: "",
        "Ponto de atenção": "Ponto de atenção · Orientação",
        "Ponto de alerta": "Ponto de alerta · Ação e/ou orientação",
    }
    for grupo in GRUPOS_BAT:
        faixa = faixas[grupo]
        bat.append((grupo, f"{numero(resultado[grupo])}%" if pd.notna(resultado[grupo]) else "–", textos_bat.get(faixa, faixa)))
    geral = resultado["BAT geral"]
    bat.append(("BAT geral", f"{numero(geral)}%" if pd.notna(geral) else INSUFICIENTE, ""))
    elementos.extend([
        tabela(bat, [198, 126, LARGURA - 324], sinais=True),
        par("As faixas se aplicam às dimensões. De 50% a 60% há ponto de atenção; acima de 60%, ponto de alerta.", "nota"),
        par("HADS | Ansiedade e depressão", "secao"),
        tabela([
            ("Subescala", "Escore (0–21)", "Faixa"),
            ("HADS-A • Ansiedade", numero(resultado["HADS-A"], 0), faixas["HADS-A"]),
            ("HADS-D • Depressão", numero(resultado["HADS-D"], 0), faixas["HADS-D"]),
        ], [198, 100, LARGURA - 298]),
        par("As subescalas são independentes. Faixas do projeto: 0–7, 8–11 e 12–21.", "nota"),
        par("HAB | Hábitos de vida e saúde", "secao"),
    ])
    hab = [("Dimensão", "Escore (0–5)", "Faixa")]
    for grupo in (*GRUPOS_HAB, "IGHV"):
        hab.append((grupo, numero(arredondar_hab(exatos[grupo])), faixas[grupo]))
    elementos.extend([
        tabela(hab, [198, 100, LARGURA - 298]),
        par("Movimento é a média de HAB07 a HAB09. HAB06 informa se houve prática de atividade física.", "nota"),
        par("O IGHV é a média das cinco dimensões, com o mesmo peso para cada uma.", "nota"),
        Spacer(1, 10),
        par("Esta devolutiva ilustra como os resultados seriam apresentados em uma avaliação preventiva. Use o caso para entender as escalas e comparar as dimensões do próprio registro. Dados inteiramente fictícios, sem finalidade diagnóstica.", "nota"),
    ])
    salvar_pdf(caminho, f"Devolutiva sintética {participante}", elementos, 1)


def fracao(distribuicao, unidade, indicador, faixa):
    linha = distribuicao.loc[(unidade, indicador, faixa)]
    return int(linha["N"]), int(linha["Denominador"])


def proporcao(distribuicao, unidade, indicador, faixa):
    quantidade, validos = fracao(distribuicao, unidade, indicador, faixa)
    return f"{quantidade}/{validos} ({numero(100 * quantidade / validos)}%)" if validos else "–"


def painel(distribuicao, largura=LARGURA):
    figura = Drawing(largura, 181)
    espaco = 20
    painel_largura = (largura - espaco) / 2
    for i, (indicador, faixa, titulo, cor) in enumerate((
        ("Exaustão", "Ponto de alerta", "BAT  •  Alerta em exaustão", TEAL),
        ("HADS-A", FAIXAS_HADS[-1], "HADS-A  •  Sintomas prováveis", colors.HexColor("#56549A")),
    )):
        painel_x = i * (painel_largura + espaco)
        x = painel_x + 18
        eixo = painel_largura - 56
        figura.add(Rect(painel_x, 3, painel_largura, 174, rx=7, ry=7, fillColor=PALE, strokeColor=None))
        figura.add(String(x, 155, titulo, fontName="Helvetica-Bold", fontSize=11, fillColor=INK))
        figura.add(String(x, 140, "Percentual das respostas válidas", fontSize=8, fillColor=MUTED))
        for tique in (0, 25, 50, 75, 100):
            coluna = x + eixo * tique / 100
            figura.add(Line(coluna, 29, coluna, 122, strokeColor=GRID, strokeWidth=0.6))
            figura.add(String(coluna, 14, f"{tique}%", fontSize=7, fillColor=MUTED, textAnchor="middle"))
        for indice, unidade in enumerate(UNIDADES):
            n, total = fracao(distribuicao, unidade, indicador, faixa)
            y = 108 - 32 * indice
            tamanho = eixo * n / total if total else 0
            figura.add(String(x, y + 7, f"Unidade {unidade[-1]}", fontSize=8, fillColor=INK))
            if tamanho:
                figura.add(Rect(x, y - 5, tamanho, 8, fillColor=cor, strokeColor=None))
            figura.add(String(x + tamanho + 5, y - 4, f"{n}/{total}", fontSize=8, fillColor=INK))
    return figura


def criar_geral(caminho, resumo, distribuicao, auditoria):
    geral = resumo.loc["Geral"]
    total = int(geral.loc["BAT geral", "Registros"])
    linhas = [("Recorte", "Registros", "BAT geral", "HADS-A", "HADS-D", "IGHV")]
    for unidade in ("Geral", *UNIDADES):
        dados = resumo.loc[unidade]
        medias = [numero(dados.loc[indicador, "Média"], 2) for indicador in METRICAS]
        medias[0] = f"{medias[0]}%" if pd.notna(dados.loc["BAT geral", "Média"]) else "–"
        linhas.append((unidade, int(dados.loc["BAT geral", "Registros"]), *medias))
    colunas = [130, 61, 80, 68, 68, LARGURA - 407]
    exaustao = proporcao(distribuicao, "Geral", "Exaustão", "Ponto de alerta")
    ansiedade = proporcao(distribuicao, "Geral", "HADS-A", FAIXAS_HADS[-1])
    depressao = proporcao(distribuicao, "Geral", "HADS-D", FAIXAS_HADS[-1])
    menor_hab = geral.loc[list(GRUPOS_HAB), "Média"].idxmin()
    movimento = numero(geral.loc["Movimento e atividade física", "Média"], 2)
    elementos = [
        par("Panorama das unidades", "titulo"),
        par(f"Análise descritiva de {total} respostas fictícias em três unidades de trabalho.", "intro"),
        par("Indicadores por unidade", "secao"),
        tabela(linhas, colunas),
        par("A tabela mostra médias dos escores individuais. BAT geral em percentual do máximo teórico; HADS-A e HADS-D de 0 a 21; IGHV de 0 a 5.", "nota"),
        par("Como a escolha do indicador muda a leitura", "secao"),
        painel(distribuicao),
        par("Os rótulos das barras mostram quantas pessoas caíram na faixa e quantas tinham escore válido em cada unidade.", "nota"),
        par("O que se observa nesta simulação", "secao"),
        par(f"A exaustão teve {exaustao} na faixa de alerta. Com dados reais, a equipe poderia usar um resultado como esse para verificar com os trabalhadores se carga, jornada ou pausas merecem investigação."),
        par(f"Na faixa de 12–21, a HADS-A contabilizou {ansiedade} e a HADS-D {depressao}. Cada subescala descreve um aspecto diferente; as duas contagens podem incluir as mesmas pessoas."),
        par(f"Em hábitos de vida, {menor_hab.lower()} teve a menor média geral ({numero(geral.loc[menor_hab, 'Média'], 2)}/5). A média de Movimento e atividade física foi de {movimento}/5. A abertura por dimensão ajuda a escolher temas para conversar com as equipes."),
        PageBreak(),
        par("Critérios e distribuição", "titulo"),
        par("Como os resultados foram calculados e como interpretar as comparações.", "intro"),
        par("BAT | Faixas por dimensão", "secao"),
    ]
    rotulos_bat = (SEM_SINAL_BAT, "Ponto de atenção", "Ponto de alerta")
    linhas_bat = [("Dimensão", "<50%", "50–60%", ">60%")]
    for dimensao in GRUPOS_BAT:
        linhas_bat.append((dimensao, *(proporcao(distribuicao, "Geral", dimensao, faixa) for faixa in rotulos_bat)))
    linhas_hads = [("Subescala", "0–7", "8–11", "12–21")]
    for subescala in ("HADS-A", "HADS-D"):
        linhas_hads.append((subescala, *(proporcao(distribuicao, "Geral", subescala, faixa) for faixa in FAIXAS_HADS)))
    colunas_faixas = [200, 100, 100, LARGURA - 400]
    elementos.extend([
        tabela(linhas_bat, colunas_faixas),
        par("São 23 itens de 0 a 5. Cada percentual é a soma dividida pelo máximo possível do grupo. O BAT geral usa os 23 itens e máximo de 115, sem aplicação das faixas das dimensões.", "nota"),
        par("HADS | Faixas por subescala", "secao"),
        tabela(linhas_hads, colunas_faixas),
        par("As somas usam sete itens de 0 a 3 para ansiedade e sete para depressão. As três faixas do projeto são sintomas improváveis, possíveis e prováveis, respectivamente.", "nota"),
        par("HAB | Indicador Geral de Hábitos de Vida", "secao"),
        tabela([("Faixa do IGHV", "Registros válidos"), *[(faixa, proporcao(distribuicao, "Geral", "IGHV", faixa)) for faixa in FAIXAS_IGHV]], [350, LARGURA - 350]),
        par("O HAB usa 15 itens pontuáveis e HAB06 como condição. Movimento é a média de HAB07 a HAB09. Com HAB06 = Não, HAB07 e HAB08 valem zero. Com HAB06 = Sim e HAB07 = Nenhum dia, HAB08 vale zero. O IGHV usa as cinco médias exatas, com peso de 20% cada, e é arredondado para classificar.", "nota"),
        par("Cobertura e limites", "secao"),
        par(f"Nos itens auditados, foram encontradas {int(auditoria['Ausentes'].sum())} respostas em branco e {int(auditoria['Inválidos'].sum())} inválidas. Os percentuais usam respostas válidas do indicador. O notebook também apresenta medianas e quartis para mostrar a dispersão."),
        par("Esta base é simulada e tem 16 a 17 registros por unidade. Diferenças entre unidades ilustram como levantar perguntas para investigação. Elas não sustentam diagnóstico, ranking de equipes nem conclusões sobre causas.", "nota"),
    ])
    salvar_pdf(caminho, "Tecendo Cuidado | Panorama das unidades", elementos, 2)


def main():
    respostas, _ = carregar()
    pontos, auditoria = codificar(respostas)
    resultados, exatos = calcular_escores(respostas, pontos)
    faixas = classificar(resultados, exatos)
    resumo = resumir(resultados)
    distribuicao = distribuir(resultados, faixas)
    pasta = RAIZ / "relatorios"
    pasta.mkdir(exist_ok=True)
    for unidade in UNIDADES[:2]:
        participante = resultados.index[resultados["Unidade"].eq(unidade)].sort_values()[0]
        caminho = pasta / f"devolutiva_individual_unidade_{unidade[-1].lower()}.pdf"
        criar_individual(caminho, participante, resultados.loc[participante], faixas.loc[participante], exatos.loc[participante])
        print(caminho.relative_to(RAIZ))
    geral = pasta / "relatorio_geral_das_unidades.pdf"
    criar_geral(geral, resumo, distribuicao, auditoria)
    print(geral.relative_to(RAIZ))
    figuras = RAIZ / "figuras"
    figuras.mkdir(exist_ok=True)
    renderSVG.drawToFile(painel(distribuicao, largura=640), str(figuras / "comparacao_unidades.svg"))


if __name__ == "__main__":
    main()
