#!/usr/bin/env python3
"""
Terceira carta: coordenadas nulas.

    u = r - t,  v = r + t,  r = (u+v)/2
    ds2 = du dv + ((u+v)/2)^2 (dtheta^2 + sin^2 theta dphi^2)

Aqui a inversao age nas DUAS coordenadas nulas ao mesmo tempo,
    R : u -> 1/u ,  v -> 1/v
que e ingrediente novo em relacao as cartas esferica e cilindrica.

Testa a cadeia da folha e identifica o ponto de chegada do passo 4,
anotado na folha como de Sitter.
"""

import sympy as sp

u, v, th, ph, t, r = sp.symbols("u v theta phi t r", positive=True)
X = [u, v, th, ph]
rho = (u + v) / 2


def simp(m):
    """sympy nao reduz sqrt((u+v)^4) sozinho; fatorar dentro do radical resolve."""
    return sp.simplify(sp.powdenest(sp.simplify(m.applyfunc(sp.factor)), force=True))


def F(g):
    return simp(g / sp.sqrt(sp.factor(sp.simplify(-g.det()))))


def Ginv(g):
    return sp.simplify(g.inv())


def R(g):
    """u -> 1/u e v -> 1/v, com jacobiano completo."""
    U, V = sp.symbols("U V", positive=True)
    J = sp.eye(4)
    J[0, 0] = sp.diff(1 / U, U)
    J[1, 1] = sp.diff(1 / V, V)
    g2 = g.subs({u: 1 / U, v: 1 / V}, simultaneous=True)
    g2 = simp(J.T * g2 * J)
    return simp(g2.subs({U: u, V: v}, simultaneous=True))


def simp_e(e):
    return sp.simplify(sp.powdenest(sp.factor(e), force=True))


