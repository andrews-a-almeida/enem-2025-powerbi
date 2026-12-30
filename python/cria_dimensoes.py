"""
Cria as tabelas de dimensão do painel ENEM 2025 (uma CSV para cada).

Os códigos e nomes vêm do Dicionário_Microdados_Enem_2025.xlsx do INEP.
Ficam escritos aqui no código para que qualquer pessoa veja de onde vem
cada nome, sem precisar abrir o dicionário.

Saída: data/processed/dim_*.csv

Uso (na pasta do projeto, com o .venv ativo):
    python python/cria_dimensoes.py
"""

from pathlib import Path

import pandas as pd

PASTA_SAIDA = Path(__file__).resolve().parents[1] / "data" / "processed"

# ---------------------------------------------------------------------------
# Tabelas do arquivo RESULTADOS (notas)
# ---------------------------------------------------------------------------

# UF: sigla, nome, código do IBGE e região
UFS = [
    ("RO", "Rondônia", 11, "Norte"),
    ("AC", "Acre", 12, "Norte"),
    ("AM", "Amazonas", 13, "Norte"),
    ("RR", "Roraima", 14, "Norte"),
    ("PA", "Pará", 15, "Norte"),
    ("AP", "Amapá", 16, "Norte"),
    ("TO", "Tocantins", 17, "Norte"),
    ("MA", "Maranhão", 21, "Nordeste"),
    ("PI", "Piauí", 22, "Nordeste"),
    ("CE", "Ceará", 23, "Nordeste"),
    ("RN", "Rio Grande do Norte", 24, "Nordeste"),
    ("PB", "Paraíba", 25, "Nordeste"),
    ("PE", "Pernambuco", 26, "Nordeste"),
    ("AL", "Alagoas", 27, "Nordeste"),
    ("SE", "Sergipe", 28, "Nordeste"),
    ("BA", "Bahia", 29, "Nordeste"),
    ("MG", "Minas Gerais", 31, "Sudeste"),
    ("ES", "Espírito Santo", 32, "Sudeste"),
    ("RJ", "Rio de Janeiro", 33, "Sudeste"),
    ("SP", "São Paulo", 35, "Sudeste"),
    ("PR", "Paraná", 41, "Sul"),
    ("SC", "Santa Catarina", 42, "Sul"),
    ("RS", "Rio Grande do Sul", 43, "Sul"),
    ("MS", "Mato Grosso do Sul", 50, "Centro-Oeste"),
    ("MT", "Mato Grosso", 51, "Centro-Oeste"),
    ("GO", "Goiás", 52, "Centro-Oeste"),
    ("DF", "Distrito Federal", 53, "Centro-Oeste"),
]

# Rede da escola (TP_DEPENDENCIA_ADM_ESC). O código 0 não existe no INEP:
# usamos para quem não tem escola informada (no Power BI, vazio vira 0).
REDES = [
    (0, "Sem escola informada", "Sem escola informada", 5),
    (1, "Federal", "Pública", 3),
    (2, "Estadual", "Pública", 1),
    (3, "Municipal", "Pública", 4),
    (4, "Privada", "Privada", 2),
]

# Localização da escola (TP_LOCALIZACAO_ESC), mesmo uso do código 0
LOCALIZACOES = [
    (0, "Sem escola informada"),
    (1, "Urbana"),
    (2, "Rural"),
]

# Situação da redação (TP_STATUS_REDACAO). O código 5 não existe no dicionário.
STATUS_REDACAO = [
    (1, "Sem problemas", 0),
    (2, "Anulada", 1),
    (3, "Cópia do texto motivador", 1),
    (4, "Em branco", 1),
    (6, "Fuga ao tema", 1),
    (7, "Não atendimento ao tipo textual", 1),
    (8, "Texto insuficiente", 1),
    (9, "Parte desconectada", 1),
]

# Língua estrangeira (TP_LINGUA)
LINGUAS = [(0, "Inglês"), (1, "Espanhol")]

# ---------------------------------------------------------------------------
# Tabelas do arquivo PARTICIPANTES (perfil)
# ---------------------------------------------------------------------------

