"""Preparação e análise descritiva da demonstração Tecendo Cuidado."""

from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
from pathlib import Path
import re

import pandas as pd


RAIZ = Path(__file__).resolve().parent
ARQUIVO = RAIZ / "dados" / "respostas_sinteticas.xlsx"
UNIDADES = tuple(f"Unidade Fictícia {letra}" for letra in "ABC")
GRUPOS_BAT = {
    "Exaustão": range(1, 5),
    "Distanciamento mental": range(5, 9),
    "Queixas cognitivas e emocionais": range(9, 13),
    "Impacto no trabalho": range(13, 17),
    "Impacto geral": range(17, 24),
}
ROTULOS_BAT = ("Nunca", "Raramente", "Às vezes", "Frequentemente", "Muito frequentemente", "Sempre")
ALTERNATIVAS_HADS = (
    ("Nunca", "Por vezes", "Muitas vezes", "Quase sempre"),
    ("Quase nada", "Só um pouco", "Não tanto agora", "Tanto como antes"),
    ("De modo algum", "Um pouco, mas não me aflige", "Sim, mas não muito forte", "Sim e muito forte"),
    ("Tanto como antes", "Não tanto como antes", "Muito menos agora", "Nunca"),
    ("Quase nunca", "Por vezes", "Muitas vezes", "A maior parte do tempo"),
    ("Quase sempre", "De vez em quando", "Poucas vezes", "Nunca"),
    ("Quase sempre", "Muitas vezes", "Por vezes", "Nunca"),
    ("Nunca", "Por vezes", "Muitas vezes", "Quase sempre"),
    ("Nunca", "Por vezes", "Muitas vezes", "Quase sempre"),
    ("Tenho o mesmo interesse de sempre", "Talvez cuide menos que antes", "Não dou a atenção que devia", "Completamente"),
    ("Nada", "Não muito", "Bastante", "Muito"),
    ("Tanto como antes", "Não tanto como antes", "Bastante menos agora", "Quase nunca"),
    ("Nunca", "Por vezes", "Bastantes vezes", "Muitas vezes"),
    ("Muitas vezes", "De vez em quando", "Poucas vezes", "Quase nunca"),
)
CHAVE_HAB = (
    {"Nunca": 0, "Raramente": 1, "Maioria dos dias": 3, "Todos os dias": 5},
    {"Nenhuma": 0, "1 a 2 porções": 3, "3 ou mais": 5},
    {"Nenhuma": 0, "1 a 2 porções": 3, "3 ou mais": 5},
    {"Todos os dias": 0, "3 a 5 vezes por semana": 1, "1 a 2 vezes por semana": 3, "Raramente": 5},
    {"Menos de 4 copos": 0, "4 a 7 copos": 3, "8 ou mais": 5},
    {"Não": 0, "Sim": 5},
    {"Nenhum dia": 0, "1 a 2 dias": 2, "3 a 4 dias": 4, "5 ou mais dias": 5},
    {"Menos de 30 min": 2, "30 a 60 min": 4, "Mais de 60 min": 5},
    {"Mais de 8 horas": 0, "4 a 8 horas": 3, "Menos de 4 horas": 5},
    {"Menos de 5 horas": 0, "5 a 6 horas": 2, "7 a 8 horas": 5, "Mais de 8 horas": 3},
    {"Raramente": 1, "Às vezes": 2, "Frequentemente": 4, "Sempre": 5},
    {"Sempre": 0, "Frequentemente": 2, "Às vezes": 4, "Raramente": 5},
    {"Sempre": 0, "Frequentemente": 2, "Às vezes": 4, "Raramente": 5},
    {"Ruim": 0, "Regular": 2, "Boa": 4, "Excelente": 5},
    {"Sim": 0, "Ex-fumante": 3, "Não": 5},
    {"Diariamente": 0, "Semanalmente": 2, "Ocasionalmente": 4, "Não consome": 5},
)
GRUPOS_HAB = {
    "Alimentação e hidratação": range(1, 6),
    "Movimento e atividade física": range(7, 10),
    "Sono e recuperação": range(10, 12),
    "Saúde física e funcionalidade": range(12, 15),
    "Comportamentos de saúde": range(15, 17),
}
SUBESCALAS_HADS = {"HADS-A": range(1, 15, 2), "HADS-D": range(2, 15, 2)}
FAIXAS_HADS = ("Sintomas improváveis", "Sintomas possíveis", "Sintomas prováveis")
FAIXAS_HAB = ("Prioridade de cuidado", "Necessita de melhoria", "Atenção", "Favorável", "Muito favorável")
FAIXAS_IGHV = (
    "Necessidade de atenção prioritária", "Necessidade de melhorias importantes",
    "Hábitos que merecem atenção", "Hábitos favoráveis", "Hábitos muito favoráveis",
)
INSUFICIENTE = "Dados insuficientes"
SEM_SINAL_BAT = "Abaixo de 50%"
METRICAS = ("BAT geral", "HADS-A", "HADS-D", "IGHV")


