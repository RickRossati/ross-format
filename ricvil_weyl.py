#!/usr/bin/env python3
"""
Por que essas operacoes caem sempre em AdS? A hipotese testada aqui e que
elas so sabem produzir espacos conformemente planos, e que por isso a
extremalidade nao e escolha, e consequencia.

1. Confere a cadeia cilindrica da folha nova, passos 1 a 4.
2. Escreve o passo 4 em coordenadas de cone de luz e compara com a forma
   de Poincare de AdS3 usada no paper do BTZ extremal.
3. Calcula o tensor de Weyl das metricas de chegada.
"""

import sympy as sp

t, r, ph, z = sp.symbols("t r phi z", positive=True)
lp, lm = sp.symbols("lambda_p lambda_m", real=True)


def F(g):
    return sp.simplify(g / sp.sqrt(sp.simplify(-g.det())))


def R(g, coords, idx):
    u = sp.Symbol("u", positive=True)
    J = sp.eye(len(coords))
    J[idx, idx] = sp.diff(1 / u, u)
    g2 = sp.simplify((J.T * g.subs(coords[idx], 1 / u) * J))
    return sp.simplify(g2.subs(u, coords[idx]))


def riemann(g, x):
    n, gi = len(x), g.inv()
    Gam = [[[sp.simplify(sum(gi[l, s] * (sp.diff(g[s, i], x[j]) + sp.diff(g[s, j], x[i]) - sp.diff(g[i, j], x[s])) for s in range(n)) / 2)
             for j in range(n)] for i in range(n)] for l in range(n)]
    Rud = [[[[sp.simplify(sp.diff(Gam[a][b][d], x[c]) - sp.diff(Gam[a][b][c], x[d])
                          + sum(Gam[a][c][e] * Gam[e][b][d] - Gam[a][d][e] * Gam[e][b][c] for e in range(n)))
              for d in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
    Rdddd = [[[[sp.simplify(sum(g[a, e] * Rud[e][b][c][d] for e in range(n)))
                for d in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
    Ric = sp.zeros(n)
    for b in range(n):
        for d in range(n):
            Ric[b, d] = sp.simplify(sum(Rud[a][b][a][d] for a in range(n)))
    Rs = sp.simplify(sum(gi[i, j] * Ric[i, j] for i in range(n) for j in range(n)))
    return Rdddd, Ric, Rs


def weyl_zero(g, x, rot):
    n = len(x)
    Rm, Ric, Rs = riemann(g, x)
    ok = True
    pior = 0
    for a in range(n):
        for b in range(n):
            for c in range(n):
                for d in range(n):
                    C = (Rm[a][b][c][d]
                         - (g[a, c] * Ric[b, d] - g[a, d] * Ric[b, c] - g[b, c] * Ric[a, d] + g[b, d] * Ric[a, c]) / (n - 2)
                         + Rs * (g[a, c] * g[b, d] - g[a, d] * g[b, c]) / ((n - 1) * (n - 2)))
                    C = sp.simplify(C)
                    if C != 0:
                        ok = False
                        pior = C
    print(f"  {rot}")
    print(f"    R = {Rs}")
    print(f"    Weyl identicamente nulo (conformemente plano) ? {ok}" + ("" if ok else f"   ex: {pior}"))
    return ok


print("=" * 74)
print("1. CADEIA CILINDRICA DA FOLHA NOVA")
print("=" * 74)
cil = [t, r, ph, z]
g = sp.diag(-1, 1, r**2, 1)
print(f"  inicio    {[g[i,i] for i in range(4)]}")
p1 = F(g);                 print(f"  1  F      {[sp.simplify(p1[i,i]) for i in range(4)]}     folha: -dt2/r + dr2/r + r dphi2 + dz2/r")
p2 = R(p1, cil, 1);        print(f"  2  R      {[sp.simplify(p2[i,i]) for i in range(4)]}     folha: -r dt2 + dr2/r3 + dphi2/r + r dz2")
p3 = F(p2);                print(f"  3  F      {[sp.simplify(p3[i,i]) for i in range(4)]}     folha: -r2 dt2 + dr2/r2 + dphi2 + r2 dz2")
p4 = R(p3, cil, 1);        print(f"  4  R      {[sp.simplify(p4[i,i]) for i in range(4)]}     folha: (-dt2+dr2)/r2 + dphi2 + dz2/r2")

print("\n" + "=" * 74)
print("2. PASSO 4 EM CONE DE LUZ  vs  EQ (2.26) DO PAPER")
print("=" * 74)
print("  passo 4        ds2 = (-dt2 + dz2 + dr2)/r2 + dphi2")
print("  com lambda_pm = z +- t :  dlp dlm = dz2 - dt2")
print("  logo           ds2 = (dlp dlm + dr2)/r2 + dphi2")
print("  paper (2.26)   ds2 = (l2/z2)(dlp dlm + dz2)        AdS3 em Poincare")
print("  com l = 1 e renomeando z por r, os tres primeiros termos sao identicos.")

print("\n" + "=" * 74)
print("3. OS PONTOS DE CHEGADA SAO CONFORMEMENTE PLANOS ?")
print("=" * 74)
esf = [t, r, sp.Symbol("theta", positive=True), ph]
th = esf[2]
weyl_zero(sp.diag(-r**2, 1 / r**2, 1, sp.sin(th) ** 2), esf, "esferico passo 3: AdS2 x S2, raios iguais")
weyl_zero(sp.diag(-r**2, 1 / r**2, sp.Integer(1), r**2), cil, "cilindrico passo 3: AdS3 x R")

a = sp.Symbol("a", positive=True)
weyl_zero(sp.diag(-r**2, 1 / r**2, a**2, a**2 * sp.sin(th) ** 2), esf, f"AdS2 x S2 com raios DIFERENTES (S2 de raio a)")
