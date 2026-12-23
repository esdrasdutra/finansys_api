from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import csv

pasta = Path(__file__).parent
arquivo_entrada = pasta / "relatorio_tesouraria_completo.csv"
arquivo_saida = pasta / "soma_por_congregacao.csv"

somas_mensais = defaultdict(Decimal)
totais_mensais = defaultdict(Decimal)
somas_gerais = defaultdict(Decimal)

with arquivo_entrada.open("r", newline="", encoding="utf-8-sig") as entrada:
    leitor = csv.DictReader(entrada, delimiter=";")

    for linha in leitor:
        mes = linha["Data"].strip()[:7]  # Ex.: 2026-06
        congregacao = linha["Congregação"].strip()
        valor = Decimal(linha["Valor"].strip().replace(",", "."))

        somas_mensais[(mes, congregacao)] += valor
        totais_mensais[mes] += valor
        somas_gerais[congregacao] += valor

total_geral = sum(somas_gerais.values(), Decimal("0"))

with arquivo_saida.open("w", newline="", encoding="utf-8-sig") as saida:
    escritor = csv.writer(saida, delimiter=";")
    escritor.writerow(["Mês", "Congregação", "Total"])

    # Soma mensal por congregação e subtotal de cada mês
    for mes in sorted(totais_mensais):
        congregacoes = sorted(
            congregacao
            for (mes_registro, congregacao) in somas_mensais
            if mes_registro == mes
        )

        for congregacao in congregacoes:
            total = f"{somas_mensais[(mes, congregacao)]:.2f}".replace(".", ",")
            escritor.writerow([mes, congregacao, total])

        subtotal = f"{totais_mensais[mes]:.2f}".replace(".", ",")
        escritor.writerow([mes, "TOTAL DO MÊS", subtotal])

    escritor.writerow(["", "", ""])

    # Soma geral por congregação e total geral
    for congregacao in sorted(somas_gerais):
        total = f"{somas_gerais[congregacao]:.2f}".replace(".", ",")
        escritor.writerow(["TOTAL GERAL", congregacao, total])

    escritor.writerow([
        "TOTAL GERAL",
        "TODAS AS CONGREGAÇÕES",
        f"{total_geral:.2f}".replace(".", ","),
    ])

print(f"Arquivo criado: {arquivo_saida}")