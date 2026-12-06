"""Dataset sintético hospitalar (Projeto 1 – Anonimização com o ARX).

Simula a base de dados interna de um Hospital (Coimbra), com dados pessoais,
demográficos e clínicos. Todos os dados são 100% sintéticos.

Os custos e as colunas base são gerados com a mesma semente do dataset do Projeto 3,
por isso os registos coincidem com os primeiros registos desse dataset. As colunas
demográficas e clínicas usam um gerador aleatório separado.

Uso:  python3 dados/gerar_dataset.py [n_registos]     (por omissão 5000)
Gera: dados/hospital_arx.csv
"""
import csv
import random
import sys
from datetime import date, timedelta

# --------------------------------------------------------------------------
# Colunas originais (iguais à versão anterior)
# (tipo_tratamento, especialidades, peso, custo_min, custo_max, cob_min, cob_max)
CATEGORIAS = [
    ("Consulta", ["Medicina Geral", "Pediatria", "Dermatologia", "Oftalmologia"], 0.35, 35, 250, 0.50, 0.80),
    ("Exame Diagnostico", ["Radiologia", "Cardiologia", "Neurologia", "Analises Clinicas"], 0.25, 60, 950, 0.60, 0.85),
    ("Urgencia", ["Urgencia Geral", "Urgencia Pediatrica", "Ortopedia"], 0.20, 120, 1800, 0.65, 0.90),
    ("Internamento", ["Medicina Interna", "Cardiologia", "Pneumologia", "Ortopedia"], 0.12, 900, 5500, 0.70, 0.90),
    ("Cirurgia", ["Cirurgia Geral", "Ortopedia", "Oncologia", "Neurocirurgia"], 0.08, 2200, 10000, 0.75, 0.95),
]
DATA_INICIO = date(2025, 1, 1)
DIAS_ANO = 365

# --------------------------------------------------------------------------
# Colunas novas
PRIMEIROS_F = ["Maria", "Ana", "Joana", "Sofia", "Beatriz", "Ines", "Mariana", "Rita", "Catarina", "Sara",
               "Marta", "Carolina", "Patricia", "Teresa", "Helena", "Isabel", "Fernanda", "Lucia", "Rosa", "Clara"]
PRIMEIROS_M = ["Joao", "Jose", "Antonio", "Manuel", "Francisco", "Pedro", "Rui", "Miguel", "Tiago", "Diogo",
               "Carlos", "Paulo", "Luis", "Nuno", "Ricardo", "Andre", "Bruno", "Jorge", "Rafael", "Duarte"]
APELIDOS = ["Silva", "Santos", "Ferreira", "Pereira", "Oliveira", "Costa", "Rodrigues", "Martins", "Jesus",
            "Sousa", "Fernandes", "Goncalves", "Gomes", "Lopes", "Marques", "Alves", "Almeida", "Ribeiro",
            "Pinto", "Carvalho", "Teixeira", "Moreira", "Correia", "Mendes", "Nunes", "Soares", "Vieira"]

# Hospital em Coimbra: a maioria dos doentes vem da Região Centro.
# distrito -> (peso, códigos postais de 4 dígitos usados como base)
DISTRITOS = {
    "Coimbra":        (0.38, ["3000", "3020", "3030", "3040", "3060", "3080", "3150", "3200", "3220", "3300"]),
    "Leiria":         (0.12, ["2400", "2410", "2430", "2450", "2500", "3100"]),
    "Aveiro":         (0.12, ["3800", "3810", "3830", "3880", "3720", "3750"]),
    "Viseu":          (0.10, ["3500", "3510", "3430", "3440", "3460", "3600"]),
    "Guarda":         (0.06, ["6300", "6270", "6290", "6250"]),
    "Castelo Branco": (0.06, ["6000", "6200", "6060", "6230"]),
    "Santarem":       (0.04, ["2000", "2300", "2350", "2380"]),
    "Lisboa":         (0.05, ["1000", "1100", "1600", "2600", "2700"]),
    "Porto":          (0.04, ["4000", "4100", "4200", "4400", "4450"]),
    "Outro":          (0.03, ["5000", "7000", "8000", "9000"]),
}

