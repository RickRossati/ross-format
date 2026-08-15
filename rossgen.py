#!/usr/bin/env python3
"""
rossgen 0.2, fabrica de dossies .ross

Le texto bruto e devolve um .ross valido: afirmacoes separadas, classe de
fonte atribuida, verificacao marcada. Roda local via ollama, na GPU.

O modelo que fabrica o dossie e exatamente o tipo de fonte fraca que o
formato existe pra expor, entao ele se declara dentro do proprio arquivo:
tudo que sai daqui nasce com verificacao pendente e com o nome do modelo
carimbado em coleta.por. A fabrica nao tem permissao de se elogiar.

uso:
    ./rossgen.py entrada.txt --sujeito "Master of Puppets" --tipo album
    ./rossgen.py entrada.txt --sujeito X --tipo pessoa --modelo deepseek-r1:14b
"""

import argparse
import json
import sys
import urllib.request

OLLAMA = "http://localhost:11434"

CLASSES = [
    "derivacao", "primaria", "judicial", "revisada_por_pares", "veiculo",
    "terciaria", "autodeclarada", "fa_site", "rede_social", "sem_fonte",
]

SCHEMA = {
    "type": "object",
    "properties": {
        "afirmacoes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "texto": {"type": "string"},
                    "classe_fonte": {"type": "string", "enum": CLASSES},
                    "verificacao": {"type": "string", "enum": ["ok", "pendente", "impossivel"]},
                    "fonte_ref": {"type": "string"},
                },
                "required": ["texto", "classe_fonte", "verificacao", "fonte_ref"],
            },
        }
    },
    "required": ["afirmacoes"],
}

INSTRUCAO = """Voce separa texto em afirmacoes verificaveis e classifica a fonte de cada uma.

REGRAS
1. Uma afirmacao por entrada. Frase com "e" virando dois fatos vira duas entradas.
2. Nunca invente fato que nao esteja no texto.
3. classe_fonte descreve em que a afirmacao se apoia SEGUNDO O TEXTO:
   derivacao          = argumento matematico ou logico que o leitor pode refazer sozinho
   primaria           = documento original, registro oficial, encarte, ata
   judicial           = decisao ou processo judicial
   revisada_por_pares = artigo publicado com revisao por pares
   veiculo            = materia de imprensa
   terciaria          = enciclopedia, compilacao, "e sabido que"
   autodeclarada      = fala de quem tem interesse no assunto
   fa_site            = comunidade de fas
   rede_social        = post de rede social
   sem_fonte          = o texto nao indica apoio nenhum
4. verificacao:
   ok         = o texto mostra que alguem foi na fonte e conferiu
   pendente   = repetido sem conferencia (padrao, use na duvida)
   impossivel = juizo de valor, gosto, previsao. Nao e fato.
5. fonte_ref: quem ou o que sustenta, em poucas palavras. Vazio nao, use "nao declarada".

Responda so o JSON."""


def ollama(rota, payload, timeout=600):
    req = urllib.request.Request(
        f"{OLLAMA}{rota}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def extrai(texto, modelo):
    r = ollama("/api/chat", {
        "model": modelo,
        "stream": False,
        "think": False,
        "format": SCHEMA,
        "options": {"temperature": 0, "num_ctx": 8192},
        "messages": [
            {"role": "system", "content": INSTRUCAO},
            {"role": "user", "content": texto},
        ],
    })
    return json.loads(r["message"]["content"])["afirmacoes"]


def embed(textos):
    r = ollama("/api/embed", {"model": "nomic-embed-text", "input": textos})
    return r["embeddings"]


def cosseno(a, b):
    num = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(x * x for x in b) ** 0.5
    return num / (na * nb) if na and nb else 0.0


def julga_par(a, b, modelo):
    """Embedding acha os candidatos, o modelo decide o que eles sao."""
    r = ollama("/api/chat", {
        "model": modelo,
        "stream": False,
        "think": False,
        "format": {
            "type": "object",
            "properties": {"relacao": {"type": "string", "enum": ["contradicao", "duplicata", "independente"]}},
            "required": ["relacao"],
        },
        "options": {"temperature": 0},
        "messages": [{"role": "user", "content":
            "Duas afirmacoes. Elas se contradizem, dizem a mesma coisa, ou sao independentes?\n"
            f"A: {a}\nB: {b}"}],
    })
    return json.loads(r["message"]["content"])["relacao"]


def marca_conflitos(afs, modelo, limiar):
    """Embedding estreita o campo, modelo julga. Sem isso seria O(n^2) de LLM."""
    if len(afs) < 2:
        return 0
    vets = embed([a["texto"] for a in afs])
    achados = 0
    for i in range(len(afs)):
        for j in range(i + 1, len(afs)):
            if cosseno(vets[i], vets[j]) < limiar:
                continue
            rel = julga_par(afs[i]["texto"], afs[j]["texto"], modelo)
            if rel != "contradicao":
                continue
            afs[i]["contestada"] = True
            afs[i].setdefault("contestacao", []).append({
                "texto": afs[j]["texto"],
                "classe_fonte": afs[j]["classe_fonte"],
                "por": afs[j].get("fontes", [{}])[0].get("ref", "nao declarada"),
                "verificacao": afs[j]["verificacao"],
            })
            achados += 1
    return achados


def main():
    p = argparse.ArgumentParser(description="fabrica dossies .ross a partir de texto")
    p.add_argument("entrada")
    p.add_argument("--sujeito", required=True)
    p.add_argument("--tipo", default="assunto")
    p.add_argument("--saida", default=None)
    p.add_argument("--modelo", default="qwen3:8b")
    p.add_argument("--limiar", type=float, default=0.75, help="similaridade minima pra checar conflito")
    a = p.parse_args()

    texto = open(a.entrada, encoding="utf-8").read()
    print(f"lendo {len(texto)} chars, modelo {a.modelo}", file=sys.stderr)

    brutas = extrai(texto, a.modelo)
    print(f"{len(brutas)} afirmacoes extraidas", file=sys.stderr)

    afs = []
    for n, b in enumerate(brutas, 1):
        classe = b["classe_fonte"] if b["classe_fonte"] in CLASSES else "sem_fonte"
        ref = b.get("fonte_ref") or "nao declarada"
        afs.append({
            "id": f"a{n:02d}",
            "texto": b["texto"].strip(),
            "classe_fonte": classe,
            "verificacao": b["verificacao"],
            "fontes": [] if classe == "sem_fonte" else [{"tipo": "citada no texto", "ref": ref, "url": None}],
        })

    n = marca_conflitos(afs, a.modelo, a.limiar)
    print(f"{n} contradicoes marcadas", file=sys.stderr)

    doc = {
        "formato": "ross/0.2",
        "sujeito": {"nome": a.sujeito, "tipo": a.tipo},
        "coleta": {
            "por": f"rossgen 0.2 / {a.modelo} local",
            "metodo": "extracao automatica de texto bruto, sem consulta a fonte original",
            "data": __import__("datetime").date.today().isoformat(),
            "aviso": "dossie fabricado por modelo de linguagem a partir de um texto. a classe de fonte foi inferida do que o texto alega, nao conferida na fonte. tudo aqui nasce pendente por construcao.",
        },
        "afirmacoes": afs,
        "assinaturas": [],
    }

    saida = a.saida or a.entrada.rsplit(".", 1)[0] + ".ross"
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    print(saida)


if __name__ == "__main__":
    sys.exit(main())
