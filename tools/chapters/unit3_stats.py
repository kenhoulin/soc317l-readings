"""Shared arithmetic for the Unit 3 chapters (ch13 to ch19): t, F and chi-square tail areas, t tests,
one-way ANOVA, correlation and regression. Not a chapter module. Standard library only.
Excel names for the same numbers are given beside each function."""
import math

from unit2_plot import mean, sd


def _betacf(a, b, x):
    tiny = 1e-300
    c, d = 1.0, 1.0 - (a + b) * x / (a + 1)
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 1000):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                    -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1.0 + num * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + num / c
            c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1) < 1e-15:
            return h
    raise ArithmeticError("incomplete beta did not converge")


def betai(a, b, x):
    """Regularized incomplete beta function."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    return front * _betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - front * _betacf(b, a, 1 - x) / b


def t2(t, df):
    """Two-tailed p: T.DIST.2T(ABS(t), df)."""
    return betai(df / 2, 0.5, df / (df + t * t))


def t_right(t, df):
    """T.DIST.RT(t, df)."""
    return t2(t, df) / 2 if t >= 0 else 1 - t2(t, df) / 2


def t_crit(alpha, df):
    """T.INV.2T(alpha, df)."""
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t2(mid, df) > alpha else (lo, mid)
    return (lo + hi) / 2


def t_pdf(x, df):
    return math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi) * (1 + x * x / df) ** (-(df + 1) / 2)


def f_right(F, d1, d2):
    """F.DIST.RT(F, d1, d2)."""
    return betai(d2 / 2, d1 / 2, d2 / (d2 + d1 * F))


def f_pdf(x, d1, d2):
    if x <= 0:
        return 0.0
    lb = math.lgamma(d1 / 2) + math.lgamma(d2 / 2) - math.lgamma((d1 + d2) / 2)
    return math.exp(d1 / 2 * math.log(d1 / d2) + (d1 / 2 - 1) * math.log(x) - (d1 + d2) / 2 * math.log1p(d1 * x / d2) - lb)


def f_crit(alpha, d1, d2):
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f_right(mid, d1, d2) > alpha else (lo, mid)
    return (lo + hi) / 2


def chi_right(x, df):
    """CHISQ.DIST.RT(x, df): the upper regularized incomplete gamma function."""
    a, x = df / 2, x / 2
    if x <= 0:
        return 1.0
    front = math.exp(-x + a * math.log(x) - math.lgamma(a))
    if x < a + 1:
        term = total = 1 / a
        n = a
        while term > total * 1e-16:
            n += 1
            term *= x / n
            total += term
        return 1 - front * total
    b = x + 1 - a
    c, d = 1e300, 1 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = 1 / (an * d + b)
        c = b + an / c
        h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return front * h


def chi_pdf(x, df):
    return 0.0 if x <= 0 else math.exp((df / 2 - 1) * math.log(x) - x / 2 - df / 2 * math.log(2) - math.lgamma(df / 2))


def chi_crit(alpha, df):
    """CHISQ.INV.RT(alpha, df)."""
    lo, hi = 0.0, 5000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if chi_right(mid, df) > alpha else (lo, mid)
    return (lo + hi) / 2


def t_two(a, b):
    """T.TEST(a, b, 2, 2) and its parts, plus the type 3 (Welch) p value and Cohen's d."""
    n1, n2, m1, m2, s1, s2 = len(a), len(b), mean(a), mean(b), sd(a), sd(b)
    return t_summary(m1, s1, n1, m2, s2, n2)


def t_summary(m1, s1, n1, m2, s2, n2):
    df = n1 + n2 - 2
    sp = math.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df)
    se = sp * math.sqrt(1 / n1 + 1 / n2)
    v1, v2 = s1 ** 2 / n1, s2 ** 2 / n2
    t = (m1 - m2) / se
    tw, dfw = (m1 - m2) / math.sqrt(v1 + v2), (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))
    return {"n1": n1, "n2": n2, "m1": m1, "m2": m2, "s1": s1, "s2": s2, "gap": m1 - m2, "se": se, "t": t, "df": df, "p": t2(t, df),
            "pw": t2(tw, dfw), "dfw": dfw, "sp": sp, "d": (m1 - m2) / sp}


def t_one(v, mu0=0.0):
    """One-sample t test. On the changes x - y it is the paired test: T.TEST(x, y, 2, 1)."""
    n, m, s = len(v), mean(v), sd(v)
    se = s / math.sqrt(n)
    t = (m - mu0) / se
    return {"n": n, "m": m, "s": s, "se": se, "t": t, "df": n - 1, "p": t2(t, n - 1), "d": (m - mu0) / s}


