# usage: python3 repl.py NN Dk fx/NN_Dk.py   → replace figure lines + S.append(D(T + 'Dk' ...)) statement
import sys, re
def repl(n, dk, new):
    fn = f'specs{n}.py'; s = open(fn).read(); L = s.split('\n')
    i = next(j for j, l in enumerate(L) if l.startswith("S.append(D(T + '%s'," % dk))
    # statement end: following lines that start with a space
    e = i
    while e + 1 < len(L) and L[e + 1].startswith(' '): e += 1
    # figure start: last line starting with 'f = ' or 'f=' before i (but after previous S.append statement end)
    k = i
    for j in range(i - 1, -1, -1):
        if L[j].startswith('S.append(') or (L[j].startswith(' ') and j < i - 1 and not L[j + 1].startswith(' ') and False): break
        if L[j].startswith('f = ') or L[j].startswith('f='): k = j; break
    newl = new.rstrip('\n').split('\n')
    L[k:e + 1] = newl
    open(fn, 'w').write('\n'.join(L)); print('replaced', fn, dk, 'lines', k + 1, '-', e + 1, '→', len(newl))
if __name__ == '__main__':
    repl(sys.argv[1], sys.argv[2], open(sys.argv[3]).read())
