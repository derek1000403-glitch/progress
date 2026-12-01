# helper: apply exact one-time replacements;  usage in scripts:  from sub import sub; sub('08', old, new)
import io
LOG = []
def sub(n, old, new, cnt=1):
    fn = f'specs{n}.py' if len(str(n)) <= 2 else n
    s = open(fn).read()
    c = s.count(old)
    assert c == cnt, f'{fn}: expected {cnt} got {c} for: {old[:80]}'
    open(fn, 'w').write(s.replace(old, new)); LOG.append((fn, old[:40]))
