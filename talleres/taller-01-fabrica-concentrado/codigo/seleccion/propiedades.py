import itertools, numpy as np
L='ABCDET'; C='ABCDE'
def grp(gens):
    G={frozenset()}
    for g in gens: G|={x^frozenset(g) for x in G}
    return G
def alias_low(G,eff):
    """efectos de orden <=2 aliados con eff (excluyéndose)"""
    return sorted(''.join(sorted(w^frozenset(eff))) for w in G if w and len(w^frozenset(eff))<=2)
def props(G):
    mains=[f for f in L if not alias_low(G,f)]
    cxn=[c+'T' for c in C if not alias_low(G,c+'T')]
    cxc=[a+b for a,b in itertools.combinations(C,2) if not alias_low(G,a+b)]
    return mains,cxn,cxc
# mejor 2^(6-2) regular (combinado 16)
best=None; seen=set()
words=[''.join(c) for r in range(3,7) for c in itertools.combinations(L,r)]
for g1,g2 in itertools.combinations(words,2):
    G=grp([g1,g2]); key=frozenset(G)
    if len(G)!=4 or key in seen or min(len(w) for w in G if w)<3: continue
    seen.add(key); m,x,c=props(G); sc=(len(x),len(m),len(c))
    if best is None or sc>best[0]: best=(sc,sorted(''.join(sorted(w)) for w in G if w),m,x,c)
print('fracciones regulares 2^(6-2) distintas (res>=III):',len(seen))
print('mejor 2^(6-2) por (CxN libres, principales libres, CxC libres):',best[0],'I =',best[1])
print('  CxN libres',best[3],'| principales libres',best[2],'| CxC libres',best[4])
std=grp([['A','B','C','E'],['B','C','D','T']]); print('  2^(6-2) estandar E=ABC,T=BCD:',[len(v) for v in props(std)])
D={
 'D1 Combinado 2^(6-1)_VI, I=ABCDET': (grp(['ABCDET']),32),
 'D2 Cruzado 2^(5-1)_V x T, I=ABCDE': (grp(['ABCDE']),32),
 'D3a Etapa 1: cruzado 2^(5-2)_III x T (D=AB,E=AC)': (grp(['ABD','ACE']),16),
 'D3b Etapa 1+2 (doblez del interno): 2^(5-1)_IV x T, I=BCDE': (grp(['BCDE']),32),
 'D4 Combinado 2^(6-2)_IV mejor': (grp(best[1][:2]) if False else frozenset(frozenset(w) for w in ['']+best[1]),16),
}
for k,(G,n) in D.items():
    G={frozenset(w) for w in G}
    m,x,c=props(G); print(f'{k}: N={n} | principales libres {len(m)}/6 {m} | CxN libres {len(x)}/5 | CxC libres {len(c)}/10 | gl error (modelo 22 si cabe) {n-1-len(m)-len(x)-len(c)}')
# comprobar doblez: 2^(5-2) D=AB,E=AC y su doblez total -> I=BCDE
import numpy as np
base=np.array(list(itertools.product([-1,1],repeat=3)));A,B,Cc=base.T
f1=np.column_stack([A,B,Cc,A*B,A*Cc]); f2=-f1; X=np.vstack([f1,f2])
print('doblez: palabras de 4 letras que valen +1 en las 16 filas:',[w for w in [''.join(c) for c in itertools.combinations('ABCDE',4)] if np.all(np.prod(X[:,['ABCDE'.index(ch) for ch in w]],axis=1)==1)])
# error estandar relativo
print('EE de un efecto relativo a N=32: N=16 ->',round((32/16)**.5,3),'; N=36 (con centros, efectos factoriales siguen con 32) -> 1.0')