# Diagnóstico principal (atributo sensível), dependente da especialidade
DIAGNOSTICOS = {
    "Medicina Geral": ["Hipertensao", "Diabetes tipo 2", "Infecao respiratoria", "Lombalgia", "Ansiedade"],
    "Pediatria": ["Otite", "Bronquiolite", "Gastroenterite", "Asma", "Rotina"],
    "Dermatologia": ["Dermatite", "Psoriase", "Acne", "Melanoma", "Nevo"],
    "Oftalmologia": ["Cataratas", "Glaucoma", "Conjuntivite", "Retinopatia diabetica"],
    "Radiologia": ["Fratura", "Pneumonia", "Nodulo pulmonar", "Sem alteracoes"],
    "Cardiologia": ["Insuficiencia cardiaca", "Arritmia", "Enfarte do miocardio", "Hipertensao"],
    "Neurologia": ["AVC", "Epilepsia", "Enxaqueca", "Doenca de Parkinson", "Demencia"],
    "Analises Clinicas": ["Diabetes tipo 2", "Anemia", "Dislipidemia", "Hepatite C", "VIH"],
    "Urgencia Geral": ["Dor toracica", "Traumatismo", "Infecao urinaria", "Intoxicacao", "Dor abdominal"],
    "Urgencia Pediatrica": ["Febre", "Traumatismo", "Gastroenterite", "Bronquiolite"],
    "Ortopedia": ["Fratura", "Artrose", "Rotura de ligamentos", "Hernia discal"],
    "Medicina Interna": ["Pneumonia", "Insuficiencia renal", "Sepsis", "DPOC"],
    "Pneumologia": ["DPOC", "Pneumonia", "Cancro do pulmao", "Asma"],
    "Cirurgia Geral": ["Apendicite", "Colecistite", "Hernia inguinal", "Cancro do colon"],
    "Oncologia": ["Cancro da mama", "Cancro do pulmao", "Cancro da prostata", "Linfoma", "Cancro do colon"],
    "Neurocirurgia": ["Tumor cerebral", "Hernia discal", "Hemorragia cerebral", "Aneurisma"],
}
PEDIATRICAS = {"Pediatria", "Urgencia Pediatrica"}
SO_MULHERES = {"Cancro da mama"}       # simplificação
SO_HOMENS = {"Cancro da prostata"}


def idade_para(especialidade, tipo, rng):
    if especialidade in PEDIATRICAS:
        return rng.randint(0, 17)
    # adultos: internamentos e cirurgias tendem a ser em pessoas mais velhas
    # (sorteia de novo fora de 18..99, em vez de cortar, para não acumular idades nos limites)
    media = 62 if tipo in ("Internamento", "Cirurgia") else 50
    while True:
        idade = int(rng.gauss(media, 17))
        if 18 <= idade <= 99:
            return idade


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    random.seed(2026)              # sequência original (custos iguais à versão anterior)
    rng = random.Random(2027)      # sequência separada para as colunas novas
    pesos = [c[2] for c in CATEGORIAS]
    nomes_d = list(DISTRITOS)
    pesos_d = [DISTRITOS[d][0] for d in nomes_d]

    linhas, nifs = [], set()
    for i in range(1, n + 1):
        # ---- colunas originais (mesma ordem de chamadas que a versão anterior)
        tipo, esps, _, c_min, c_max, cob_min, cob_max = random.choices(CATEGORIAS, weights=pesos, k=1)[0]
        especialidade = random.choice(esps)
        data_proc = (DATA_INICIO + timedelta(days=random.randint(0, DIAS_ANO - 1))).isoformat()
        n_utente = random.randint(100000000, 999999999)
        nif = random.randint(200000000, 299999999)
        moda = c_min + 0.25 * (c_max - c_min)
        custo = min(10000, max(1, int(round(random.triangular(c_min, c_max, moda)))))
        taxa_cob = random.uniform(cob_min, cob_max)
        valor_seguradora = min(custo, max(1, int(round(custo * taxa_cob))))

        # ---- colunas novas (gerador separado)
        while nif in nifs:                       # garante NIF único
            nif = rng.randint(200000000, 299999999)
        nifs.add(nif)
        diagnostico = rng.choice(DIAGNOSTICOS[especialidade])
        if diagnostico in SO_MULHERES:
            sexo = "F"
        elif diagnostico in SO_HOMENS:
            sexo = "M"
        else:
            sexo = "F" if rng.random() < 0.52 else "M"
        nome = (rng.choice(PRIMEIROS_F if sexo == "F" else PRIMEIROS_M) + " "
                + rng.choice(APELIDOS) + " " + rng.choice(APELIDOS))
        idade = idade_para(especialidade, tipo, rng)
        distrito = rng.choices(nomes_d, weights=pesos_d, k=1)[0]
        cp = rng.choice(DISTRITOS[distrito][1])
        codigo_postal = f"{cp[:3]}{rng.randint(0, 9)}-{rng.randint(0, 999):03d}"

        linhas.append([i, nome, n_utente, nif, idade, sexo, distrito, codigo_postal, data_proc,
                       especialidade, tipo, diagnostico, custo, valor_seguradora])

    cabecalho = ["id_registo", "nome", "n_utente", "nif", "idade", "sexo", "distrito", "codigo_postal",
                 "data", "especialidade", "tipo_tratamento", "diagnostico",
                 "custo_euros", "valor_seguradora_euros"]
    with open("dados/hospital_arx.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cabecalho)
        w.writerows(linhas)
    print(f"dados/hospital_arx.csv: {len(linhas)} registos")


if __name__ == "__main__":
    main()
