"""Análise inicial do dataset (Integrante 1): distribuição dos atributos,
distinção/separação dos quase-identificadores e risco de reidentificação."""
import collections, csv, itertools, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AZUL, TEXTO, TEXTO2, GRELHA = "#257de0", "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXTO,
                     "axes.labelcolor": TEXTO2, "xtick.color": TEXTO2, "ytick.color": TEXTO2,
                     "axes.edgecolor": GRELHA, "axes.spines.top": False, "axes.spines.right": False})
OUT = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open("dados/hospital_arx.csv", encoding="utf-8")))
N = len(R)


def barras(rotulos, valores, titulo, ficheiro, horizontal=False, xlabel=None):
    fig, ax = plt.subplots(figsize=(7, 3.6 if not horizontal else 0.28 * len(rotulos) + 1.2), dpi=150)
    if horizontal:
        ax.barh(rotulos[::-1], valores[::-1], color=AZUL, height=0.7)
        ax.xaxis.grid(True, color=GRELHA, lw=0.8); ax.set_axisbelow(True)
        ax.set_xlabel("Nº de registos")
    else:
        ax.bar(rotulos, valores, color=AZUL, width=0.7)
        ax.yaxis.grid(True, color=GRELHA, lw=0.8); ax.set_axisbelow(True)
        ax.set_ylabel("Nº de registos")
        if xlabel: ax.set_xlabel(xlabel)
        plt.setp(ax.get_xticklabels(), rotation=30 if len(rotulos) > 6 else 0, ha="right" if len(rotulos) > 6 else "center")
    ax.set_title(titulo, loc="left", fontsize=11, color=TEXTO)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, ficheiro)); plt.close(fig)


def contagem(col, ordem=None):
    c = collections.Counter(r[col] for r in R)
    ks = ordem or [k for k, _ in c.most_common()]
    return ks, [c[k] for k in ks]


# Idade em classes de 5 anos
idades = [int(r["idade"]) for r in R]
classes = [f"{a}-{a+4}" for a in range(0, 100, 5)]
cont = [sum(1 for x in idades if a <= x <= a + 4) for a in range(0, 100, 5)]
barras(classes, cont, "Distribuição da idade (classes de 5 anos)", "fig_idade.png", xlabel="Idade")
barras(*contagem("sexo", ["F", "M"]), "Distribuição do sexo", "fig_sexo.png")
barras(*contagem("distrito"), "Distribuição do distrito de residência", "fig_distrito.png")
barras(*contagem("tipo_tratamento"), "Distribuição do tipo de tratamento", "fig_tipo_tratamento.png")
ks, vs = contagem("diagnostico")
barras(ks[:15], vs[:15], "Diagnósticos mais frequentes (15 de %d)" % len(ks), "fig_diagnostico.png", horizontal=True)
meses = sorted({r["data"][:7] for r in R})
barras(meses, [sum(1 for r in R if r["data"].startswith(m)) for m in meses], "Distribuição da data do tratamento (por mês)", "fig_data.png", xlabel="Mês")
custos = [int(r["custo_euros"]) for r in R]
lim = [0, 250, 500, 1000, 2000, 5000, 10001]
rot = ["<250", "250-499", "500-999", "1000-1999", "2000-4999", "≥5000"]
barras(rot, [sum(1 for c in custos if lim[i] <= c < lim[i + 1]) for i in range(6)], "Distribuição do custo do tratamento (€)", "fig_custo.png", xlabel="Custo (€)")


# Distinção e separação (fórmulas das aulas: distinção = nº valores distintos / N;
# separação = pares de registos separados / total de pares)
def dist_sep(cols):
    c = collections.Counter(tuple(r[x] for x in cols) for r in R)
    pares = N * (N - 1) / 2
    return len(c) / N, 1 - sum(f * (f - 1) / 2 for f in c.values()) / pares, c


qids = ["idade", "sexo", "distrito", "codigo_postal", "data"]
with open(os.path.join(OUT, "distincao_separacao.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["atributos", "distincao", "separacao"])
    for k in range(1, len(qids) + 1):
        for cols in itertools.combinations(qids, k):
            d, s, _ = dist_sep(cols)
            w.writerow(["+".join(cols), round(d, 4), round(s, 4)])
    for col in ["nome", "n_utente", "nif", "diagnostico", "especialidade", "tipo_tratamento", "custo_euros"]:
        d, s, _ = dist_sep([col]); w.writerow([col, round(d, 4), round(s, 4)])

# Risco de reidentificação na base original (fórmulas das aulas)
with open(os.path.join(OUT, "risco_original.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["quase_identificadores", "classes_equivalencia", "registos_unicos", "pct_unicos",
                "prosecutor_max", "prosecutor_medio_marketer", "menor_classe"])
    for cols in [qids, ["idade", "sexo", "codigo_postal"], ["idade", "sexo", "distrito"], ["idade", "sexo", "distrito", "data"]]:
        _, _, c = dist_sep(cols)
        unicos = sum(1 for v in c.values() if v == 1)
        w.writerow(["+".join(cols), len(c), unicos, round(100 * unicos / N, 1),
                    round(1 / min(c.values()), 4), round(len(c) / N, 4), min(c.values())])

# Estatísticas descritivas
import statistics as st
with open(os.path.join(OUT, "estatisticas.txt"), "w", encoding="utf-8") as f:
    f.write(f"Registos: {N}\n")
    f.write(f"Idade: min {min(idades)}, média {st.mean(idades):.1f}, mediana {st.median(idades)}, max {max(idades)}\n")
    f.write(f"Custo (€): min {min(custos)}, média {st.mean(custos):.1f}, mediana {st.median(custos)}, max {max(custos)}\n")
    for col in ["sexo", "distrito", "tipo_tratamento", "especialidade", "diagnostico"]:
        c = collections.Counter(r[col] for r in R)
        f.write(f"{col}: {len(c)} valores distintos; " + ", ".join(f"{k} {v}" for k, v in c.most_common(6)) + "\n")
    f.write(f"Códigos postais distintos: {len({r['codigo_postal'] for r in R})}\n")
    f.write(f"Datas distintas: {len({r['data'] for r in R})}\n")
print("ok")
