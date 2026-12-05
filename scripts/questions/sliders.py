"""Slider ends for log questions, per docs/content.md: round ends (1, 2, 5 x 10^k), A puts the answer 25-45% along,
B 55-85% (or the other way round, seeded by id), A tighter than B or vice versa. Usage: from sliders import log_ends"""
import math, random
def ends():
    return [m * 10**k for k in range(0, 16) for m in (1, 2, 5)]
def frac(a, lo, hi): return (math.log10(a) - math.log10(lo)) / (math.log10(hi) - math.log10(lo))
def log_ends(qid, answer):
    r = random.Random(qid); E = ends(); flip = r.random() < 0.5
    def pick(fr, spans):
        best = None
        for lo in E:
            for hi in E:
                if hi <= lo or not (lo < answer < hi): continue
                s = math.log10(hi / lo)
                if not (spans[0] <= s <= spans[1]): continue
                f = frac(answer, lo, hi)
                if fr[0] <= f <= fr[1]:
                    score = abs(f - sum(fr) / 2) + r.random() * 0.05
                    if best is None or score < best[0]: best = (score, lo, hi)
        if best: return best[1], best[2]
        # Small answers can't always meet the target: widen the window towards the other side, then the spans.
        wider = (max(0.08, fr[0] - 0.12), min(0.92, fr[1] + 0.12))
        if wider != fr: return pick(wider, spans)
        return pick(fr, (1, spans[1] + 1))
    a = pick((0.25, 0.45) if not flip else (0.55, 0.8), (1.7, 2.7))
    b = pick((0.55, 0.85) if not flip else (0.2, 0.42), (2.5, 3.5))
    return {"min": a[0], "max": a[1], "minB": b[0], "maxB": b[1]}
