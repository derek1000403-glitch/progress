import re,sys,glob
VAGUE={'','代入','整理','組回來','化簡','積分','微分','聯立','代回','移項','展開','合併','解','相加','相減','結果'}
tot=0
for f in sorted(glob.glob('specs*.py')):
    n=int(re.findall(r'\d+',f)[0])
    pass
    s=open(f).read()
    hits=[]
    for m in re.finditer(r"\bN\('([a-z]+\d+)',\s*'[a-z]+',\s*'((?:[^'\\]|\\.)*)'",s):
        h=m.group(2)
        if h.strip() in VAGUE or len(re.sub(r'\$[^$]*\$','X',h))<=3: hits.append((m.group(1),h))
    tot+=len(hits)
    print(f,len(hits),hits[:8])
print('total',tot)
