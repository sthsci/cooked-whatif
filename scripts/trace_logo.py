"""Turn a small picture of a word logo into a sharp SVG: python3 -I scripts/trace_logo.py picture.png out.svg "Title"
Used for Imperial's old logo. Outlines are read from the soft edges of the picture (to a fraction of a pixel), split at the corners
of the letters, and each piece is fitted with cubic curves (Schneider's method). Every shape keeps the colour it has in the picture."""
import sys
import numpy as np
from PIL import Image
from skimage.measure import find_contours

TOL = .13                                                    # how far a curve may stray from the outline, in pixels of the picture

def bez(p, t): t = t[:, None]; return (1-t)**3*p[0] + 3*t*(1-t)**2*p[1] + 3*t*t*(1-t)*p[2] + t**3*p[3]
unit = lambda v: v / (np.hypot(*v) or 1)

def fit(d, t1, t2, out, depth=0):
    n = len(d); L = np.hypot(*(d[-1] - d[0]))
    if n < 3 or depth > 12: out.append((d[0], d[0] + t1*L/3, d[-1] + t2*L/3, d[-1])); return
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(d, axis=0).T))]; u = s / s[-1]
    for _ in range(12):
        b0, b1, b2, b3 = (1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3
        A = np.stack([np.outer(b1, t1), np.outer(b2, t2)], 1); r = d - np.outer(b0+b1, d[0]) - np.outer(b2+b3, d[-1])
        C = np.einsum('nik,njk->ij', A, A); X = np.einsum('nik,nk->i', A, r)
        try: a1, a2 = np.linalg.solve(C, X)
        except np.linalg.LinAlgError: a1 = a2 = 0
        if min(a1, a2) < 1e-3*L or max(a1, a2) > 3*L: a1 = a2 = L/3
        p = np.array([d[0], d[0] + t1*a1, d[-1] + t2*a2, d[-1]]); q = bez(p, u); e = np.hypot(*(q - d).T)
        if e.max() < TOL: out.append(tuple(p)); return
        d1 = 3*(p[1:] - p[:-1]); d2 = 2*(d1[1:] - d1[:-1]); v = u[:, None]
        q1 = (1-v)**2*d1[0] + 2*v*(1-v)*d1[1] + v*v*d1[2]; q2 = (1-v)*d2[0] + v*d2[1]
        den = (q1**2).sum(1) + ((q - d)*q2).sum(1); u = np.clip(u - np.where(np.abs(den) > 1e-9, ((q - d)*q1).sum(1)/den, 0), 0, 1); u[0], u[-1] = 0, 1
        if (np.diff(u) <= 0).any(): u = s / s[-1]; break
    k = int(np.clip(e.argmax(), 1, n-2)); m = unit(d[max(0, k-2)] - d[min(n-1, k+2)])
    fit(d[:k+1], t1, m, out, depth+1); fit(d[k:], -m, t2, out, depth+1)

def smooth(g, w=(.05, .12, .2, .26, .2, .12, .05)):           # takes the small steps of the pixels out of a round side; its ends stay
    if len(g) < 9: return g
    q = np.r_[2*g[0] - g[3:0:-1], g, 2*g[-1] - g[-2:-5:-1]]; o = np.stack([np.convolve(q[:, k], np.array(w)/sum(w), 'valid') for k in (0, 1)], 1); o[0], o[-1] = g[0], g[-1]; return o

def corners(c, r=3.2, bend=38):
    n = len(c); s = np.hypot(*(np.roll(c, -1, 0) - c).T); step = max(2, round(r / s.mean()))
    a, b = np.roll(c, step, 0), np.roll(c, -step, 0); v, w = c - a, b - c
    turn = np.degrees(np.abs(np.arctan2(v[:, 0]*w[:, 1] - v[:, 1]*w[:, 0], (v*w).sum(1))))
    return [i for i in range(n) if turn[i] > bend and turn[i] == max(turn[(i+j) % n] for j in range(-step, step+1))]


def main(src, dst, title):
    im = np.asarray(Image.open(src).convert('RGBA')).astype(float); al = np.pad(im[:, :, 3]/255, 2); rgb = np.pad(im[:, :, :3], ((2, 2), (2, 2), (0, 0)))
    ys, xs = np.where(al > .5); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max()+1, ys.max()+1; groups = {}
    for c in find_contours(al, .5):
        if len(c) < 12: continue
        c = c[:-1, ::-1] + .5; X, Y = c.T; box = np.zeros_like(al, bool)
        yy, xx = np.mgrid[int(Y.min())-1:int(Y.max())+3, int(X.min())-1:int(X.max())+3]; ok = al[yy, xx] > .98
        near = [(np.hypot(X - x - .5, Y - y - .5).min(), y, x) for y, x in zip(yy[ok], xx[ok])]; near.sort(); col = np.median([rgb[y, x] for _, y, x in near[:40]], 0)
        key = next((k for k in groups if np.abs(np.array(k) - col).max() < 12), tuple(col)); groups.setdefault(key, []).append(c)
    f = 800 / (x1 - x0); P = lambda p: f'{(p[0]-x0)*f:.2f},{(p[1]-y0)*f:.2f}'; body = []
    for col, cs in sorted(groups.items()):
        path = ''
        for c in cs:
            k = corners(c); parts = []
            if len(k) < 2:                                                   # no corners: one closed, round line
                g = smooth(np.r_[c[-13:], c, c[:14]])[13:-13]; g[-1] = g[0]; t = unit(g[1] - g[-2]); h = len(g)//2; m = unit(g[h+1] - g[h-1]); out = []
                fit(g[:h+1], t, -m, out); fit(g[h:], m, -t, out); path += 'M' + P(g[0]) + ''.join('C' + ' '.join(map(P, o[1:])) for o in out) + 'Z'; continue
            for i, a in enumerate(k):
                b = k[(i+1) % len(k)]; seg = c[a:b+1] if b > a else np.r_[c[a:], c[:b+1]]
                parts.append(seg)
            # corners of the letters are sharp, but soft pixels round them off: leave out what lies near a corner and let the two sides meet
            cut = [min(5, max(1, (len(s)-3)//3)) for s in parts]; tip = []
            def side(q, end, m):                                             # a line through the part of a side next to its corner
                g = q[::-1] if end else q; g = g[m:m+7]; mid = g.mean(0); v = np.linalg.svd(g - mid)[2][0]; return mid, v
            for i, s in enumerate(parts):
                p = c[k[i]]
                if True:
                    (m1, v1), (m2, v2) = side(parts[i-1], True, cut[i-1]), side(s, False, cut[i]); M = np.array([v1, -v2]).T
                    if abs(np.linalg.det(M)) > .3:
                        z = m1 + np.linalg.solve(M, m2 - m1)[0]*v1
                        if np.hypot(*(z - p)) < 2.4: p = z
                tip.append(p)
            path += 'M' + P(tip[0])
            for i, s in enumerate(parts):
                e = tip[(i+1) % len(parts)]; g = np.r_[[tip[i]], s[cut[i]:len(s)-cut[i]], [e]]
                line = e - tip[i]; L = np.hypot(*line) or 1; off = np.abs((g[:, 0]-tip[i][0])*line[1] - (g[:, 1]-tip[i][1])*line[0]) / L
                if off.max() < .22: path += 'L' + P(e); continue
                g = smooth(g)
                j = min(6, len(g)-1); out = []; fit(g, unit(g[j]-g[0]), unit(g[-1-j]-g[-1]), out)
                path += ''.join('C' + ' '.join(map(P, o[1:])) for o in out)
            path += 'Z'
        body.append(f'<path fill="#{"".join(f"{round(v):02x}" for v in col)}" fill-rule="evenodd" d="{path}"/>')
    open(dst, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {(y1-y0)*f:.0f}"><title>{title}</title>' + ''.join(body) + '</svg>\n')
    print(dst, {k: len(v) for k, v in groups.items()}, f'{(y1-y0)*f:.0f} high')

if __name__ == '__main__': main(*sys.argv[1:4])
