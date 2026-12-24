import json,re,difflib
W=[]
for i in range(4):
    for w in json.load(open(f'w{i}.json')):
        if i*90+(.0 if i==0 else 1)<=w[1]<(i+1)*90+1: W.append(w)
T=open('/home/user/Brnkry/chronik/panzeruniform/script_de.txt').read().split();n=lambda s:re.sub(r'[^\wäöüß]','',s.lower())
a=[n(x) for x in T];b=[n(x[0]) for x in W];sm=difflib.SequenceMatcher(None,a,b,autojunk=False);t=[None]*len(T)
for o,i0,i1,j0,j1 in sm.get_opcodes():
    if o=='equal':
        for k in range(i1-i0):t[i0+k]=W[j0+k][1:]
    else:print(o,'|',' '.join(T[i0:i1]),'|',' '.join(x[0] for x in W[j0:j1]))
print('eslesen',sum(x is not None for x in t),len(T))
s=0
for i,x in enumerate(T):
    if x[-1] in '.!?' and not re.fullmatch(r'\d+\.',x) or i==len(T)-1:
        q=[y for y in t[s:i+1] if y];print('%6.1f %5.1f  %s'%(q[0][0],q[-1][1]-q[0][0],' '.join(T[s:i+1])));s=i+1