def anova(groups):
    """Anova: Single Factor."""
    allv = [x for g in groups for x in g]
    gm, k, n = mean(allv), len(groups), len(allv)
    ssb = sum(len(g) * (mean(g) - gm) ** 2 for g in groups)
    ssw = sum((x - mean(g)) ** 2 for g in groups for x in g)
    msb, msw = ssb / (k - 1), ssw / (n - k)
    F = msb / msw
    return {"k": k, "n": n, "gm": gm, "ssb": ssb, "ssw": ssw, "sst": ssb + ssw, "msb": msb, "msw": msw, "df1": k - 1, "df2": n - k,
            "F": F, "p": f_right(F, k - 1, n - k), "crit": f_crit(0.05, k - 1, n - k), "eta2": ssb / (ssb + ssw)}


def corr(x, y):
    """CORREL and the test of the correlation."""
    mx, my, n = mean(x), mean(y), len(x)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    r = sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return dict(r_test(r, n), r=r)


def r_test(r, n):
    t = r * math.sqrt(n - 2) / math.sqrt(1 - r * r)
    return {"r": r, "n": n, "df": n - 2, "t": t, "p": t2(t, n - 2)}


def _inverse(m):
    k = len(m)
    a = [list(map(float, r)) + [float(i == j) for j in range(k)] for i, r in enumerate(m)]
    for i in range(k):
        piv = max(range(i, k), key=lambda r: abs(a[r][i]))
        a[i], a[piv] = a[piv], a[i]
        a[i] = [v / a[i][i] for v in a[i]]
        for r in range(k):
            if r != i:
                a[r] = [v - a[r][i] * w for v, w in zip(a[r], a[i])]
    return [r[k:] for r in a]


def ols(y, *xs):
    """Regression (Data Analysis ToolPak). b[0] is the intercept. X is centered first, for accuracy."""
    n, k = len(y), len(xs)
    mx, my = [mean(x) for x in xs], mean(y)
    c = [[v - m for v in x] for x, m in zip(xs, mx)]
    cy = [v - my for v in y]
    inv = _inverse([[sum(p * q for p, q in zip(a, b)) for b in c] for a in c])
    xy = [sum(p * q for p, q in zip(a, cy)) for a in c]
    slopes = [sum(p * q for p, q in zip(row, xy)) for row in inv]
    b0 = my - sum(s * m for s, m in zip(slopes, mx))
    fit = [b0 + sum(s * x[i] for s, x in zip(slopes, xs)) for i in range(n)]
    res = [a - b for a, b in zip(y, fit)]
    sse, sst, df = sum(e * e for e in res), sum(v * v for v in cy), n - k - 1
    s2 = sse / df
    se = [math.sqrt(s2 * (1 / n + sum(mx[i] * inv[i][j] * mx[j] for i in range(k) for j in range(k))))] + [math.sqrt(s2 * inv[i][i]) for i in range(k)]
    b = [b0] + slopes
    t = [p / q for p, q in zip(b, se)]
    F = (sst - sse) / k / s2
    return {"b": b, "se": se, "t": t, "p": [t2(v, df) for v in t], "n": n, "df": df, "r2": 1 - sse / sst, "adj": 1 - s2 / (sst / (n - 1)),
            "s": math.sqrt(s2), "sse": sse, "sst": sst, "fit": fit, "res": res, "F": F, "pF": f_right(F, k, df)}


def chi_fit(obs, exp=None):
    """Chi-square goodness of fit: CHISQ.TEST(observed, expected)."""
    n, k = sum(obs), len(obs)
    exp = exp or [n / k] * k
    parts = [(o - e) ** 2 / e for o, e in zip(obs, exp)]
    x = sum(parts)
    return {"n": n, "exp": exp, "parts": parts, "chi": x, "df": k - 1, "p": chi_right(x, k - 1)}


def chi_table(rows):
    """Chi-square test of a crosstab."""
    rt, ct = [sum(r) for r in rows], [sum(c) for c in zip(*rows)]
    n = sum(rt)
    exp = [[a * b / n for b in ct] for a in rt]
    parts = [[(o - e) ** 2 / e for o, e in zip(r, er)] for r, er in zip(rows, exp)]
    x, df = sum(map(sum, parts)), (len(rt) - 1) * (len(ct) - 1)
    return {"n": n, "rt": rt, "ct": ct, "exp": exp, "parts": parts, "chi": x, "df": df, "p": chi_right(x, df),
            "v": math.sqrt(x / (n * min(len(rt) - 1, len(ct) - 1)))}


def sci(p, digits=2):
    """A p value as Excel prints it when it is tiny, such as 2.7E-07, with this many significant digits."""
    m, e = f"{p:.{digits - 1}e}".split("e")
    return f"{m}E{int(e):+03d}".replace("+", "").replace("-", "\u2212")
