from pathlib import Path
import csv

pasta = Path(__file__).parent
arquivo_saida = pasta / "relatorio_tesouraria_completo.csv"
arquivos = sorted(
    arquivo for arquivo in pasta.glob("relatorio_tesouraria_*.csv")
    if arquivo != arquivo_saida
)

with arquivo_saida.open("w", newline="", encoding="utf-8-sig") as saida:
    escritor = csv.writer(saida, delimiter=";")
    cabecalho = None

    for arquivo in arquivos:
        with arquivo.open("r", newline="", encoding="utf-8-sig") as entrada:
            leitor = csv.reader(entrada, delimiter=";")
            cabecalho_arquivo = next(leitor, None)

            if cabecalho_arquivo is None:
                continue

            if cabecalho is None:
                cabecalho = cabecalho_arquivo
                escritor.writerow(cabecalho)
            elif cabecalho_arquivo != cabecalho:
                raise ValueError(f"Cabeçalho diferente em {arquivo.name}")

            for linha in leitor:
                if len(linha) > 4:
                    linha[4] = linha[4].replace(".", ",")
                escritor.writerow(linha)

print(f"Arquivo criado: {arquivo_saida}")