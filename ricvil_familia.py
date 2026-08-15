#!/usr/bin/env python3
"""
A familia da terceira folha: Robinson-Bertotti, Bertotti-Kasner e
Robertson-Walker, e a pergunta de qual delas o metodo consegue alcancar.

A previsao feita antes desta folha era: F e R nunca produzem nada com
tensor de Weyl nao nulo, porque nao saem da classe conforme do espaco
plano. Bertotti-Kasner e exatamente o caso que pode falsificar isso.
"""

import sympy as sp

t, r, th, ph, L = sp.symbols("t r theta phi Lambda", positive=True)
X = [t, r, th, ph]


def S(e):
    """simplify sozinho nao fecha identidades como sin(2th)tan(th)+cos(2th)-1 = 0."""
    return sp.simplify(sp.trigsimp(sp.expand_trig(sp.simplify(e))))


def geometria(g, x, rot):
    n, gi = len(x), g.inv()
    Gam = [[[S(sum(gi[l, s] * (sp.diff(g[s, i], x[j]) + sp.diff(g[s, j], x[i]) - sp.diff(g[i, j], x[s])) for s in range(n)) / 2)
             for j in range(n)] for i in range(n)] for l in range(n)]
    Rud = [[[[S(sp.diff(Gam[a][b][d], x[c]) - sp.diff(Gam[a][b][c], x[d])
                          + sum(Gam[a][c][e] * Gam[e][b][d] - Gam[a][d][e] * Gam[e][b][c] for e in range(n)))
              for d in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
    Rm = [[[[S(sum(g[a, e] * Rud[e][b][c][d] for e in range(n)))
             for d in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
    Ric = sp.zeros(n)
    for b in range(n):
        for d in range(n):
            Ric[b, d] = S(sum(Rud[a][b][a][d] for a in range(n)))
    Rs = S(sum(gi[i, j] * Ric[i, j] for i in range(n) for j in range(n)))

    weyl_ok, exemplo = True, None
    riem_zero = True
    maxsim, K = True, None
    for a in range(n):
        for b in range(n):
            for c in range(n):
                for d in range(n):
                    if S(Rm[a][b][c][d]) != 0:
                        riem_zero = False
                    C = S(Rm[a][b][c][d]
                                    - (g[a, c] * Ric[b, d] - g[a, d] * Ric[b, c] - g[b, c] * Ric[a, d] + g[b, d] * Ric[a, c]) / (n - 2)
                                    + Rs * (g[a, c] * g[b, d] - g[a, d] * g[b, c]) / ((n - 1) * (n - 2)))
                    if C != 0:
                        weyl_ok, exemplo = False, C
                    base = S(g[a, c] * g[b, d] - g[a, d] * g[b, c])
                    if base != 0:
                        k = S(Rm[a][b][c][d] / base)
                        if K is None:
                            K = k
                        elif S(k - K) != 0:
                            maxsim = False
                    elif S(Rm[a][b][c][d]) != 0:
                        maxsim = False

    # e solucao de vacuo com constante cosmologica ?  R_mn = Lambda g_mn
    razoes = []
    for i in range(n):
        if S(g[i, i]) != 0:
            razoes.append(S(Ric[i, i] / g[i, i]))
    einstein_space = len(set(map(str, razoes))) == 1

    print(f"\n  {rot}")
    print(f"    R                          = {Rs}")
    print(f"    Riemann nulo (plano)       ? {riem_zero}")
    print(f"    WEYL NULO (conf. plano)    ? {weyl_ok}" + ("" if weyl_ok else f"   ex: {exemplo}"))
    print(f"    maximamente simetrico      ? {maxsim}" + (f"   K = {K}" if maxsim and K is not None else ""))
    print(f"    espaco de Einstein (R_mn = L g_mn) ? {einstein_space}" + (f"   L = {razoes[0]}" if einstein_space else f"   razoes = {razoes}"))
    return weyl_ok


print("=" * 74)
print("AS TRES METRICAS DA FOLHA")
print("=" * 74)

geometria(sp.diag(-r**2, 1 / r**2, 1, sp.sin(th) ** 2), X,
          "Robinson-Bertotti:  -r2 dt2 + dr2/r2 + dth2 + sin2 dph2")

geometria(sp.diag(-1 / t**2, t**2, 1, sp.sin(th) ** 2), X,
          "Bertotti-Kasner:  -dt2/t2 + t2 dr2 + dth2 + sin2 dph2")

geometria(sp.diag(-1, 1, r**2, r**2 * sp.sin(th) ** 2) / t**2, X,
          "Robertson-Walker:  (Minkowski)/t2")

print("\n" + "=" * 74)
print("COMPARACAO COM O PASSO 4 DA FOLHA ANTERIOR")
print("=" * 74)
geometria(sp.diag(-1, 1, r**2, r**2 * sp.sin(th) ** 2) / (r**2 - t**2) ** 2, X,
          "(Minkowski)/(r2 - t2)2   <- o que eu disse ontem que era plano")

print("\n" + "=" * 74)
print("O FATOR CONFORME COINCIDE NO CONE DE LUZ ?")
print("=" * 74)
print(f"  1/r2 e 1/t2 em r = t :  {sp.simplify((1/r**2 - 1/t**2).subs(r, t))}")
print("  logo as duas metricas conformes coincidem sobre r = +- t, como a folha anota.")

print("\n" + "=" * 74)
print("BERTOTTI-KASNER COMO PRODUTO")
print("=" * 74)
tau = sp.Symbol("tau", real=True)
print("  com tau = ln t, tem-se dtau = dt/t, logo")
print("    -dt2/t2 + t2 dr2  =  -dtau2 + e^(2 tau) dr2   que e dS2 na fatia plana.")
print("  entao Bertotti-Kasner = dS2 x S2, enquanto Robinson-Bertotti = AdS2 x S2.")
print("  Weyl de um produto de dois espacos 2D de curvaturas K1 e K2 se anula")
print("  quando K1 + K2 = 0. AdS2 x S2 da -1 + 1 = 0. dS2 x S2 da 1 + 1 = 2.")
