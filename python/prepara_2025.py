"""
Prepara os microdados do ENEM 2025 para o painel no Power BI.

Entradas (pasta microdados_enem_2025/DADOS):
    RESULTADOS_2025.csv     notas e escola de conclusão (2,1 GB)
    PARTICIPANTES_2025.csv  perfil e questionário (500 MB)

Saídas (pasta data/processed):
    resultados_2025.parquet       uma linha por inscrito, só as colunas do painel
    perfil_participantes_2025.parquet  contagem de inscritos por combinação de perfil
    municipios_2025.csv           código, nome e UF de cada município que aparece

Os dois arquivos do INEP não têm chave em comum (LGPD), então não são cruzados.

Uso (na pasta do projeto):
    python python/prepara_2025.py
"""

from pathlib import Path
import time

import pandas as pd

PASTA_PROJETO = Path(__file__).resolve().parents[1]
PASTA_DADOS = PASTA_PROJETO / "microdados_enem_2025" / "DADOS"
PASTA_SAIDA = PASTA_PROJETO / "data" / "processed"
TAMANHO_BLOCO = 500_000

COLUNAS_RESULTADOS = {
    "CO_ESCOLA": "Int64",
    "CO_MUNICIPIO_ESC": "Int64",
    "NO_MUNICIPIO_ESC": "string",
    "SG_UF_ESC": "string",
    "TP_DEPENDENCIA_ADM_ESC": "Int8",
    "TP_LOCALIZACAO_ESC": "Int8",
    "CO_MUNICIPIO_PROVA": "Int64",
    "NO_MUNICIPIO_PROVA": "string",
    "SG_UF_PROVA": "string",
    "TP_PRESENCA_CN": "Int8",
    "TP_PRESENCA_CH": "Int8",
    "TP_PRESENCA_LC": "Int8",
    "TP_PRESENCA_MT": "Int8",
    "NU_NOTA_CN": "Float32",
    "NU_NOTA_CH": "Float32",
    "NU_NOTA_LC": "Float32",
    "NU_NOTA_MT": "Float32",
    "TP_LINGUA": "Int8",
    "TP_STATUS_REDACAO": "Int8",
    "NU_NOTA_COMP1": "Float32",
    "NU_NOTA_COMP2": "Float32",
    "NU_NOTA_COMP3": "Float32",
    "NU_NOTA_COMP4": "Float32",
    "NU_NOTA_COMP5": "Float32",
    "NU_NOTA_REDACAO": "Float32",
}

COLUNAS_PERFIL = {
    "SG_UF_PROVA": "string",
    "TP_FAIXA_ETARIA": "Int8",
    "TP_SEXO": "string",
    "TP_COR_RACA": "Int8",
    "TP_ST_CONCLUSAO": "Int8",
    "IN_TREINEIRO": "Int8",
    "Q007": "string",  # renda mensal da família
    "Q023": "string",  # tipo de escola no ensino médio
}


def descobre_codificacao(arquivo: Path) -> str:
    """Confere o arquivo inteiro: se todo ele for UTF-8 válido, usa UTF-8; senão, latin-1.

    Olhar só o começo não basta: nomes com acento (ex.: São Paulo) podem
    aparecer só no meio do arquivo.
    """
    import codecs
    decodificador = codecs.getincrementaldecoder("utf-8")()
    with open(arquivo, "rb") as f:
        while bloco := f.read(64 * 1024 * 1024):
            try:
                decodificador.decode(bloco)
            except UnicodeDecodeError:
                
                return "latin-1"
    return "utf-8"


def le_em_blocos(arquivo: Path, colunas: dict):
    codificacao = descobre_codificacao(arquivo)
    print(f"  codificação: {codificacao}")
    return pd.read_csv(
        arquivo,
        sep=";",
        encoding=codificacao,
        usecols=list(colunas),
        dtype=colunas,
        chunksize=TAMANHO_BLOCO,
    )


