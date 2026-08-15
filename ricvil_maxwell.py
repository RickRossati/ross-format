#!/usr/bin/env python3
"""
As metricas geradas pelas operacoes do ricvil sao solucoes de quais teorias?

Passo A: caso esferico. Exibe o F_mn explicito que fecha Einstein-Maxwell na
metrica AdS2 x S2 do passo 3, e confere as equacoes de Maxwell.

Passo B: caso cilindrico. Calcula que fonte a metrica AdS3 x R exige, ja que
o escalar de Ricci -6 nao pode vir de Maxwell (traco nulo em 4D).

Convencao: G_mn = 8 pi T_mn, com
    T_mn = (1/4pi) [ F_ma F_n^a - (1/4) g_mn F_ab F^ab ]
que da G_mn = 2 F_ma F_n^a - (1/2) g_mn F^2.
"""

import sympy as sp

t, r, th, ph, z = sp.symbols("t r theta phi z", positive=True)
E = sp.Symbol("E", real=True)


def christoffel(g, x):
    n, gi = len(x), g.inv()
    return [[[sp.simplify(sum(gi[l, s] * (sp.diff(g[s, i], x[j]) + sp.diff(g[s, j], x[i]) - sp.diff(g[i, j], x[s])) for s in range(n)) / 2)
              for j in range(n)] for i in range(n)] for l in range(n)]


def ricci(g, x):
    n, Gam = len(x), christoffel(g, x)
    Ric = sp.zeros(n)
    for i in range(n):
        for j in range(n):
            e = 0
            for l in range(n):
                e += sp.diff(Gam[l][i][j], x[l]) - sp.diff(Gam[l][i][l], x[j])
                for m in range(n):
                    e += Gam[l][l][m] * Gam[m][i][j] - Gam[l][j][m] * Gam[m][i][l]
            Ric[i, j] = sp.simplify(e)
    return Ric


def einstein(g, x):
    Ric = ricci(g, x)
    gi = g.inv()
    Rs = sp.simplify(sum(gi[i, j] * Ric[i, j] for i in range(len(x)) for j in range(len(x))))
    return sp.simplify(Ric - g * Rs / 2), Rs


def tensor_em(F, g):
    """2 F_ma F_n^a - (1/2) g_mn F^2, ja com o 8 pi embutido."""
    n, gi = g.shape[0], g.inv()
    Fup = sp.simplify(gi * F * gi)
    F2 = sp.simplify(sum(F[a, b] * Fup[a, b] for a in range(n) for b in range(n)))
    M = sp.zeros(n)
    for m in range(n):
        for nn in range(n):
            M[m, nn] = sp.simplify(2 * sum(F[m, a] * sum(gi[a, b] * F[nn, b] for b in range(n)) for a in range(n))
                                   - g[m, nn] * F2 / 2)
    return sp.simplify(M), F2


print("=" * 74)
print("A. ESFERICO: qual F_mn fecha Einstein-Maxwell em AdS2 x S2 ?")
print("=" * 74)

esf = [t, r, th, ph]
g = sp.diag(-r**2, 1 / r**2, 1, sp.sin(th) ** 2)
G, Rs = einstein(g, esf)
print(f"metrica  = {[g[i,i] for i in range(4)]}")
print(f"R        = {Rs}")
print(f"G_mn     = {[sp.simplify(G[i,i]) for i in range(4)]}")

# campo eletrico radial: F = E dt ^ dr
F = sp.zeros(4)
F[0, 1], F[1, 0] = E, -E
T, F2 = tensor_em(F, g)
print(f"\nansatz   F_tr = E   (campo eletrico radial)")
print(f"F_ab F^ab = {F2}")
print(f"lado direito = {[sp.simplify(T[i,i]) for i in range(4)]}")

eqs = [sp.Eq(sp.simplify(G[i, i] - T[i, i]), 0) for i in range(4)]
sols = sp.solve([e.lhs for e in eqs], E, dict=True)
print(f"\nresolvendo G_mn = T_mn componente a componente:")
for i in range(4):
    print(f"   {['tt','rr','th th','ph ph'][i]}:  {sp.simplify(G[i,i])} = {sp.simplify(T[i,i])}")
print(f"\nsolucoes para E: {sols}")

for s in sols:
    Fs = F.subs(s)
    resid = sp.simplify(G - tensor_em(Fs, g)[0])
    print(f"   E = {s[E]}  ->  residuo de Einstein-Maxwell = {resid == sp.zeros(4)}")

# Maxwell: d_m (sqrt(-g) F^mn) = 0
detg = sp.simplify(-g.det())
sq = sp.sqrt(detg)
gi = g.inv()
Fup = sp.simplify(gi * F.subs({E: 1}) * gi)
print(f"\nsqrt(-g) = {sp.simplify(sq)}")
for nn in range(4):
    div = sp.simplify(sum(sp.diff(sq * Fup[m, nn], esf[m]) for m in range(4)))
    print(f"   div F^{['t','r','th','ph'][nn]} = {div}")

print("\n" + "=" * 74)
print("B. CILINDRICO: que fonte AdS3 x R exige ?")
print("=" * 74)

cil = [t, r, ph, z]
gc = sp.diag(-r**2, 1 / r**2, 1, r**2)
Gc, Rc = einstein(gc, cil)
print(f"metrica  = {[gc[i,i] for i in range(4)]}")
print(f"R        = {Rc}   (Maxwell exige R = 0, entao nao e Maxwell)")
print(f"G_mn     = {[sp.simplify(Gc[i,i]) for i in range(4)]}")
razao = [sp.simplify(Gc[i, i] / gc[i, i]) for i in range(4)]
print(f"G_mn / g_mn = {razao}")
print(f"proporcional a g_mn (ou seja, so constante cosmologica) ? {len(set(map(str, razao))) == 1}")
