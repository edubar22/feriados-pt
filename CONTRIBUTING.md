# Como contribuir

Obrigado por ajudar a manter os feriados certos para toda a gente.

## Corrigir um feriado (sem programar)

Abra um [pedido de correção](../../issues/new?template=correcao.yml) com o concelho, a data certa e um link para a fonte (site da câmara, edital ou Diário da República).

## Corrigir diretamente

1. Edite a linha do concelho em [`data/municipios.json`](data/municipios.json).
2. Acrescente o campo `"fonte"` com o link da fonte oficial (site da câmara, edital ou Diário da República).
3. Se a data estava marcada com `verificar` e confirmou-a numa fonte oficial, apague o campo `verificar`.
4. Corra os testes: `python -m unittest discover -s tests`
5. Abra um pull request com o link da fonte.

### Formato das regras

| Tipo | Exemplo | Significado |
|---|---|---|
| `fixo` | `{"tipo": "fixo", "data": "06-24"}` | todos os anos a 24 de junho (`MM-DD`) |
| `pascoa` | `{"tipo": "pascoa", "dias": 39}` | dias a contar do domingo de Páscoa (39 = Quinta-feira da Ascensão, 1 = segunda-feira de Páscoa) |
| `semana` | `{"tipo": "semana", "mes": 7, "ordem": 2, "dia_semana": 7, "dias": 1}` | 2.º domingo de julho + 1 dia (segunda-feira). `dia_semana`: 1 = segunda … 7 = domingo. `ordem: -1` = o último do mês |

Um feriado que mudou num certo ano pode usar `"desde": 2025` ou `"ate": 2024` (em `data/nacionais.json`).

Só usa a biblioteca padrão do Python 3.10+, sem dependências.
