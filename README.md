# Painel do ENEM 2025 em Power BI

Painel com os microdados do ENEM 2025, do INEP: participação, notas por prova e por UF, redes de ensino, redação e perfil dos 4,8 milhões de inscritos. Os dados são preparados em Python e carregados no Power BI.

Com os dados de 2023, fiz também um modelo de Machine Learning: [enem-2023-ml](https://github.com/andrews-a-almeida/enem-2023-ml).

![Visão geral](docs/img/visao_geral.png)
![Escolas](docs/img/escolas.png)
![Redação e perfil](docs/img/redacao_perfil.png)

## Principais números

- 4.810.772 inscritos. A abstenção foi de 28,1% no 1º dia e 32,2% no 2º.
- Média geral de 531,7. 23,3% dos participantes tiveram média ≥ 600.
- Média geral dos concluintes por rede:

| Rede | Média geral | % com média ≥ 600 |
| --- | --- | --- |
| Privada | 610,5 | 57% |
| Federal | 583,5 | 44% |
| Municipal | 540,0 | 23% |
| Estadual | 497,1 | 11% |

- A diferença entre a rede privada e a pública é de 107 pontos. Escolas urbanas tiveram média 526,2, e as rurais, 483,3.
- Redação: média de 580,8 (618,7 sem as zeradas). Foram 211.859 redações zeradas (6,1%) e 10 notas 1000.

## Como funciona

```
PARTICIPANTES_2025.csv + RESULTADOS_2025.csv (INEP)
   │  python/prepara_2025.py     notas, presença, média geral e perfil agregado
   │  python/cria_dimensoes.py   tabelas de códigos do dicionário + conferência
   ▼
data/processed/  (Parquet e CSV)
   │  Power Query (parâmetro PastaDados)
   ▼
Power BI: modelo estrela + medidas DAX + 3 páginas
```

## Decisões

- **Perfil e notas separados:** desde 2024, o INEP publica os dois arquivos sem uma chave que ligue um ao outro (LGPD). Por isso o perfil (sexo, cor/raça, renda...) é analisado por contagem de inscritos, e as notas por rede, UF e localização da escola, que estão no arquivo de resultados.
- **Média geral:** é a média das 5 notas, calculada só para quem tem todas.
- **Redações zeradas:** conferi que são casos reais (redação em branco, fuga ao tema, cópia...). Por isso mostro a média com e sem as zeradas.
- **Conferência:** os totais foram comparados com os números divulgados pelo INEP.

## Como executar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

1. Baixar os microdados do ENEM 2025 no [site do INEP](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem) e descompactar em `microdados_enem_2025/`.
2. Na pasta do projeto, rodar:

```bash
python python/prepara_2025.py
python python/cria_dimensoes.py
```

3. Abrir `powerbi/enem_2025.pbix`, apontar o parâmetro `PastaDados` para `data/processed/` e atualizar.

## Ferramentas

- Python (pandas, pyarrow)
- Power BI: Power Query, modelo estrela, DAX, tema próprio (`powerbi/tema_enem.json`) e mapa de formas com TopoJSON (`data/geo/ufs_brasil.topojson`).
