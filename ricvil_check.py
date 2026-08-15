#!/usr/bin/env python3
"""
Verificacao simbolica de "An operational spacetime symmetry" (ricvil).

Tres operacoes sobre a metrica:
    R : r -> 1/r                    (mudanca de coordenada, transforma dr tambem)
    F : g -> g / sqrt(-det g)       (reescalonamento de Weyl, = dividir por |det e|)
    G : g -> g^{-1}                 (inversa matricial reinterpretada como metrica)

Reproduz a cadeia esferica da folha e testa a afirmacao, ainda sem conta
publicada, de que a mesma cadeia em coordenadas cilindricas gera BTZ.
"""

import sympy as sp

t, r, th, ph, z = sp.symbols("t r theta phi z", positive=True)


def F(g):
    """Weyl: divide pela raiz de menos o determinante."""
    return sp.simplify(g / sp.sqrt(sp.simplify(-g.det())))


def G(g):
    return sp.simplify(g.inv())


def R(g, coords, idx):
    """r -> 1/r como mudanca de coordenada honesta, com jacobiano."""
    u = sp.Symbol("u", positive=True)
    old = coords[idx]
    novo = [c for c in coords]
    novo[idx] = u
    J = sp.eye(len(coords))
    J[idx, idx] = sp.diff(1 / u, u)          # dr/du
    g2 = g.subs(old, 1 / u)
    g2 = sp.simplify(J.T * g2 * J)
    return sp.simplify(g2.subs(u, old))


def aplica(g, coords, idx_r, seq):
    """seq escrita como na folha, da direita pra esquerda."""
    for op in reversed(seq):
        g = {"F": lambda m: F(m), "G": lambda m: G(m), "R": lambda m: R(m, coords, idx_r)}[op](g)
    return sp.simplify(g)


def diag(g):
    return [sp.simplify(g[i, i]) for i in range(g.shape[0])]


def ricci_escalar(g, coords):
    n = len(coords)
    gi = g.inv()
    Gam = [[[sp.simplify(sum(gi[l, s] * (sp.diff(g[s, i], coords[j]) + sp.diff(g[s, j], coords[i]) - sp.diff(g[i, j], coords[s])) for s in range(n)) / 2)
             for j in range(n)] for i in range(n)] for l in range(n)]
    Ric = sp.zeros(n)
    for i in range(n):
        for j in range(n):
            e = 0
            for l in range(n):
                e += sp.diff(Gam[l][i][j], coords[l]) - sp.diff(Gam[l][i][l], coords[j])
                for m in range(n):
                    e += Gam[l][l][m] * Gam[m][i][j] - Gam[l][j][m] * Gam[m][i][l]
            Ric[i, j] = sp.simplify(e)
    return sp.simplify(sum(gi[i, j] * Ric[i, j] for i in range(n) for j in range(n)))


def mostra(rot, g, coords):
    print(f"  {rot}")
    print(f"    diag = {diag(g)}")


print("=" * 72)
print("A. COORDENADAS ESFERICAS, conferindo os passos da folha")
print("=" * 72)

esf = [t, r, th, ph]
g0 = sp.diag(-1, 1, r**2, r**2 * sp.sin(th) ** 2)
mostra("Minkowski esferica", g0, esf)

print("\npasso 1  F o g")
p1 = aplica(g0, esf, 1, ["F"])
mostra("obtido ", p1, esf)
print(f"    folha  = [-1/(r**2*sin(th)), 1/(r**2*sin(th)), 1/sin(th), sin(th)]")

print("\npasso 2  R o F o g")
p2 = aplica(g0, esf, 1, ["R", "F"])
mostra("obtido ", p2, esf)
print(f"    folha  = [-r**2/sin(th), 1/(r**2*sin(th)), 1/sin(th), sin(th)]")

print("\npasso 3  F o R o F o g   (a que ele marca como Bertotti-Robinson)")
p3 = aplica(g0, esf, 1, ["F", "R", "F"])
mostra("obtido ", p3, esf)
print(f"    folha  = [-r**2, 1/r**2, 1, sin(th)**2]")
alvo = sp.diag(-r**2, 1 / r**2, 1, sp.sin(th) ** 2)
print(f"    bate com AdS2 x S2 de raio 1 ? {sp.simplify(p3 - alvo) == sp.zeros(4)}")
print(f"    escalar de Ricci = {ricci_escalar(p3, esf)}   (AdS2 x S2 unitario: -2 + 2 = 0)")

print("\n" + "=" * 72)
print("B. COORDENADAS CILINDRICAS, a afirmacao do BTZ que nao tinha conta")
print("=" * 72)

cil = [t, r, ph, z]
c0 = sp.diag(-1, 1, r**2, 1)
mostra("Minkowski cilindrica", c0, cil)

print("\nmesma sequencia do passo 3:  F o R o F")
c3 = aplica(c0, cil, 1, ["F", "R", "F"])
mostra("obtido ", c3, cil)
print(f"    escalar de Ricci = {ricci_escalar(c3, cil)}")

btz0 = sp.diag(-r**2, 1 / r**2, r**2)
print("\n    BTZ sem massa / AdS3 Poincare:  ds2 = -r^2 dt^2 + dr^2/r^2 + r^2 dx^2")
sub = sp.Matrix([[c3[0, 0], 0, 0], [0, c3[1, 1], 0], [0, 0, c3[3, 3]]])
print(f"    setor (t, r, z) obtido        = {[sp.simplify(sub[i,i]) for i in range(3)]}")
print(f"    identico a BTZ sem massa ?      {sp.simplify(sub - btz0) == sp.zeros(3)}")
print(f"    direcao restante g_phiphi     = {sp.simplify(c3[2,2])}  (plana)")
print(f"    escalar de Ricci do setor 3D  = {ricci_escalar(sub, [t, r, z])}   (AdS3 raio 1: -6)")
