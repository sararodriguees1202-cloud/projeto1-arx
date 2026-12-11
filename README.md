# Projeto 1 – Anonimização de Datasets

Neste projeto analisa-se a anonimização de um dataset hospitalar com o ARX, avaliando o risco de reidentificação e a utilidade dos dados com diferentes combinações de modelos de privacidade. O cenário é o de uma consultoria a um Hospital que pretende partilhar os seus dados de tratamentos sem expor os doentes.

## Dataset

O ficheiro `dados/hospital_arx.csv` tem 5000 registos sintéticos, gerados por `dados/gerar_dataset.py`:

```
python3 dados/gerar_dataset.py
```

| Tipo de atributo | Colunas |
|---|---|
| Identificadores diretos | `nome`, `n_utente`, `nif` |
| Quase-identificadores | `idade`, `sexo`, `distrito`, `codigo_postal`, `data` |
| Sensível | `diagnostico` |
| Não sensíveis | `id_registo`, `especialidade`, `tipo_tratamento`, `custo_euros`, `valor_seguradora_euros` |

A classificação final dos atributos é justificada no relatório.

## Estrutura

```
dados/                 dataset e script de geração
arx/                   projetos do ARX
arx/hierarquias/       hierarquias de generalização exportadas do ARX
resultados/            datasets anonimizados e métricas exportadas
resultados/capturas/   capturas de ecrã do ARX para o relatório
relatorio/             relatório final
```

## ARX

No ARX, importar `dados/hospital_arx.csv` em File → Import data (separador vírgula, codificação UTF-8).


## Modelo de Codificação e Combinações 1 e 2 (Integrante 2)

### Objetivo de partilha e limites de referência
- **Objetivo analítico:** analisar custos, tipos de tratamento e diagnósticos por faixa etária e região (distrito) ao longo do tempo.
- **Limites adotados:** $k \ge 5$ (*Prosecutor* máx. $\le 20\%$), $\ell \ge 3$ em `diagnostico`, supressão máxima $\le 5\%$, risco médio/*Marketer* $\le 10\%$ e perda de utilidade (*Loss*) $\le 45\%$.
- **Configuração base no ARX:** medida `Loss` (*Geometric mean*), *Coding model* em `0.5` (equilíbrio) e *Attribute weights* (`idade=0.8`, `distrito=0.8`, `data=0.7`, `sexo=0.5`, `codigo_postal=0.1`).

### Projetos ARX e Hierarquias (`arx/`)
- **`arx/hospital_base.deid`** — **projeto base pronto para o Integrante 3**: já inclui `dados/hospital_arx.csv`, tipos de dados (`Date/Time` `yyyy-MM-dd` em `data`), classificação dos 14 atributos, as 5 hierarquias de generalização, pesos e *coding model*. Para a **Combinação 3** ($k$-anonimato + $t$-closeness + $\delta$-presence), basta abrir este ficheiro no ARX e fazer *File → Save project as...*.
- `arx/comb1_k_anonimato.deid` — análise independente da **Combinação 1** ($k$-anonimato, referência `C1-Ref`: $k=5$, supressão $5\%$).
- `arx/comb2_k_l_diversidade.deid` — análise independente da **Combinação 2** ($k$-anonimato + *Distinct* $\ell$-diversidade em `diagnostico`, referência `C2-Ref`: $k=5, \ell=3$, supressão $5\%$).
- `arx/hierarquias/` — hierarquias exportadas em CSV para os 5 QIDs (`hierarchy_idade.csv`, `hierarchy_sexo.csv`, `hierarchy_distrito.csv`, `hierarchy_codigo_postal.csv`, `hierarchy_data.csv`).

### Datasets Anonimizados e Métricas (`resultados/`)
- `resultados/comb1_k5_sup5.csv` — dataset anonimizado da melhor configuração da Combinação 1 (`C1-Ref`, transformação `[3, 0, 1, 8, 2]`, 1,14% supressão, *Loss* 15,18%, *Prosecutor* 20%, *Marketer* 2,79%).
- `resultados/comb2_k5_l3_sup5.csv` — dataset anonimizado da configuração recomendada da Combinação 2 (`C2-Ref`, transformação `[3, 0, 1, 8, 2]`, 1,14% supressão, *Loss* 15,17%, *Prosecutor* 20%, *Marketer* 2,79%, com proteção $\ell=3$ em `diagnostico`).
- `resultados/metricas_comb1_comb2.csv` — tabela consolidada dos **14 ensaios** de exploração de parâmetros (variações de $k \in \{3, 5, 10\}$, $\ell \in \{2, 3, 4\}$, supressão $\{0\%, 5\%, 10\%\}$ e pesos objetivo vs. iguais a `0.5`), pronta para comparação e gráficos do Integrante 3.

### Capturas de Ecrã (`resultados/capturas/`)
- Configuração do modelo: `attribute weights.png`, `coding model.png`.
- Hierarquias de generalização: `hierarquia_idade.png`, `hierarquia_sexo.png`, `hierarquia_distrito.png`, `hierarquia_codigo_postal.png`, `hierarquia_data.png`.
- Resultados das Combinações 1 e 2 (`C1-Ref` e `C2-Ref`): `comb1_explore_results.png`, `comb1_analyze_utility.png`, `comb1_analyze_risk.png`, `comb2_explore_results.png`, `comb2_analyze_utility.png`, `comb2_analyze_risk.png`.