FAIXAS_ETARIAS = [
    (1, "Menor de 17 anos", "Até 17 anos"),
    (2, "17 anos", "Até 17 anos"),
    (3, "18 anos", "18 a 20 anos"),
    (4, "19 anos", "18 a 20 anos"),
    (5, "20 anos", "18 a 20 anos"),
    (6, "21 anos", "21 a 25 anos"),
    (7, "22 anos", "21 a 25 anos"),
    (8, "23 anos", "21 a 25 anos"),
    (9, "24 anos", "21 a 25 anos"),
    (10, "25 anos", "21 a 25 anos"),
    (11, "26 a 30 anos", "26 a 30 anos"),
    (12, "31 a 35 anos", "31 a 40 anos"),
    (13, "36 a 40 anos", "31 a 40 anos"),
    (14, "41 a 45 anos", "41 anos ou mais"),
    (15, "46 a 50 anos", "41 anos ou mais"),
    (16, "51 a 55 anos", "41 anos ou mais"),
    (17, "56 a 60 anos", "41 anos ou mais"),
    (18, "61 a 65 anos", "41 anos ou mais"),
    (19, "66 a 70 anos", "41 anos ou mais"),
    (20, "Maior de 70 anos", "41 anos ou mais"),
]

SEXOS = [("F", "Feminino"), ("M", "Masculino")]

CORES_RACAS = [
    (0, "Não declarado"),
    (1, "Branca"),
    (2, "Preta"),
    (3, "Parda"),
    (4, "Amarela"),
    (5, "Indígena"),
]

CONCLUSAO = [
    (1, "Já concluiu o ensino médio"),
    (2, "Concluinte em 2025"),
    (3, "Conclui após 2025"),
    (4, "Não concluiu e não está cursando"),
]

# Q007: renda mensal da família. Salário mínimo de 2025 = R$ 1.518,00.
# Cada letra vira uma faixa agrupada em salários mínimos (SM).
RENDAS = [
    ("A", "Nenhuma renda", "Até 1 SM", 1),
    ("B", "Até R$ 1.518,00", "Até 1 SM", 1),
    ("C", "R$ 1.518,01 a R$ 2.277,00", "1 a 3 SM", 2),
    ("D", "R$ 2.277,01 a R$ 3.036,00", "1 a 3 SM", 2),
    ("E", "R$ 3.036,01 a R$ 3.795,00", "1 a 3 SM", 2),
    ("F", "R$ 3.795,01 a R$ 4.554,00", "1 a 3 SM", 2),
    ("G", "R$ 4.554,01 a R$ 6.072,00", "3 a 5 SM", 3),
    ("H", "R$ 6.072,01 a R$ 7.590,00", "3 a 5 SM", 3),
    ("I", "R$ 7.590,01 a R$ 9.108,00", "5 a 10 SM", 4),
    ("J", "R$ 9.108,01 a R$ 10.626,00", "5 a 10 SM", 4),
    ("K", "R$ 10.626,01 a R$ 12.144,00", "5 a 10 SM", 4),
    ("L", "R$ 12.144,01 a R$ 13.662,00", "5 a 10 SM", 4),
    ("M", "R$ 13.662,01 a R$ 15.180,00", "5 a 10 SM", 4),
    ("N", "R$ 15.180,01 a R$ 18.216,00", "Mais de 10 SM", 5),
    ("O", "R$ 18.216,01 a R$ 22.770,00", "Mais de 10 SM", 5),
    ("P", "R$ 22.770,01 a R$ 30.360,00", "Mais de 10 SM", 5),
    ("Q", "Acima de R$ 30.360,00", "Mais de 10 SM", 5),
]

# Q023: tipo de escola em que cursou o ensino médio
TIPOS_ESCOLA = [
    ("A", "Só escola pública", "Pública"),
    ("B", "Pública e privada, sem bolsa", "Mista"),
    ("C", "Pública e privada, com bolsa", "Mista"),
    ("D", "Só privada, sem bolsa integral", "Privada"),
    ("E", "Só privada, com bolsa integral", "Privada"),
    ("F", "Não frequentou o ensino médio", "Não frequentou"),
]


def salva(nome: str, linhas: list, colunas: list) -> None:
    tabela = pd.DataFrame(linhas, columns=colunas)
    tabela.to_csv(PASTA_SAIDA / f"{nome}.csv", index=False, encoding="utf-8")
    print(f"  {nome}.csv: {len(tabela)} linhas")


