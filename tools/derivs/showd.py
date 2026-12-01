import re,sys
def show(n,ds):
    s=open(f'specs{n}.py').read()
    parts=re.split(r"(?=\nS\.append\(D\()",s)
    # prefix (helpers)
    for p in parts[1:]:
        m=re.search(r"D\(T \+ '(D\d+)'",p)
        if m and m.group(1) in ds:
            # include the figure-building lines that precede (they're at the end of previous part)
            i=parts.index(p); prev=parts[i-1]
            figl=prev.rstrip().split('\n')
            # take trailing lines of prev starting from last line beginning with 'f = '
            k=max([j for j,l in enumerate(figl) if l.startswith('f = ') or l.startswith('f=')] or [len(figl)])
            print(f'===== {n} {m.group(1)}'); print('\n'.join(figl[k:])); 
            body=p.split('\n')
            # body up to before next fig lines
            kk=max([j for j,l in enumerate(body) if l.startswith('f = ')] or [len(body)])
            print('\n'.join(body[:kk]).strip()); print()
if __name__=='__main__':
    args=sys.argv[1:]
    for a in args:
        n,ds=a.split(':'); show(n,ds.split(','))
