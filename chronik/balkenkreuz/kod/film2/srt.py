"""Untertitel DE und EN aus untertitel/zeilen.txt (DE|EN) und den Wortzeiten: python3 srt.py"""
import json,re,os,difflib,textwrap
B='/tmp/claude-0/s/732440802147/scratchpad/bk/ses/dub/'; U=os.path.dirname(os.path.abspath(__file__))+'/../../untertitel/'; S=U+'../script_de.txt'
W=[w for k in range(4) for w in json.load(open(B+f'de_{k}.json'))]; n=lambda s:re.sub(r'[^0-9a-zäöüßé]','',s.lower())
A=''; T=[]
for w in W: c=n(w[0]); A+=c; T+=[(w[1],w[2])]*len(c)
Z=[l.rstrip('\n').split('|') for l in open(U+'zeilen.txt') if l.strip()]; assert n(''.join(z[0] for z in Z))==n(open(S).read()),'Text weicht vom Skript ab'
C=''.join(n(z[0]) for z in Z); M={}
for a,b,l in difflib.SequenceMatcher(None,C,A,False).get_matching_blocks(): M.update({a+i:b+i for i in range(l)})
p=0; R=[]
for z in Z:
    L=len(n(z[0])); i=next(k for k in range(p,p+L) if k in M); j=next(k for k in range(p+L-1,p-1,-1) if k in M); R.append([T[M[i]][0],T[M[j]][1]]); p+=L
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
for sp,datei in ((0,'captions.de_DE.srt'),(1,'captions.en_US.srt')):
    o=''
    for k,(z,(a,b)) in enumerate(zip(Z,R)):
        e=min(max(b+.25,a+1.1),R[k+1][0]-.04 if k+1<len(R) else 299.9); t=z[sp]; t='\n'.join(textwrap.wrap(t,max(26,len(t)//2+6))) if len(t)>44 else t; o+=f'{k+1}\n{f(a)} --> {f(e)}\n{t}\n\n'; assert t.count('\n')<2 and '—' not in t and '–' not in t,t
        if len(z[sp])/(e-a)>21: print(sp,k+1,round(len(z[sp])/(e-a),1),z[sp])
    open(U+datei,'w').write(o)
print(len(Z),'Zeilen, Beginn',R[0],'Ende',R[-1], 'Treffer',round(len(M)/len(C),4))
