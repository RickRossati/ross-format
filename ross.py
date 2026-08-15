#!/usr/bin/env python3
"""
ross 0.1, leitor de dossie .ross

O arquivo .ross nao diz o que e verdade. Ele declara, por afirmacao,
de que classe e a fonte. Quem abre escolhe um perfil de leitura, e o
perfil e que aplica peso. Mesmo arquivo, leitores diferentes, cartoes
diferentes.

uso:
    ./ross.py masterofpuppets.ross
    ./ross.py masterofpuppets.ross --perfil fa
    ./ross.py masterofpuppets.ross --perfil pesquisador --tudo
"""

import argparse
import json
import sys

CLASSES = {
    "derivacao": "derivacao reproduzivel pelo leitor",
    "primaria": "documento primario",
    "judicial": "registro judicial",
    "revisada_por_pares": "publicacao revisada por pares",
    "veiculo": "veiculo de imprensa",
    "terciaria": "enciclopedia ou compilacao",
    "autodeclarada": "declaracao de parte interessada",
    "fa_site": "fa-site ou comunidade",
    "rede_social": "post de rede social",
    "sem_fonte": "sem fonte declarada",
}

# O peso nao mora no arquivo. Mora aqui, no leitor.
PERFIS = {
    "jornalista": {
        "derivacao": 1.00, "primaria": 1.00, "judicial": 0.95, "revisada_por_pares": 0.90,
        "veiculo": 0.55, "terciaria": 0.30, "autodeclarada": 0.35,
        "fa_site": 0.10, "rede_social": 0.05, "sem_fonte": 0.00,
    },
    "pesquisador": {
        "derivacao": 1.00, "primaria": 1.00, "judicial": 0.85, "revisada_por_pares": 1.00,
        "veiculo": 0.30, "terciaria": 0.20, "autodeclarada": 0.25,
        "fa_site": 0.05, "rede_social": 0.02, "sem_fonte": 0.00,
    },
    "fa": {
        "derivacao": 0.95, "primaria": 1.00, "judicial": 0.70, "revisada_por_pares": 0.70,
        "veiculo": 0.80, "terciaria": 0.75, "autodeclarada": 0.90,
        "fa_site": 0.60, "rede_social": 0.40, "sem_fonte": 0.15,
    },
}

# Afirmacao nao verificada na fonte vale uma fracao do que valeria verificada.
PENALIDADE_VERIFICACAO = {"ok": 1.0, "pendente": 0.45, "impossivel": 0.0}

C = {
    "off": "\033[0m", "dim": "\033[2m", "b": "\033[1m",
    "vermelho": "\033[91m", "amarelo": "\033[93m",
    "verde": "\033[92m", "ciano": "\033[96m", "roxo": "\033[95m",
}


def cor(txt, *nomes):
    return "".join(C[n] for n in nomes) + txt + C["off"]


def score_afirmacao(af, pesos):
    base = pesos.get(af.get("classe_fonte", "sem_fonte"), 0.0)
    base *= PENALIDADE_VERIFICACAO.get(af.get("verificacao", "pendente"), 0.45)
    if af.get("contestada"):
        base *= 0.5
    return base


def veredito(media):
    if media >= 0.75:
        return "SUSTENTACAO FORTE", "verde"
    if media >= 0.45:
        return "SUSTENTACAO MISTA", "amarelo"
    if media >= 0.20:
        return "SUSTENTACAO FRACA", "vermelho"
    return "SUSTENTACAO MINIMA", "vermelho"


def barra(v, largura=28):
    cheio = int(round(v * largura))
    return "#" * cheio + "." * (largura - cheio)


