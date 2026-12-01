import re,sys
s=open(sys.argv[1]).read()
for part in re.split(r"(?=S\.append\(D\()",s)[1:]:
    t=re.search(r"D\(T \+ '(D\d+)', '((?:[^'\\]|\\.)*)'",part)
    if not t: t=re.search(r"D\('([^']*)', '((?:[^'\\]|\\.)*)'",part)
    print('##',t.group(1),t.group(2)[:40] if t else '')
    for m in re.finditer(r"\b(L|N|A|RS)\('([a-z]+\d+)',\s*(?:'[a-z]+',\s*)?((?:r?'(?:[^'\\]|\\.)*'\s*,?\s*){1,2})",part):
        kind,i,rest=m.groups()
        strs=re.findall(r"r?'((?:[^'\\]|\\.)*)'",rest)
        if kind=='A': print(f" {i} A: {strs[0][:70]}")
        else:
            h=strs[0] if strs else ''; fm=strs[1] if len(strs)>1 else ''
            print(f" {i} {kind} [{h}] {fm[:60]}")
    for e in re.findall(r"\['([a-z]+\d+)', '([a-z]+\d+)', '[a-z]+'(?:, '((?:[^'\\]|\\.)*)')?",part):
        if e[2]: print(f"   e {e[0]}>{e[1]}: {e[2]}")
