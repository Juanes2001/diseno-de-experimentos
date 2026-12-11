import itertools, numpy as np
def grp(gens):
    G={frozenset()}
    for g in gens: G|={x^frozenset(g) for x in G}
    return G
def minorden(G,effs):
    return min(len(w^frozenset(e)) for e in effs for w in G if w)
C='ABCDE'; CXC=[a+b for a,b in itertools.combinations(C,2)]; CXN=[c+'T' for c in C]
TRI_C=[''.join(t) for t in itertools.combinations(C,3)]
print('## Orden minimo de alias (D1 vs D2)')
for n,g in (('D1 combinado I=ABCDET',['ABCDET']),('D2 cruzado I=ABCDE',['ABCDE'])):
    G=grp(g); print(n,'| CxC con orden',minorden(G,CXC),'| CxN con orden',minorden(G,CXN),'| triples de control aliados con dobles:',sum(1 for t in TRI_C if any(len(w^frozenset(t))==2 for w in G if w)),'de 10','| recetas de control distintas:',32 if 'T' in g[0] else 16)

crit=[('C1','Interacciones control x ruido estimables y libres',25),('C2','Efectos principales libres',15),('C3','Interacciones control x control libres',10),
      ('C4','Pureza de alias de orden superior',5),('C5','Precision: gl de error limpios y EE',10),('C6','Economia de corridas y reserva',15),
      ('C7','Modelos de media y varianza para optimizar',10),('C8','Supuestos que exige',5),('C9','Respaldo bibliografico del curso',5)]
W=np.array([c[2] for c in crit],float)
D=[('D1','Combinado 2^(6-1)_VI (T=ABCDE)',               [5,5,5,5,5,3,5,5,5]),
   ('D2','Cruzado 2^(5-1)_V x T',                        [5,5,5,3,5,3,5,5,4]),
   ('D3','Por etapas: L8 x T (16) + doblez (16)',        [5,5,2.6,1,5,4,5,3,4]),
   ('D4','Combinado 2^(6-2)_IV estandar (16)',           [2,5,1,1,2,5,3,2,3]),
   ('D5','Cruzado L8 x T, Taguchi (16)',                 [5,1+4/6,1,1,2,5,3,2,4]),
   ('D6','D1 + 4 puntos centrales (36)',                 [5,5,5,5,5,2,5,5,5]),
   ('D7','Factorial 2^5 sin controlar T (32)',           [1,1+4*5/6,5,5,1,3,1,1,3]),
   ('D8','2^(5-2)_III x 5 replicas, T al azar, ybar y ln s2 (40)',[2,1,1,1,2,1,3,2,4]),
   ('D9','2^(5-1)_V con T como bloque (32)',              [1,5,5,3,2,3,1,1,2])]
S=np.array([d[2] for d in D],float)
def tot(w): return S@(w/w.sum())
base=tot(W)
print('\n## Matriz (pesos base, total en escala 1-5)')
print('Diseno | '+' | '.join(f"{c[0]}({c[2]})" for c in crit)+' | Total')
for (k,n,s),t in sorted(zip(D,base),key=lambda z:-z[1]): print(f"{k} {n} | "+' | '.join(f"{v:.2f}".rstrip('0').rstrip('.') for v in s)+f" | {t:.3f}")
esc={'Base':W,'Pesos iguales':np.ones(9),'Economia x2 (C6=30)':W*np.where(np.arange(9)==5,2,1),'C1 a la mitad':W*np.where(np.arange(9)==0,.5,1),
     'Sin C4 (alias de orden superior)':W*np.where(np.arange(9)==3,0,1),'Sin C1':W*np.where(np.arange(9)==0,0,1),'Economia x3 (C6=45)':W*np.where(np.arange(9)==5,3,1)}
print('\n## Sensibilidad: ranking por escenario')
for n,w in esc.items():
    t=tot(w); o=np.argsort(-t); print(f"{n}: "+', '.join(f"{D[i][0]} {t[i]:.2f}" for i in o[:4]))
rng=np.random.default_rng(20261126); N=20000; wins=np.zeros(9); top2=np.zeros(9)
for _ in range(N):
    w=rng.dirichlet(np.ones(9)); t=tot(w); m=t.max(); ws=np.flatnonzero(np.isclose(t,m)); wins[ws]+=1/len(ws)
    top2[np.argsort(-t)[:2]]+=1
print('\n## Monte Carlo: 20000 vectores de pesos al azar (Dirichlet(1,...,1)), semilla 20261126')
for i in np.argsort(-wins): print(f"{D[i][0]} gana {100*wins[i]/N:.1f} % | entre los 2 primeros {100*top2[i]/N:.1f} %")
# Monte Carlo restringido: C1 sigue siendo el criterio de mayor peso
k=0; wins2=np.zeros(9)
while k<N:
    w=rng.dirichlet(np.ones(9))
    if w[0]<w.max(): continue
    k+=1; t=tot(w); m=t.max(); ws=np.flatnonzero(np.isclose(t,m)); wins2[ws]+=1/len(ws)
print('Restringido a pesos donde C1 es el mayor:',', '.join(f"{D[i][0]} {100*wins2[i]/N:.1f} %" for i in np.argsort(-wins2)[:4]))
# peso de economia necesario para que gane un diseno de 16
for c6 in range(15,101):
    w=W.copy(); w[5]=c6; t=tot(w)
    if np.argmax(t)!=0: print(f"\nPeso de C6 (economia) a partir del cual D1 deja de ganar: {c6} (gana {D[int(np.argmax(t))][0]}; resto de pesos fijos)"); break
d12=base[0]-base[1]; print('Margen D1-D2 con pesos base:',round(d12,3))

print('\n## Dominancia (D1 >= otro en todos los criterios)')
for i in range(1,9): 
    if np.all(S[0]>=S[i]): print(f"D1 domina debilmente a {D[i][0]}")
# Sensibilidad de puntajes: criterios de juicio (C4,C7,C8,C9 y C5 parcialmente) perturbados +-1 al azar
print('\n## Perturbacion de puntajes: a cada puntaje de los criterios de juicio (C5, C7, C8, C9) se le suma -1, 0 o +1 al azar (acotado a 1-5); los demas son medidos')
J=[4,6,7,8]; wins=np.zeros(9); rng=np.random.default_rng(7)
for _ in range(N):
    P=S.copy(); P[:,J]=np.clip(P[:,J]+rng.integers(-1,2,size=(9,len(J))),1,5)
    t=P@(W/W.sum()); m=t.max(); ws=np.flatnonzero(np.isclose(t,m)); wins[ws]+=1/len(ws)
print(', '.join(f"{D[i][0]} {100*wins[i]/N:.1f} %" for i in np.argsort(-wins)[:4]))
wins=np.zeros(9)
for _ in range(N):
    P=S.copy(); P[:,J]=np.clip(P[:,J]+rng.integers(-1,2,size=(9,len(J))),1,5); w=rng.dirichlet(np.ones(9))
    t=P@w; m=t.max(); ws=np.flatnonzero(np.isclose(t,m)); wins[ws]+=1/len(ws)
print('Pesos al azar Y puntajes perturbados a la vez:',', '.join(f"{D[i][0]} {100*wins[i]/N:.1f} %" for i in np.argsort(-wins)[:4]))