def prepara_resultados():
    arquivo = PASTA_DADOS / "RESULTADOS_2025.csv"
    print(f"\nLendo {arquivo.name} ...")
    blocos = []
    total = 0
    for i, bloco in enumerate(le_em_blocos(arquivo, COLUNAS_RESULTADOS), start=1):
        total += len(bloco)
        blocos.append(bloco)
        print(f"  bloco {i}: {total:,} linhas lidas".replace(",", "."))
    df = pd.concat(blocos, ignore_index=True)

    # Presente nos dois dias: dia 1 = LC e CH, dia 2 = CN e MT
    # (presença vazia conta como ausente)
    dia1 = (df["TP_PRESENCA_LC"] == 1).fillna(False) & (df["TP_PRESENCA_CH"] == 1).fillna(False)
    dia2 = (df["TP_PRESENCA_CN"] == 1).fillna(False) & (df["TP_PRESENCA_MT"] == 1).fillna(False)
    df["IN_PRESENTE_DIA1"] = dia1.astype("Int8")
    df["IN_PRESENTE_DIA2"] = dia2.astype("Int8")
    df["IN_PRESENTE_DOIS_DIAS"] = (dia1 & dia2).astype("Int8")

    # Média das 5 notas, só para quem tem as 5 (redação inclusive)
    notas = ["NU_NOTA_CN", "NU_NOTA_CH", "NU_NOTA_LC", "NU_NOTA_MT", "NU_NOTA_REDACAO"]
    df["NU_MEDIA_GERAL"] = df[notas].mean(axis=1, skipna=False).astype("Float32")

    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

    # Tabela de municípios (escola e prova), com UF
    mun_esc = df[["CO_MUNICIPIO_ESC", "NO_MUNICIPIO_ESC", "SG_UF_ESC"]].dropna().drop_duplicates()
    mun_esc.columns = ["CO_MUNICIPIO", "NO_MUNICIPIO", "SG_UF"]
    mun_prova = df[["CO_MUNICIPIO_PROVA", "NO_MUNICIPIO_PROVA", "SG_UF_PROVA"]].dropna().drop_duplicates()
    mun_prova.columns = ["CO_MUNICIPIO", "NO_MUNICIPIO", "SG_UF"]
    municipios = (
        pd.concat([mun_esc, mun_prova])
        .drop_duplicates(subset="CO_MUNICIPIO")
        .sort_values("CO_MUNICIPIO")
    )
    municipios.to_csv(PASTA_SAIDA / "municipios_2025.csv", index=False, encoding="utf-8")

    # O fato fica só com códigos; os nomes vão para a tabela de municípios
    df = df.drop(columns=["NO_MUNICIPIO_ESC", "NO_MUNICIPIO_PROVA"])
    df.to_parquet(PASTA_SAIDA / "resultados_2025.parquet", index=False)

    # Conferência
    print("\nConferência dos resultados:")
    print(f"  linhas (inscritos):              {len(df):>12,}".replace(",", "."))
    print(f"  presentes no dia 1:              {int(df['IN_PRESENTE_DIA1'].sum()):>12,}".replace(",", "."))
    print(f"  presentes no dia 2:              {int(df['IN_PRESENTE_DIA2'].sum()):>12,}".replace(",", "."))
    print(f"  presentes nos dois dias:         {int(df['IN_PRESENTE_DOIS_DIAS'].sum()):>12,}".replace(",", "."))
    print(f"  com escola informada:            {int(df['CO_ESCOLA'].notna().sum()):>12,}".replace(",", "."))
    print(f"  com média geral (5 notas):       {int(df['NU_MEDIA_GERAL'].notna().sum()):>12,}".replace(",", "."))
    print(f"  municípios na tabela:            {len(municipios):>12,}".replace(",", "."))
    print("  média nacional de cada prova (só quem tem nota):")
    for c in notas:
        print(f"    {c:<18} {df[c].mean():7.1f}   (mín {df[c].min():.1f}, máx {df[c].max():.1f})")
    print("  linhas por rede da escola (vazio = sem escola informada):")
    print(df["TP_DEPENDENCIA_ADM_ESC"].value_counts(dropna=False).sort_index().to_string())
    print("  linhas por UF da prova:", df["SG_UF_PROVA"].nunique(), "UFs")


def prepara_perfil():
    arquivo = PASTA_DADOS / "PARTICIPANTES_2025.csv"
    print(f"\nLendo {arquivo.name} ...")
    grupos = list(COLUNAS_PERFIL)
    contagens = []
    total = 0
    for i, bloco in enumerate(le_em_blocos(arquivo, COLUNAS_PERFIL), start=1):
        total += len(bloco)
        contagens.append(bloco.groupby(grupos, dropna=False).size().rename("QT_INSCRITOS"))
        print(f"  bloco {i}: {total:,} linhas lidas".replace(",", "."))
    perfil = (
        pd.concat(contagens)
        .groupby(level=list(range(len(grupos))), dropna=False)
        .sum()
        .reset_index()
    )
    perfil.to_parquet(PASTA_SAIDA / "perfil_participantes_2025.parquet", index=False)

    print("\nConferência do perfil:")
    print(f"  inscritos lidos:                 {total:>12,}".replace(",", "."))
    print(f"  soma das contagens:              {int(perfil['QT_INSCRITOS'].sum()):>12,}".replace(",", "."))
    print(f"  combinações de perfil (linhas):  {len(perfil):>12,}".replace(",", "."))
    print("  bate?", "sim" if total == perfil["QT_INSCRITOS"].sum() else "NÃO")


if __name__ == "__main__":
    inicio = time.time()
    prepara_resultados()
    prepara_perfil()
    print(f"\nPronto em {time.time() - inicio:.0f} s. Arquivos em {PASTA_SAIDA}")