def cartao(doc, perfil, pesos):
    afs = doc["afirmacoes"]
    scores = [score_afirmacao(a, pesos) for a in afs]
    media = sum(scores) / len(scores) if scores else 0.0
    rotulo, cr = veredito(media)

    contestadas = sum(1 for a in afs if a.get("contestada"))
    pendentes = sum(1 for a in afs if a.get("verificacao") == "pendente")
    sem_fonte = sum(1 for a in afs if a.get("classe_fonte") == "sem_fonte")

    s = doc["sujeito"]
    L = 66
    print()
    print(cor("+" + "-" * L + "+", cr, "b"))
    print(cor("|" + " AVISO ROSS ".center(L, " ") + "|", cr, "b"))
    print(cor("+" + "-" * L + "+", cr, "b"))
    print(cor("|", cr) + f"  {s['nome']} / {s.get('artista','')} / {s.get('ano','')}".ljust(L) + cor("|", cr))
    print(cor("|", cr) + f"  lido como: {perfil}".ljust(L) + cor("|", cr))
    print(cor("|", cr) + " " * L + cor("|", cr))
    print(cor("|", cr) + f"  {rotulo}".ljust(L) + cor("|", cr))
    print(cor("|", cr) + f"  [{barra(media)}] {media*100:4.1f}%".ljust(L) + cor("|", cr))
    print(cor("|", cr) + " " * L + cor("|", cr))
    print(cor("|", cr) + f"  {len(afs)} afirmacoes".ljust(L) + cor("|", cr))
    print(cor("|", cr) + f"  {contestadas} contestadas por outra fonte".ljust(L) + cor("|", cr))
    print(cor("|", cr) + f"  {pendentes} sem verificacao na fonte original".ljust(L) + cor("|", cr))
    print(cor("|", cr) + f"  {sem_fonte} sem fonte nenhuma".ljust(L) + cor("|", cr))
    col = doc.get("coleta", {})
    if col.get("aviso"):
        print(cor("|", cr) + " " * L + cor("|", cr))
        for linha in quebra(col["aviso"], L - 4):
            print(cor("|", cr) + f"  {linha}".ljust(L) + cor("|", cr))
    print(cor("+" + "-" * L + "+", cr, "b"))
    return media


def quebra(txt, largura):
    palavras, linha, saida = txt.split(), "", []
    for p in palavras:
        if len(linha) + len(p) + 1 > largura:
            saida.append(linha)
            linha = p
        else:
            linha = (linha + " " + p).strip()
    if linha:
        saida.append(linha)
    return saida


def imprime_afirmacoes(doc, pesos, tudo):
    print()
    print(cor("  AFIRMACOES", "b"))
    print()
    for af in doc["afirmacoes"]:
        sc = score_afirmacao(af, pesos)
        cr = "verde" if sc >= 0.7 else "amarelo" if sc >= 0.35 else "vermelho"
        marca = cor("!", "vermelho", "b") if af.get("contestada") else " "
        classe = CLASSES.get(af["classe_fonte"], af["classe_fonte"])
        print(f"  {marca} {cor(af['id'], 'dim')}  {cor(f'{sc*100:5.1f}%', cr, 'b')}  {cor(classe, 'ciano')}")
        for linha in quebra(af["texto"], 62):
            print(f"        {linha}")
        for c in af.get("contestacao", []):
            print(cor(f"        contestado por [{CLASSES.get(c['classe_fonte'], c['classe_fonte'])}]:", "vermelho"))
            for linha in quebra(c["texto"], 58):
                print(cor(f"          {linha}", "dim"))
        if tudo and af.get("nota"):
            for linha in quebra("nota: " + af["nota"], 58):
                print(cor(f"        {linha}", "roxo"))
        print()


def main():
    p = argparse.ArgumentParser(description="leitor de dossie .ross")
    p.add_argument("arquivo")
    p.add_argument("--perfil", default="jornalista", choices=sorted(PERFIS))
    p.add_argument("--tudo", action="store_true", help="mostra notas do compilador")
    p.add_argument("--so-cartao", action="store_true")
    a = p.parse_args()

    with open(a.arquivo, encoding="utf-8") as fh:
        doc = json.load(fh)

    if not str(doc.get("formato", "")).startswith("ross/"):
        print("arquivo nao declara formato ross", file=sys.stderr)
        return 1

    pesos = PERFIS[a.perfil]
    cartao(doc, a.perfil, pesos)
    if not a.so_cartao:
        imprime_afirmacoes(doc, pesos, a.tudo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