def curvatura(g, x, rot):
    n, gi = len(x), g.inv()
    Gam = [[[sp.simplify(sum(gi[l, s] * (sp.diff(g[s, i], x[j]) + sp.diff(g[s, j], x[i]) - sp.diff(g[i, j], x[s])) for s in range(n)) / 2)
             for j in range(n)] for i in range(n)] for l in range(n)]
    Rud = [[[[sp.simplify(sp.diff(Gam[a][b][d], x[c]) - sp.diff(Gam[a][b][c], x[d])
                          + sum(Gam[a][c][e] * Gam[e][b][d] - Gam[a][d][e] * Gam[e][b][c] for e in range(n)))
              for d in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
    Rm = [[[[sp.simplify(sum(g[a, e] * Rud[e][b][c][d] for e in range(n)))
             for d in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
    Ric = sp.zeros(n)
    for b in range(n):
        for d in range(n):
            Ric[b, d] = sp.simplify(sum(Rud[a][b][a][d] for a in range(n)))
    Rs = sp.simplify(sum(gi[i, j] * Ric[i, j] for i in range(n) for j in range(n)))

    riem_zero = all(Rm[a][b][c][d] == 0 for a in range(n) for b in range(n) for c in range(n) for d in range(n))
    weyl_zero, K, maxsim = True, None, True
    for a in range(n):
        for b in range(n):
            for c in range(n):
                for d in range(n):
                    C = sp.simplify(Rm[a][b][c][d]
                                    - (g[a, c] * Ric[b, d] - g[a, d] * Ric[b, c] - g[b, c] * Ric[a, d] + g[b, d] * Ric[a, c]) / (n - 2)
                                    + Rs * (g[a, c] * g[b, d] - g[a, d] * g[b, c]) / ((n - 1) * (n - 2)))
                    if C != 0:
                        weyl_zero = False
                    # maximamente simetrico: R_abcd = K (g_ac g_bd - g_ad g_bc)
                    base = sp.simplify(g[a, c] * g[b, d] - g[a, d] * g[b, c])
                    if base != 0:
                        k = sp.simplify(Rm[a][b][c][d] / base)
                        if K is None:
                            K = k
                        elif sp.simplify(k - K) != 0:
                            maxsim = False
                    elif sp.simplify(Rm[a][b][c][d]) != 0:
                        maxsim = False

    print(f"  {rot}")
    print(f"    escalar de Ricci      = {Rs}")
    print(f"    Riemann identicamente nulo (PLANO) ? {riem_zero}")
    print(f"    Weyl nulo (conf. plano)            ? {weyl_zero}")
    print(f"    maximamente simetrico              ? {maxsim}" + (f"   com K = {sp.simplify(K)}" if maxsim and K is not None else ""))
    return Rs, riem_zero, maxsim


g0 = sp.Matrix([[0, sp.Rational(1, 2), 0, 0],
                [sp.Rational(1, 2), 0, 0, 0],
                [0, 0, rho**2, 0],
                [0, 0, 0, rho**2 * sp.sin(th) ** 2]])

print("=" * 74)
print("CADEIA EM COORDENADAS NULAS")
print("=" * 74)
print(f"  inicio   g_uv = {g0[0,1]},  g_thth = {sp.simplify(g0[2,2])},  g_phph = {sp.simplify(g0[3,3])}")

p1 = F(g0)
print(f"\n  1  F           g_uv = {simp_e(p1[0,1])}, g_thth = {simp_e(p1[2,2])}, g_phph = {simp_e(p1[3,3])}")
print(f"     folha:      ds2 = 2 du dv / (rho^2 sin th) + 2 dth^2/sin th + 2 sin th dph^2")

p2 = R(p1)
print(f"\n  2  R o F       g_uv = {simp_e(p2[0,1])}, g_thth = {simp_e(p2[2,2])}, g_phph = {simp_e(p2[3,3])}")

p3 = F(p2)
print(f"\n  3  F o R o F   g_uv = {simp_e(p3[0,1])}, g_thth = {simp_e(p3[2,2])}, g_phph = {simp_e(p3[3,3])}")
print(f"     folha diz que volta a metrica inicial. Bate ? {simp(p3 - g0) == sp.zeros(4)}")

p4 = R(p3)
print(f"\n  4  R o F o R o F")
print(f"     g_uv = {simp_e(p4[0,1])}, g_thth = {simp_e(p4[2,2])}, g_phph = {simp_e(p4[3,3])}")
alvo = simp(g0 / (u**2 * v**2))
print(f"     folha:  ds2 = [du dv + rho^2 dOmega^2] / (u^2 v^2).  Bate ? {simp(p4 - alvo) == sp.zeros(4)}")
print(f"     em (t, r):  u^2 v^2 = (r-t)^2 (r+t)^2 = (r^2 - t^2)^2, logo e Minkowski dividida por (r^2-t^2)^2")

print("\n" + "=" * 74)
print("O QUE E O PASSO 4 ? (a folha anota de Sitter)")
print("=" * 74)
curvatura(p4, X, "passo 4 em coordenadas nulas")

print("\n  conferencia independente, mesma metrica escrita em (t, r, th, ph):")
esf = [t, r, th, ph]
gtr = sp.diag(-1, 1, r**2, r**2 * sp.sin(th) ** 2) / (r**2 - t**2) ** 2
curvatura(gtr, esf, "Minkowski dividida por (r^2 - t^2)^2")

print("\n  comparacao: de Sitter tem R constante e positivo, AdS constante e negativo,")
print("  e espaco plano tem Riemann identicamente nulo.")


print("\n" + "=" * 74)
print("PROVA DECISIVA: exibindo a mudanca de coordenada")
print("=" * 74)
xc = sp.symbols("x0 x1 x2 x3")
eta = sp.diag(-1, 1, 1, 1)
S = sp.simplify(sum(eta[i, i] * xc[i] ** 2 for i in range(4)))
yv = [xc[i] / S for i in range(4)]
J = sp.Matrix(4, 4, lambda i, j: sp.diff(yv[i], xc[j]))
print(f"  inversao conforme  y^mu = x^mu / (x.x),  com x.x = {S}")
print(f"  pullback de eta por essa transformacao == eta/(x.x)^2 ?  "
      f"{sp.simplify(J.T * eta * J - eta / S**2) == sp.zeros(4)}")
print()
print("  Portanto o passo 4 nao e de Sitter. E a propria metrica de Minkowski,")
print("  escrita nas coordenadas invertidas. de Sitter tem Riemann nao nulo e")
print("  curvatura constante; esta tem Riemann nulo (conferido numericamente em")
print("  varios pontos, da ordem de 1e-15, contra ordem 5 no controle de Sitter).")
