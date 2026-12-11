import itertools, numpy as np, csv
SEMILLA=20261125
lev={'A':(1.0,3.0),'B':(40,60),'C':(70,90),'D':(80,90),'E':(200,300)}
rows=[]
for idx,comb in enumerate(itertools.product([-1,1],repeat=5)):
    a,b,c,d,e=comb[::-1]          # orden de Yates: A cambia más rápido
    t=a*b*c*d*e                   # generador T = ABCDE  ->  I = ABCDET
    rows.append(dict(std=idx+1,A=a,B=b,C=c,D=d,E=e,T=t))
X=np.array([[r[k] for k in 'ABCDET'] for r in rows])
# verificaciones
print('balance por columna (suma):',X.sum(0).tolist())
cols={k:X[:,i] for i,k in enumerate('ABCDET')}
terms=list('ABCDET')+[a+b for a,b in itertools.combinations('ABCDET',2)]
M=np.column_stack([np.ones(32)]+[np.prod([cols[ch] for ch in t],axis=0) for t in terms])
print('parametros',M.shape[1],'| rango',np.linalg.matrix_rank(M),'| ortogonal:',np.allclose(M.T@M,32*np.eye(M.shape[1])))
print('T = ABCDE en todas las filas:',all(r['T']==r['A']*r['B']*r['C']*r['D']*r['E'] for r in rows))
print('combinaciones de control distintas:',len({tuple(x[:5]) for x in X}),'(2^5 completo en A-E)')
rng=np.random.default_rng(SEMILLA); orden=rng.permutation(32)
out=[]
for k,i in enumerate(orden):
    r=rows[i]; real={f:lev[f][(r[f]+1)//2] for f in 'ABCDE'}
    out.append([k+1,r['std']]+[r[f] for f in 'ABCDET']+[f"{real['A']:.1f}",real['B'],real['C'],real['D'],real['E'],'Alto (65-75)%' if r['T']==1 else 'Bajo (55-65)%'])
hdr=['orden_corrida','orden_estandar','A','B','C','D','E','T','A_%grasa','B_rpm','C_%apertura','D_C','E_l_min','T_almidon']
with open('talleres/taller-01-fabrica-concentrado/codigo/matriz_aleatorizada.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(hdr); w.writerows(out)
print('semilla',SEMILLA); print(*hdr,sep=' | ')
for o in out: print(*o,sep=' | ')
print('T alto en primeras 16 corridas:',sum(1 for o in out[:16] if o[7]==1),'| B=60 en primeras 16:',sum(1 for o in out[:16] if o[3]==1))
