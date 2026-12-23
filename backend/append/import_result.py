import csv
import sqlite3
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

pasta = Path(__file__).parent
banco = pasta.parent / "fs.sqlite3"
arquivo_saida = pasta / "soma_entradas_2025_2026.csv"

somas_mensais = defaultdict(Decimal)
totais_mensais = defaultdict(Decimal)
somas_gerais = defaultdict(Decimal)

conexao = sqlite3.connect(f"file:{banco.as_posix()}?mode=ro", uri=True)

try:
    linhas = conexao.execute("""
        SELECT data_lan, cong, valor
        FROM lancamento
        WHERE entrada != '-'
          AND data_lan >= '2025-01-01'
          AND data_lan < '2027-01-01'
        ORDER BY data_lan, cong
    """).fetchall()
finally:
    conexao.close()

for data, congregacao, valor in linhas:
    mes = str(data)[:7]
    congregacao = (congregacao or "").strip()
    valor_decimal = Decimal(str(valor).strip().replace(",", "."))

    somas_mensais[(mes, congregacao)] += valor_decimal
    totais_mensais[mes] += valor_decimal
    somas_gerais[congregacao] += valor_decimal

total_geral = sum(somas_gerais.values(), Decimal("0"))

def formato_valor(valor):
    return f"{valor:.2f}".replace(".", ",")

with arquivo_saida.open("w", newline="", encoding="utf-8-sig") as saida:
    escritor = csv.writer(saida, delimiter=";")
    escritor.writerow(["Mês", "Congregação", "Total"])

    for mes in sorted(totais_mensais):
        congregacoes = sorted(
            congregacao
            for mes_registro, congregacao in somas_mensais
            if mes_registro == mes
        )

        for congregacao in congregacoes:
            escritor.writerow([
                mes,
                congregacao,
                formato_valor(somas_mensais[(mes, congregacao)]),
            ])

        escritor.writerow([
            mes,
            "TOTAL DO MÊS",
            formato_valor(totais_mensais[mes]),
        ])

    escritor.writerow(["", "", ""])

    for congregacao in sorted(somas_gerais):
        escritor.writerow([
            "TOTAL GERAL",
            congregacao,
            formato_valor(somas_gerais[congregacao]),
        ])

    escritor.writerow([
        "TOTAL GERAL",
        "TODAS AS CONGREGAÇÕES",
        formato_valor(total_geral),
    ])

print(f"Arquivo criado: {arquivo_saida}")