def codigo(instrumento, numero):
    return f"{instrumento}{numero:02d}"


def carregar(caminho=ARQUIVO):
    quadro = pd.read_excel(caminho, sheet_name="Respostas", engine="openpyxl")
    emails = quadro["Endereço de e-mail"].astype("string").str.strip().str.lower()
    sufixos = emails.str.extract(r"^participante\.sintetico([0-9]{2,})@example\.com$", expand=False)
    if sufixos.isna().any() or sufixos.duplicated().any():
        raise ValueError("A demonstração requer identificadores sintéticos únicos.")
    unidades = quadro["Unidade de trabalho"]
    if not unidades.isin(UNIDADES).all():
        raise ValueError("Há unidade ausente ou desconhecida.")
    renomear = {}
    for coluna in quadro:
        item = re.match(r"^\s*(BAT|HADS|HAB)\s*(\d+)\b", coluna)
        if item:
            instrumento, numero = item.groups()
            renomear[coluna] = codigo(instrumento, int(numero))
    quadro = quadro.rename(columns=renomear)
    if not quadro.columns.is_unique:
        raise ValueError("Há cabeçalhos de itens duplicados.")
    pergunta_aberta = next(coluna for coluna in quadro if coluna.startswith("ATENÇÃO:"))
    quadro.index = pd.Index("SIM-" + sufixos, name="id_participante")
    itens = [codigo(nome, i) for nome, total in (("BAT", 23), ("HADS", 14), ("HAB", 18)) for i in range(1, total + 1)]
    return quadro[["Unidade de trabalho", *itens]].rename(columns={"Unidade de trabalho": "Unidade"}), {
        "Registros": len(quadro),
        "Campos no Excel": len(quadro.columns),
        "Unidades": unidades.nunique(),
        "IDs duplicados": int(sufixos.duplicated().sum()),
        "Respostas abertas finais em branco": int(quadro[pergunta_aberta].isna().sum()),
    }


def codificar(respostas):
    pontos = pd.DataFrame(index=respostas.index)
    auditoria = []

    def mapear(item, textos, chave):
        valores = textos.map(chave).astype("Int64")
        pontos[item] = valores
        auditoria.append((item, int(textos.isna().sum()), int((textos.notna() & valores.isna()).sum())))

    for numero in range(1, 24):
        item = codigo("BAT", numero)
        textos = respostas[item].astype("string").str.strip().replace("", pd.NA)
        chave = {rotulo: valor for valor, rotulo in enumerate(ROTULOS_BAT)}
        if numero > 3:
            textos = textos.str.replace(r"\s*[-–—]\s*", " – ", n=1, regex=True)
            chave = {f"{valor} – {rotulo}": valor for rotulo, valor in chave.items()}
        mapear(item, textos, chave)

    for numero, alternativas in enumerate(ALTERNATIVAS_HADS, 1):
        item = codigo("HADS", numero)
        textos = respostas[item].astype("string").str.strip().replace("", pd.NA)
        mapear(item, textos, {rotulo: valor for valor, rotulo in enumerate(alternativas)})

    for numero, chave in enumerate(CHAVE_HAB, 1):
        item = codigo("HAB", numero)
        textos = respostas[item].astype("string").str.strip().replace("", pd.NA)
        textos = textos.str.replace(r"^\d+\s*[-–—]\s*", "", regex=True)
        mapear(item, textos, chave)

    return pontos, pd.DataFrame(auditoria, columns=["Item", "Ausentes", "Inválidos"]).set_index("Item")


def faixa_bat(valor):
    if pd.isna(valor):
        return INSUFICIENTE
    if valor > 60:
        return "Ponto de alerta"
    if valor >= 50:
        return "Ponto de atenção"
    return SEM_SINAL_BAT


def faixa_hads(valor):
    if pd.isna(valor):
        return INSUFICIENTE
    if not 0 <= valor <= 21:
        raise ValueError("Escore HADS fora da faixa de 0 a 21.")
    return FAIXAS_HADS[0 if valor <= 7 else 1 if valor <= 11 else 2]