if __name__ == "__main__":
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    print("Criando dimensões em", PASTA_SAIDA)

    salva("dim_uf", UFS, ["SG_UF", "NO_UF", "CO_UF", "NO_REGIAO"])
    salva("dim_rede", REDES, ["TP_DEPENDENCIA_ADM_ESC", "NO_REDE", "NO_REDE_GRUPO", "NU_ORDEM"])
    salva("dim_localizacao", LOCALIZACOES, ["TP_LOCALIZACAO_ESC", "NO_LOCALIZACAO"])
    salva("dim_status_redacao", STATUS_REDACAO, ["TP_STATUS_REDACAO", "NO_STATUS_REDACAO", "IN_ZERADA"])
    salva("dim_lingua", LINGUAS, ["TP_LINGUA", "NO_LINGUA"])

    salva("dim_faixa_etaria", FAIXAS_ETARIAS, ["TP_FAIXA_ETARIA", "NO_FAIXA_ETARIA", "NO_FAIXA_AGRUPADA"])
    salva("dim_sexo", SEXOS, ["TP_SEXO", "NO_SEXO"])
    salva("dim_cor_raca", CORES_RACAS, ["TP_COR_RACA", "NO_COR_RACA"])
    salva("dim_conclusao", CONCLUSAO, ["TP_ST_CONCLUSAO", "NO_CONCLUSAO"])
    salva("dim_renda", RENDAS, ["Q007", "NO_RENDA", "NO_RENDA_SM", "NU_ORDEM_SM"])
    salva("dim_tipo_escola", TIPOS_ESCOLA, ["Q023", "NO_TIPO_ESCOLA", "NO_TIPO_ESCOLA_GRUPO"])

    # Conferência: todo código que aparece nos dados precisa existir na dimensão
    print("\nConferindo códigos dos dados contra as dimensões ...")
    res = pd.read_parquet(
        PASTA_SAIDA / "resultados_2025.parquet",
        columns=["SG_UF_ESC", "SG_UF_PROVA", "TP_DEPENDENCIA_ADM_ESC",
                 "TP_LOCALIZACAO_ESC", "TP_STATUS_REDACAO", "TP_LINGUA"],
    )
    perfil = pd.read_parquet(PASTA_SAIDA / "perfil_participantes_2025.parquet")

    checagens = [
        (res, "SG_UF_ESC", [u[0] for u in UFS]),
        (res, "SG_UF_PROVA", [u[0] for u in UFS]),
        (res, "TP_DEPENDENCIA_ADM_ESC", [r[0] for r in REDES]),
        (res, "TP_LOCALIZACAO_ESC", [l[0] for l in LOCALIZACOES]),
        (res, "TP_STATUS_REDACAO", [s[0] for s in STATUS_REDACAO]),
        (res, "TP_LINGUA", [l[0] for l in LINGUAS]),
        (perfil, "SG_UF_PROVA", [u[0] for u in UFS]),
        (perfil, "TP_FAIXA_ETARIA", [f[0] for f in FAIXAS_ETARIAS]),
        (perfil, "TP_SEXO", [s[0] for s in SEXOS]),
        (perfil, "TP_COR_RACA", [c[0] for c in CORES_RACAS]),
        (perfil, "TP_ST_CONCLUSAO", [c[0] for c in CONCLUSAO]),
        (perfil, "Q007", [r[0] for r in RENDAS]),
        (perfil, "Q023", [t[0] for t in TIPOS_ESCOLA]),
    ]
    tudo_ok = True
    for tabela, coluna, codigos in checagens:
        valores = set(tabela[coluna].dropna().unique())
        faltando = sorted(str(v) for v in valores - set(codigos))
        vazios = int(tabela[coluna].isna().sum())
        situacao = "ok" if not faltando else f"FALTAM NA DIMENSÃO: {faltando}"
        tudo_ok &= not faltando
        print(f"  {coluna:<24} {situacao:<12} (linhas vazias: {vazios:,})".replace(",", "."))
    print("\nTudo certo." if tudo_ok else "\nHá códigos sem nome: me mande a saída.")
