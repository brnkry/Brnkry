import sys,subprocess,re,html
pdf,page=sys.argv[1],int(sys.argv[2])
x=subprocess.run(['pdftotext','-bbox-layout','-f',str(page),'-l',str(page),pdf,'-'],capture_output=True,text=True).stdout
pw=float(re.search(r'<page width="([\d.]+)" height="([\d.]+)"',x).group(1));ph=float(re.search(r'<page width="([\d.]+)" height="([\d.]+)"',x).group(2))
out=[]
for m in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>',x,re.S):
    words=[]
    for w in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',m.group(5)):
        words.append((float(w.group(1))/pw,float(w.group(2))/ph,float(w.group(3))/pw,float(w.group(4))/ph,html.unescape(w.group(5))))
    out.append(words)
import json
if len(sys.argv)>3: json.dump(out,open(sys.argv[3],'w'))
for i,l in enumerate(out): print(i,' '.join(w[4] for w in l)[:90])
