# feriados-pt

**Os feriados do seu concelho, no seu calendário.** Feriados nacionais, regionais (Açores e Madeira) e municipais dos **308 concelhos de Portugal**, com as pontes, em calendários `.ics` para subscrever no iPhone, Google Calendar ou Outlook.

👉 **Site:** https://edubar22.github.io/feriados-pt/ · [English](https://edubar22.github.io/feriados-pt/en/)

Escolha o concelho, carregue em *iPhone / Mac*, *Google Calendar* ou *Outlook* e pronto: os feriados dos próximos anos aparecem sozinhos, porque os calendários são atualizados todos os meses.

Cada concelho tem também uma página própria, fácil de partilhar, por exemplo [edubar22.github.io/feriados-pt/concelho/braga/](https://edubar22.github.io/feriados-pt/concelho/braga/), e há uma [lista dos 308 concelhos por distrito](https://edubar22.github.io/feriados-pt/concelhos/).

## Porquê?

Os calendários de feriados que vêm no telemóvel só trazem os nacionais. Os feriados municipais (São João no Porto, Santo António em Lisboa, Ascensão em dezenas de concelhos…) ficam de fora, e muitos mudam de data todos os anos porque dependem da Páscoa ou de um domingo de festa. Este projeto junta tudo num só sítio, aberto e corrigível por qualquer pessoa.

## Calendários

| Calendário | Link |
|---|---|
| Um concelho (nacionais + regionais + municipal) | `https://edubar22.github.io/feriados-pt/ics/<concelho>.ics` (ex.: [`porto.ics`](https://edubar22.github.io/feriados-pt/ics/porto.ics)) |
| Um concelho, com os dias de ponte | `https://edubar22.github.io/feriados-pt/ics/pontes/<concelho>.ics` |
| Um distrito (nacionais + todos os municipais do distrito) | `https://edubar22.github.io/feriados-pt/ics/distritos/<distrito>.ics` (ex.: [`braga.ics`](https://edubar22.github.io/feriados-pt/ics/distritos/braga.ics)) |
| Só nacionais | [`nacionais.ics`](https://edubar22.github.io/feriados-pt/ics/nacionais.ics) |
| Todos os feriados municipais do país | [`municipais.ics`](https://edubar22.github.io/feriados-pt/ics/municipais.ics) |

O Carnaval aparece marcado como *facultativo*: não é feriado obrigatório, mas costuma haver tolerância de ponto.

## API JSON

Ficheiros estáticos, sem chave e sem limites:

- [`/api/v1/concelhos.json`](https://edubar22.github.io/feriados-pt/api/v1/concelhos.json): lista dos 308 concelhos
- `/api/v1/concelhos/<id>.json`: feriados e pontes de um concelho, ano a ano
- [`/api/v1/nacionais.json`](https://edubar22.github.io/feriados-pt/api/v1/nacionais.json) e [`/api/v1/municipais.json`](https://edubar22.github.io/feriados-pt/api/v1/municipais.json)

## Em Python

Sem dependências (Python 3.10+):

```bash
pip install feriados-pt
feriados-pt porto                      # depois de instalado
```

Ou a partir do código:

```bash
python -m feriados_pt porto            # feriados deste ano no Porto, com pontes
python -m feriados_pt "Vila Real" 2027
python -m feriados_pt --build dist     # gera o site, a API e os .ics
```

```python
from feriados_pt import feriados, pontes
for f in feriados("braga", 2027):
    print(f.data, f.nome, f.ambito)
```

## Dados e fontes

- [`data/municipios.json`](data/municipios.json): um feriado por concelho, com regra de data
- [`data/nacionais.json`](data/nacionais.json): feriados nacionais e regionais

Os feriados municipais vêm da Wikipédia em português (artigo *Feriados em Portugal*), cruzados com a caixa de informação do artigo de cada concelho e, nos casos em que as duas não batiam certo, com os sites das câmaras. Os concelhos em que as fontes ainda não concordam têm o campo `verificar` e um aviso no site.

**Encontrou um erro?** [Abra um pedido de correção](../../issues/new?template=correcao.yml) com a fonte, ou veja o [CONTRIBUTING.md](CONTRIBUTING.md).

> Os feriados municipais não são obrigatórios para empresas privadas: dependem do contrato de trabalho ou da convenção coletiva.

## Licença

Código: [MIT](LICENSE). Dados: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), por derivarem da Wikipédia.

---

*English:* Public holidays for all 308 Portuguese municipalities (national, regional and municipal), as subscribable iCalendar feeds and a static JSON API. Zero-dependency Python.
