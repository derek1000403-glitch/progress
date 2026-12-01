import re,sys,json
# usage: python3 patchh.py specsXX.py patch.json   ; patch: {"n":{id:hand}, "e":{"a>b":label}}
f=sys.argv[1]; P=json.load(open(sys.argv[2]))
s=open(f).read(); miss=[]
def esc(h): return h.replace('\\','\\\\').replace("'","\\'")
for i,h in P.get('n',{}).items():
    pat=re.compile(r"(\b(?:N|L|RS)\('"+i+r"',\s*(?:'[a-z]+',\s*)?)'((?:[^'\\]|\\.)*)'")
    s2,k=pat.subn(lambda m: m.group(1)+"'"+esc(h)+"'",s,count=1)
    if not k: miss.append(i)
    s=s2
for ab,lab in P.get('e',{}).items():
    a,b=ab.split('>')
    pat=re.compile(r"\['"+a+r"', '"+b+r"', '([a-z]+)'(?:, '((?:[^'\\]|\\.)*)')?")
    s2,k=pat.subn(lambda m: "['"+a+"', '"+b+"', '"+m.group(1)+"', '"+esc(lab)+"'",s,count=1)
    if not k: miss.append(ab)
    s=s2
open(f,'w').write(s); print(f,'miss',miss)
