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
