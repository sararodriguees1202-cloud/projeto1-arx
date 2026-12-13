"""Verificação do objetivo analítico (Secção 6.1).

Compara o dataset original com o dataset anonimizado da configuração recomendada
(C2-Ref) nas análises que o Hospital pretende fazer: custos por faixa etária, por
região, por trimestre, por diagnóstico e por tipo de tratamento.

Para poder comparar, os valores originais são agrupados com as mesmas hierarquias
e os mesmos níveis usados pelo ARX na transformação (3, 0, 1, 8, 2):
idade nível 3 (20 anos), distrito nível 1 (sub-região), data nível 2 (trimestre).
Os registos suprimidos pelo ARX (quase-identificadores com '*') não podem ser
atribuídos a nenhum grupo e são contados à parte.

Uso (na raiz do repositório):
    python3 resultados/verificacao_objetivo/verificacao_objetivo.py
"""
import csv
import os
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ORIGINAL = "dados/hospital_arx.csv"
ANONIMIZADO = "resultados/comb2_k5_l3_sup5.csv"
HIER = "arx/hierarquias/hierarchy_{}.csv"
NIVEIS = {"idade": 3, "distrito": 1, "data": 2}      # transformação (3, 0, 1, 8, 2)
OUT = os.path.dirname(os.path.abspath(__file__))


def ler_csv(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ler_hierarquia(atributo):
    """Lê uma hierarquia exportada do ARX: valor original -> lista de níveis."""
    with open(HIER.format(atributo), encoding="utf-8", newline="") as f:
        texto = f.read()
    sep = ";" if ";" in texto.splitlines()[0] else ","
    linhas = [l for l in csv.reader(texto.splitlines(), delimiter=sep) if l]
    return {l[0].strip(): [v.strip() for v in l] for l in linhas}


def generalizar(registos, hierarquias):
    """Aplica aos dados originais os mesmos níveis de generalização do ARX."""
    for r in registos:
        for atr, nivel in NIVEIS.items():
            r[atr + "_g"] = hierarquias[atr][r[atr]][nivel]
    return registos


def por_grupo(registos, chave):
    grupos = {}
    for r in registos:
        grupos.setdefault(r[chave], []).append(int(r["custo_euros"]))
    return grupos


def comparar(orig, anon, chave_orig, chave_anon, nome):
    g_o, g_a = por_grupo(orig, chave_orig), por_grupo(anon, chave_anon)
    linhas = []
    for grupo in sorted(set(g_o) | set(g_a)):
        co, ca = g_o.get(grupo, []), g_a.get(grupo, [])
        mo = st.mean(co) if co else None
        ma = st.mean(ca) if ca else None
        dif = (ma - mo) / mo * 100 if mo and ma else None
        linhas.append([grupo, len(co), round(mo, 2) if mo else "", len(ca),
                       round(ma, 2) if ma else "", round(dif, 2) if dif is not None else ""])
    with open(os.path.join(OUT, f"comparacao_{nome}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([nome, "n_original", "custo_medio_original", "n_anonimizado",
                    "custo_medio_anonimizado", "diferenca_pct"])
        w.writerows(linhas)
    print(f"\n--- Custo médio por {nome} ---")
    print(f"{'grupo':28s} {'n_orig':>7s} {'média_orig':>11s} {'n_anon':>7s} {'média_anon':>11s} {'dif_%':>7s}")
    for l in linhas:
        print(f"{str(l[0])[:28]:28s} {l[1]:>7} {str(l[2]):>11s} {l[3]:>7} {str(l[4]):>11s} {str(l[5]):>7s}")
    difs = [abs(l[5]) for l in linhas if l[5] != ""]
    if difs:
        print(f"Diferença máxima: {max(difs):.2f}%   Diferença média: {st.mean(difs):.2f}%")
    return linhas


def grafico(tabelas):
    """Custo médio original vs. anonimizado, por faixa etária, região e trimestre."""
    CINZA, AZUL, TEXTO, GRELHA = "#9a9a9a", "#257de0", "#191919", "#e7e7e7"
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": GRELHA, "text.color": TEXTO})
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.6), dpi=170)
    for ax, (titulo, linhas) in zip(axs, tabelas):
        linhas = [l for l in linhas if l[2] != "" and l[4] != ""]
        x = range(len(linhas))
        ax.bar([i - 0.2 for i in x], [l[2] for l in linhas], width=0.38, color=CINZA, label="Original")
        ax.bar([i + 0.2 for i in x], [l[4] for l in linhas], width=0.38, color=AZUL, label="Anonimizado (C2-Ref)")
        ax.set_xticks(list(x)); ax.set_xticklabels([str(l[0]) for l in linhas], rotation=30, ha="right")
        ax.yaxis.grid(True, color=GRELHA, lw=0.7); ax.set_axisbelow(True)
        ax.set_title(titulo, loc="left", fontsize=9); ax.set_ylabel("Custo médio (€)")
    axs[0].legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_verificacao_objetivo.png"))


def main():
    hier = {a: ler_hierarquia(a) for a in NIVEIS}
    orig = generalizar(ler_csv(ORIGINAL), hier)
    anon = ler_csv(ANONIMIZADO)
    suprimidos = [r for r in anon if r["idade"].strip() == "*"]
    usaveis = [r for r in anon if r["idade"].strip() != "*"]

    custos_o = [int(r["custo_euros"]) for r in orig]
    custos_a = [int(r["custo_euros"]) for r in anon]
    custos_u = [int(r["custo_euros"]) for r in usaveis]
    print("=== Visão geral ===")
    print(f"Registos: original {len(orig)} | anonimizado {len(anon)} | "
          f"suprimidos {len(suprimidos)} ({len(suprimidos) / len(anon) * 100:.2f}%)")
    print(f"Custo total: original {sum(custos_o)} € | anonimizado (todos) {sum(custos_a)} € | "
          f"só registos não suprimidos {sum(custos_u)} €")
    print(f"Custo médio: original {st.mean(custos_o):.2f} € | não suprimidos {st.mean(custos_u):.2f} € "
          f"({(st.mean(custos_u) - st.mean(custos_o)) / st.mean(custos_o) * 100:+.2f}%)")

    t_idade = comparar(orig, usaveis, "idade_g", "idade", "faixa_etaria")
    t_regiao = comparar(orig, usaveis, "distrito_g", "distrito", "regiao")
    t_trim = comparar(orig, usaveis, "data_g", "data", "trimestre")
    comparar(orig, usaveis, "tipo_tratamento", "tipo_tratamento", "tipo_tratamento")
    comparar(orig, usaveis, "diagnostico", "diagnostico", "diagnostico")
    grafico([("Faixa etária", t_idade), ("Região", t_regiao), ("Trimestre", t_trim)])
    print(f"\nResultados gravados em {OUT}")


if __name__ == "__main__":
    main()