def arredondar_hab(valor):
    if pd.isna(valor):
        return None
    with localcontext() as contexto:
        contexto.prec = 30
        return (Decimal(valor.numerator) / Decimal(valor.denominator)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def faixa_hab(valor, rotulos):
    arredondado = arredondar_hab(valor)
    if arredondado is None:
        return INSUFICIENTE
    return next(rotulo for limite, rotulo in enumerate(rotulos, 1) if arredondado <= limite)


def calcular_escores(respostas, pontos):
    resultados = respostas[["Unidade"]].copy()

    def somar(instrumento, itens):
        dados = pontos[[codigo(instrumento, numero) for numero in itens]]
        return dados.sum(axis=1, min_count=len(itens))

    for grupo, itens in (*GRUPOS_BAT.items(), ("BAT geral", range(1, 24))):
        resultados[grupo] = somar("BAT", itens) * 100 / (5 * len(itens))

    for subescala, itens in SUBESCALAS_HADS.items():
        resultados[subescala] = somar("HADS", itens)

    hab = pontos[[codigo("HAB", numero) for numero in range(1, 17)]].copy()
    sem_pratica = hab["HAB06"].eq(0).fillna(False)
    sem_dias = (hab["HAB06"].eq(5) & hab["HAB07"].eq(0)).fillna(False)
    hab.loc[sem_pratica, "HAB07"] = 0
    hab.loc[sem_pratica | sem_dias, "HAB08"] = 0
    hab.loc[hab["HAB06"].isna(), "HAB07"] = pd.NA
    valores_exatos = pd.DataFrame(index=hab.index)
    for grupo, itens in GRUPOS_HAB.items():
        soma = hab[[codigo("HAB", numero) for numero in itens]].sum(axis=1, min_count=len(itens))
        valores_exatos[grupo] = pd.Series(
            [None if pd.isna(valor) else Fraction(int(valor), len(itens)) for valor in soma],
            index=hab.index, dtype=object,
        )
    valores_exatos["IGHV"] = pd.Series(
        [sum(linha) / len(linha) if all(pd.notna(valor) for valor in linha) else None
         for linha in valores_exatos.itertuples(index=False, name=None)],
        index=hab.index, dtype=object,
    )
    for grupo in valores_exatos:
        resultados[grupo] = [float(valor) if pd.notna(valor) else float("nan") for valor in valores_exatos[grupo]]
    return resultados, valores_exatos


def classificar(resultados, valores_exatos):
    faixas = pd.DataFrame(index=resultados.index)
    for grupo in GRUPOS_BAT:
        faixas[grupo] = resultados[grupo].map(faixa_bat)
    for subescala in SUBESCALAS_HADS:
        faixas[subescala] = resultados[subescala].map(faixa_hads)
    for grupo in valores_exatos:
        rotulos = FAIXAS_IGHV if grupo == "IGHV" else FAIXAS_HAB
        faixas[grupo] = valores_exatos[grupo].map(lambda valor: faixa_hab(valor, rotulos))
    return faixas


def recortes(resultados):
    yield "Geral", resultados
    for unidade in UNIDADES:
        yield unidade, resultados.loc[resultados["Unidade"].eq(unidade)]


def resumir(resultados):
    linhas = []
    for unidade, grupo in recortes(resultados):
        for indicador in (*METRICAS, *GRUPOS_BAT, *GRUPOS_HAB):
            valores = grupo[indicador].dropna()
            linhas.append({
                "Unidade": unidade, "Indicador": indicador, "Registros": len(grupo), "Válidos": len(valores),
                "Média": valores.mean(), "Mediana": valores.median(),
                "P25": valores.quantile(0.25), "P75": valores.quantile(0.75),
            })
    return pd.DataFrame(linhas).set_index(["Unidade", "Indicador"])


def distribuir(resultados, faixas):
    linhas = []
    indicadores = {
        **dict.fromkeys(GRUPOS_BAT, (SEM_SINAL_BAT, "Ponto de atenção", "Ponto de alerta")),
        **dict.fromkeys(SUBESCALAS_HADS, FAIXAS_HADS),
        **dict.fromkeys(GRUPOS_HAB, FAIXAS_HAB),
        "IGHV": FAIXAS_IGHV,
    }
    for unidade, grupo in recortes(resultados):
        for indicador, categorias in indicadores.items():
            classificacoes = faixas.loc[grupo.index, indicador]
            validos = int(grupo[indicador].notna().sum())
            for faixa in (*categorias, INSUFICIENTE):
                quantidade = int(classificacoes.eq(faixa).sum())
                denominador = len(grupo) if faixa == INSUFICIENTE else validos
                percentual = quantidade * 100 / denominador if denominador else None
                linhas.append((unidade, indicador, faixa, quantidade, denominador, percentual))
    return pd.DataFrame(linhas, columns=["Unidade", "Indicador", "Faixa", "N", "Denominador", "%"]).set_index(
        ["Unidade", "Indicador", "Faixa"]
    )
