# .ross spec v0.1

A `.ross` file is UTF-8 JSON. Readable in any text editor on purpose: a format nobody can inspect by hand does not get adopted, and a format about transparency that is opaque to its own reader is a contradiction.

Field names are Portuguese in v0.1. See open problem 4 in the README.

## Top level

```json
{
  "formato": "ross/0.1",
  "sujeito": { },
  "coleta": { },
  "afirmacoes": [ ],
  "assinaturas": [ ]
}
```

| field | required | meaning |
|---|---|---|
| `formato` | yes | must begin with `ross/`. Readers reject anything else. |
| `sujeito` | yes | the single entity the dossier is about |
| `coleta` | yes | who compiled this file and how |
| `afirmacoes` | yes | the claims |
| `assinaturas` | no | cryptographic signatures over the file. Empty in v0.1. |

## `sujeito`

One dossier, one subject. A file about two subjects is two files.

```json
{ "nome": "Master of Puppets", "tipo": "album", "artista": "Metallica", "ano": 1986 }
```

`nome` and `tipo` are required. Everything else is free form and depends on `tipo`.

## `coleta`

Provenance of the file itself, not of its claims. This is what makes a `.ross` file accountable for its own existence.

```json
{
  "por": "claude-opus-5",
  "metodo": "memoria do modelo, sem consulta a fonte",
  "data": "2026-08-14",
  "aviso": "free text shown inside the card"
}
```

`aviso` is printed inside the warning card. A compiler that knows its own work is weak is expected to say so here.

## `afirmacoes[]`

```json
{
  "id": "a05",
  "texto": "the claim, stated plainly",
  "classe_fonte": "autodeclarada",
  "verificacao": "pendente",
  "contestada": true,
  "fontes": [ { "tipo": "declaracao", "ref": "...", "url": null } ],
  "contestacao": [ { "texto": "...", "classe_fonte": "judicial", "por": "...", "verificacao": "pendente" } ],
  "nota": "compiler commentary, never shown by default"
}
```

| field | required | meaning |
|---|---|---|
| `id` | yes | unique within the file |
| `texto` | yes | one claim. Two claims joined by "and" is two entries. |
| `classe_fonte` | yes | one of the classes below |
| `verificacao` | yes | `ok`, `pendente`, or `impossivel` |
| `fontes` | yes | may be empty, but then `classe_fonte` must be `sem_fonte` |
| `contestada` | no | true if another sourced position exists |
| `contestacao` | no | the competing positions, each with its own class |
| `nota` | no | compiler commentary, shown only with `--tudo` |

### Source classes

```
derivacao            an argument the reader can redo and check without trusting anyone
primaria             primary document
judicial             court record
revisada_por_pares   peer reviewed work
veiculo              press outlet
terciaria            encyclopedia or compilation
autodeclarada        statement by an interested party
fa_site              fan site or community
rede_social          social media post
sem_fonte            no source declared
```

The list is closed in v0.1. Unknown classes must be treated as `sem_fonte` by a reader, never silently trusted.

### `verificacao`

| value | meaning |
|---|---|
| `ok` | the compiler went to the source and confirmed the claim |
| `pendente` | the claim was copied from somewhere without checking the source |
| `impossivel` | the claim cannot be verified by nature (value judgements, predictions) |

### On `derivacao`, added in v0.2

The strongest class is not the most authoritative one, it is the one that needs no authority at all. A derivation carries its own verification method: anyone with a pencil can redo it and find out for themselves whether it holds, and who wrote it stops mattering entirely.

This class was added after a handwritten physics derivation turned out to fit none of the v0.1 classes. It was a primary document as an artefact and an interested party's statement as authority, and neither described what it actually was.

This is the field that makes the format honest. A dossier full of `pendente` scores badly no matter how respectable its source classes look, because "the encyclopedia says so and I did not check" is a weak position and the format says so out loud.

## Reading profiles

Weights do not live in the file. A reader supplies a profile mapping each class to a weight in `[0, 1]`.

Score for one claim:

```
score = peso(classe_fonte)
      * penalidade(verificacao)        # ok 1.0, pendente 0.45, impossivel 0.0
      * (0.5 if contestada else 1.0)
```

File score is the mean of claim scores. Verdict bands used by the reference reader:

| score | verdict |
|---|---|
| >= 0.75 | SUSTENTACAO FORTE |
| >= 0.45 | SUSTENTACAO MISTA |
| >= 0.20 | SUSTENTACAO FRACA |
| < 0.20 | SUSTENTACAO MINIMA |

The bands and the arithmetic are reader policy, not file policy. Two readers may legitimately disagree about the same file, and that is the design working rather than failing.

## What v0.1 deliberately does not have

- Signatures. The `assinaturas` array exists and is empty.
- Content addressing and revision history.
- Any network behaviour whatsoever. A reader must never fetch anything to render a card.
- Any notion of a claim being true.
