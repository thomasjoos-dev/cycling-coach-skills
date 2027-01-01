#!/usr/bin/env python3
"""Rider profile: works out the rider type and draws the profile as an A4 PDF.

  python3 rider_profile.py types DATA.json            rider type from the "power" part of the data
  python3 rider_profile.py form DATA.json             expected fitness, fatigue and form on the goals, from the "form" part
  python3 rider_profile.py build DATA.json OUT.pdf    the document (OUT.html next to it when no browser is found)

Only the Python standard library. The PDF comes from Chrome, Edge or Chromium.
Nothing is sent anywhere. example.json shows every kind of block.
"""
import base64
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLUE, SKY, DEEP, VIOLET, GRID, WEB = '#1E45A6', '#779FFF', '#0D0451', '#5A55F4', '#E9ECEF', '#C9D3EA'
PAGE_HEIGHT = 956  # px: A4 minus the page margins


class DataError(Exception):
    pass


# ---------------------------------------------------------------- rider type
# How well each type suits the rider, compared with the rider's own 20 minutes.
# Limits and weights are our own estimates; the exponent for body mass is the
# difference between steep (about 0.89) and flat (about 0.37) riding in
# Horvath and Andersson, Front. Sports Act. Living 2025.
LIMITS = {'sprint': (2.8, 5.0), 'attack': (1.5, 2.2), 'short_climb': (1.10, 1.30), 'long': (0.88, 0.96), 'light': (0.85, 1.10)}
REFERENCE_KG = {'m': 75, 'f': 62, None: 69}
MASS_EXPONENT = 0.52
TYPES = ('rouleur', 'time_trialist', 'sprinter', 'puncheur', 'climber')
WEIGHTS = {
    'rouleur': {'steady': .5, 'durable': .3, 'flat': .2},
    'time_trialist': {'steady': .5, 'long': .3, 'flat': .2},
    'sprinter': {'sprint': .7, 'attack': .3},
    'puncheur': {'attack': .4, 'short_climb': .3, 'light': .3},
    'climber': {'light': .7, 'steady': .3},
}
CLOSE = 0.10  # two types this near each other are named together


def number(data, key, required=True):
    value = data.get(key)
    if value is None:
        if required:
            raise DataError(f'power.{key} is missing: leave the rider type out of the document')
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise DataError(f'power.{key} must be a number above 0')
    return value


def durable(power):
    """1 strong, 0.5 average, 0 weak, None unknown. Late in the ride first, then day 1 against the last day."""
    loss = power.get('late_loss_pct') if (power.get('late_loss_rides') or 0) >= 3 else None
    if loss is None:
        loss = power.get('multi_day_loss_pct')
    if loss is None:
        return None
    return 1.0 if loss < 5 else 0.5 if loss <= 10 else 0.0


def blocks(power):
    p5s, p1, p5, p20 = (number(power, k) for k in ('5s', '1min', '5min', '20min'))
    p60, kg = number(power, '60min', False), number(power, 'kg')
    curve = [p for p in (p5s, p1, p5, p20, p60) if p]
    if any(a < b for a, b in zip(curve, curve[1:])):
        raise DataError('power: a longer duration is higher than a shorter one; check the values')
    sex = power.get('sex')
    if sex not in REFERENCE_KG:
        raise DataError('power.sex must be "m", "f" or left out')
    raw = {'sprint': p5s / p20, 'attack': p1 / p20, 'short_climb': p5 / p20,
           'long': p60 / p20 if p60 else None, 'light': (REFERENCE_KG[sex] / kg) ** MASS_EXPONENT}
    out = {k: None if v is None else min(1, max(0, (v - LIMITS[k][0]) / (LIMITS[k][1] - LIMITS[k][0]))) for k, v in raw.items()}
    out.update(steady=1 - out['short_climb'], flat=1 - out['light'], durable=durable(power))
    return out


def rider_type(power):
    b = blocks(power)
    score = {}
    for name in TYPES:
        score[name] = sum((.5 if b[k] is None else b[k]) * w for k, w in WEIGHTS[name].items())  # unknown counts as average
    score['all_rounder'] = 1 - (max(score.values()) - min(score.values()))
    return score


def verdict(power):
    score = rider_type(power)
    order = sorted(TYPES, key=score.get, reverse=True)
    best = [t for t in order if score[order[0]] - score[t] <= CLOSE]
    return {'fits_best': best if len(best) < 4 else ['all_rounder'], 'missing': [k for k, v in blocks(power).items() if v is None]}


# ---------------------------------------------------------- fitness and form
def step(fitness, fatigue, load):
    return fitness * .976 + load * .024, fatigue * .867 + load * .133


def last_day(plan):
    """done: the last 8 completed days, [date, load, fitness, fatigue at the end of that day]. Checks that our sum gives
    the same values over the last 7 of them, and returns the last day."""
    done = rows(plan, 'done', 4, 'form')
    days = [day(r[0], 'form') for r in done]
    for i in (1, 2, 3):
        values(done, i, 'form')
    if len(done) != 8 or days != list(range(days[0], days[0] + 8)):
        raise DataError('form: "done" holds the last 8 completed days in a row, rest days with load 0')
    now = done[0][2:]
    for row in done[1:]:
        now = step(*now, row[1])
    if any(abs(a - b) > 1 for a, b in zip(now, done[-1][2:])):
        raise DataError(f'form: the sum over the last 7 days gives fitness {now[0]:.1f} and fatigue {now[1]:.1f}, the data says '
                        f'{done[-1][2]} and {done[-1][3]}. Check the loads; still more than 1 point apart: leave the page out')
    return days[-1], *done[-1][2:]


def mornings(plan):
    """Fitness and fatigue on every morning from the day after the last completed day up to the last goal: the state at
    the end of the day before. loads: [date, load, low, high].
    Gives {day number: (fitness, fatigue, form with the low loads, form with the high loads)}."""
    first, fitness, fatigue = last_day(plan)
    per_day = {}
    for row in rows(plan, 'loads', 4, 'form'):
        d = day(row[0], 'form')
        for i in (1, 2, 3):
            values([row], i, 'form')
        if d <= first or not row[2] <= row[1] <= row[3]:
            raise DataError(f'form: {row[0]}: a load comes after the last completed day, with low <= load <= high')
        per_day[d] = [a + c for a, c in zip(per_day.get(d, (0, 0, 0)), row[1:])]
    last = max(day(g[0], 'form') for g in rows(plan, 'goals', 2, 'form'))
    if last <= first + 7:
        raise DataError('form: the last goal is at least 8 days after the last completed day')
    state, out = [[fitness, fatigue] for _ in range(3)], {}
    for d in range(first + 1, last + 1):
        out[d] = (*state[0], state[1][0] - state[1][1], state[2][0] - state[2][1])
        state = [step(*s, x) for s, x in zip(state, per_day.get(d, (0, 0, 0)))]
    return out


def outlook(plan):
    values = mornings(plan)
    show = lambda d: {'date': date.fromordinal(d).isoformat(), 'fitness': round(values[d][0]), 'fatigue': round(values[d][1]),
                      'form': round(values[d][0] - values[d][1]), 'form_range': sorted(round(v) for v in values[d][2:])}
    goals = [(day(g[0], 'form'), g[1]) for g in plan['goals']]
    if any(d not in values for d, _ in goals):
        raise DataError('form: a goal comes after the last completed day')
    return {'first': show(min(values)), 'goals': [{'name': n, **show(d)} for d, n in goals],
            'highest_fitness': show(max(values, key=lambda d: values[d][0])), 'lowest_form': show(min(values, key=lambda d: values[d][0] - values[d][1]))}


# ------------------------------------------------------------------- drawing
LABELS = {
    'en': {'decimal': '.', 'thousands': ',', 'of': 'of', 'best': 'Best',
           'form': ['Fitness', 'Fatigue', 'Form: above 0 fresh, below 0 tired'],
           'months': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], 'types': {
        'rouleur': ['Rouleur', 'A long, steady pace'], 'time_trialist': ['Time trialist', 'Long and hard, alone'],
        'sprinter': ['Sprinter', 'A peak of a few seconds'], 'puncheur': ['Puncheur', 'Short, steep hills'],
        'climber': ['Climber', 'Long climbs'], 'all_rounder': ['All-rounder', 'Solid everywhere']}},
    'nl': {'decimal': ',', 'thousands': '.', 'of': 'van', 'best': 'Beste',
           'form': ['Conditie', 'Vermoeidheid', 'Vorm: boven 0 fris, eronder moe'],
           'months': ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'], 'types': {
        'rouleur': ['Rouleur', 'Lang een stevig tempo'], 'time_trialist': ['Tijdrijder', 'Lang alleen hard rijden'],
        'sprinter': ['Sprinter', 'Piek van enkele seconden'], 'puncheur': ['Puncher', 'Korte, steile hellingen'],
        'climber': ['Klimmer', 'Lange beklimmingen'], 'all_rounder': ['Allrounder', 'Overal degelijk']}},
}


class Doc:
    def __init__(self, data):
        self.data = data
        lang = need(data, 'lang', 'data')
        self.labels = data.get('labels') or LABELS.get(lang)
        if not self.labels:
            raise DataError(f'no built-in labels for "{lang}": add "labels" to the data, built like LABELS["en"] in this script')

    def num(self, v):
        if isinstance(v, str):
            return v
        text = f'{Decimal(str(v)).quantize(Decimal("0.1"), ROUND_HALF_UP):,}'.removesuffix('.0') if isinstance(v, float) else f'{v:,}'
        return text.translate(str.maketrans({',': self.labels['thousands'], '.': self.labels['decimal']}))


def need(obj, key, where):
    if not isinstance(obj, dict) or obj.get(key) in (None, '', []):
        raise DataError(f'{where}: "{key}" is missing')
    return obj[key]


def rows(block, key, size, where, optional=0):
    items = need(block, key, where)
    for item in items:
        if not isinstance(item, list) or not size <= len(item) <= size + optional:
            raise DataError(f'{where}: each entry of "{key}" needs {size} values, got {item}')
    return items


def values(items, at, where):
    got = [i[at] for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 for v in got):
        raise DataError(f'{where}: values must be numbers of 0 or more')
    return got


def text(x, y, t, cls='', anchor='middle'):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}">{escape(str(t))}</text>'


def rect(x, y, w, h, fill):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{max(h, 0):.1f}" rx="3" fill="{fill}"/>'


def line(x1, y1, x2, y2, stroke=GRID, width=1):
    return f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{stroke}" stroke-width="{width}"/>'


def dot(x, y, r, fill, stroke='#fff'):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def svg(height, body, alt):
    return f'<svg viewBox="0 0 620 {height:.0f}" role="img" aria-label="{escape(alt, quote=True)}">{body}</svg>'


def ticks(top):
    step = 10 ** math.floor(math.log10(top)) if top > 0 else 1
    step = next(s for s in (step / 5, step / 2, step, step * 2) if top / s <= 4.5)
    return [int(i * step) if step >= 1 else i * step for i in range(int(top / step) + 1)]


def curve(doc, b, w):
    """points: [seconds, watts, label, use]; label and use only on the points to name."""
    pts = rows(b, 'points', 2, w, 2)
    watts = values(pts, 1, w)
    if len(pts) < 3 or any(a[0] >= c[0] for a, c in zip(pts, pts[1:])):
        raise DataError(f'{w}: at least 3 points, in order of duration')
    if any(a < c for a, c in zip(watts, watts[1:])):
        raise DataError(f'{w}: a longer duration is higher than a shorter one; check the values')
    top, lo, hi = max(watts) * 1.1, math.log(pts[0][0]), math.log(pts[-1][0])
    px = lambda s: 54 + (math.log(s) - lo) / (hi - lo) * 530
    py = lambda v: 290 - v / top * 260
    out = ''.join(line(54, py(t), 590, py(t)) + text(46, py(t) + 4, doc.num(t), 'm', 'end') for t in ticks(top))
    path = ' '.join(f'{px(p[0]):.1f},{py(p[1]):.1f}' for p in pts)
    out += f'<polygon points="54,290 {path} 584,290" fill="{BLUE}" opacity=".1"/><polyline points="{path}" fill="none" stroke="{BLUE}" stroke-width="2.5" stroke-linejoin="round"/>'
    for i, p in enumerate(pts):
        if len(p) < 3:
            continue
        x, y, a = px(p[0]), py(p[1]), 'start' if i == 0 else 'end' if i == len(pts) - 1 else 'middle'
        beside = a == 'middle' and pts[i - 1][1] > p[1] * 1.3  # steep line: keep the label off it
        out += dot(x, y, 5.5, BLUE) + text(x + (12 if i == 0 else 3 if beside else 0), y - (2 if i == 0 else 13), f'{doc.num(p[1])} W', 's', 'start' if beside else a)
        out += text(x, 310, p[2], 'm', a) + (text(x, 327, p[3], '', a) if len(p) > 3 else '')
    return svg(334, out, ', '.join(f'{p[2]} {p[1]} W' for p in pts if len(p) > 2))


def columns(doc, b, w):
    """items: [label, value, small text]; "highlight": index of the dark column."""
    items = rows(b, 'items', 2, w, 1)
    vals = values(items, 1, w)
    top, step = max(vals) * 1.05 or 1, 560 / len(items)
    wide, unit = min(80, step * .72), b.get('unit', '')
    out = line(30, 160, 600, 160, '#B8BCCB')
    for i, item in enumerate(items):
        x, h = 34 + i * step + step / 2, vals[i] / top * 130
        out += rect(x - wide / 2, 160 - h, wide, h, DEEP if i == b.get('highlight') else BLUE)
        out += text(x, 153 - h, f'{doc.num(item[1])} {unit}'.strip(), 's') + text(x, 178, item[0], '' if len(item) > 2 else 'm')
        out += text(x, 194, item[2], 'm') if len(item) > 2 else ''
    return svg(200 if any(len(i) > 2 for i in items) else 184, out, ', '.join(f'{i[0]} {i[1]} {unit}' for i in items))


def compare(doc, b, w):
    """series: two names; items: [label, earlier, now]."""
    items, names, unit = rows(b, 'items', 3, w), need(b, 'series', w), b.get('unit', '')
    if len(names) != 2:
        raise DataError(f'{w}: "series" needs two names')
    top = max(values(items, 1, w) + values(items, 2, w)) or 1
    gap = 34 + len(names[0]) * 7.5
    out = rect(96, 4, 11, 11, SKY) + text(113, 14, names[0], '', 'start') + rect(96 + gap, 4, 11, 11, BLUE) + text(113 + gap, 14, names[1], '', 'start')
    for i, (label, a, c) in enumerate(items):
        y = 30 + i * 48
        out += text(86, y + 22, label, '', 'end')
        for dy, v, fill, cls in ((0, a, SKY, ''), (18, c, BLUE, 's')):
            out += rect(96, y + dy, v / top * 420, 16, fill) + text(104 + v / top * 420, y + dy + 13, f'{doc.num(v)} {unit}'.strip(), cls, 'start')
    return svg(30 + len(items) * 48, out, f'{names[0]} / {names[1]}: ' + ', '.join(f'{l} {a} / {c}' for l, a, c in items))


def bars(doc, b, w):
    """items: [label, value, small text]; the last one is the dark bar."""
    items, unit = rows(b, 'items', 2, w, 1), b.get('unit', '')
    vals = values(items, 1, w)
    top, out = max(vals) or 1, ''
    for i, item in enumerate(items):
        y, wide = 4 + i * 33, vals[i] / top * 330
        value = f'{doc.num(item[1])} {unit}'.strip()
        out += text(104, y + 16, item[0], '', 'end') + rect(114, y, wide, 22, BLUE if i == len(items) - 1 else SKY)
        out += text(123 + wide, y + 16, value, 's', 'start')
        out += text(133 + wide + len(value) * 8, y + 16, item[2], 'm', 'start') if len(item) > 2 else ''
    return svg(8 + len(items) * 33, out, ', '.join(f'{i[0]} {i[1]} {unit}' for i in items))


def web(n, cx, cy, r):
    at = lambda i, v: (cx + r * v * math.sin(2 * math.pi * i / n), cy - r * v * math.cos(2 * math.pi * i / n))
    poly = lambda vs, style: '<polygon points="' + ' '.join('%.1f,%.1f' % at(i, v) for i, v in enumerate(vs)) + f'" {style}/>'
    grid = ''.join(poly([v] * n, f'fill="{"#F8F9FA" if v == 1 else "none"}" stroke="{WEB}"') for v in (1, .75, .5, .25))
    return at, poly, grid + ''.join(line(*at(i, 0), *at(i, 1), WEB) for i in range(n))


def side(i, n):
    """Where a label next to corner i goes: anchor, dx, dy."""
    s, c = math.sin(2 * math.pi * i / n), math.cos(2 * math.pi * i / n)
    return ('middle', 0, -24 if c > 0 else 20) if abs(s) < .01 else ('start' if s > 0 else 'end', 14 if s > 0 else -14, 12 if c < -.5 else -2)


def type_web(doc, b, w):
    """Shape and names only: the scores are an estimate and are never shown."""
    score = rider_type(need(doc.data, 'power', 'data'))
    order = ('rouleur', 'time_trialist', 'sprinter', 'puncheur', 'climber', 'all_rounder')
    at, poly, out = web(6, 310, 132, 90)
    vs = [.1 + .9 * score[t] for t in order]
    out += poly(vs, f'fill="{BLUE}" fill-opacity=".2" stroke="{BLUE}" stroke-width="2.5" stroke-linejoin="round"')
    for i, t in enumerate(order):
        (x, y), (anchor, dx, dy) = at(i, 1), side(i, 6)
        name, what = doc.labels['types'][t]
        out += dot(*at(i, vs[i]), 5, BLUE) + text(x + dx, y + dy, name, 's', anchor) + text(x + dx, y + dy + 15, what, 'm', anchor)
    return svg(262, out, ', '.join(doc.labels['types'][t][0] for t in order))


def power_web(doc, b, w):
    """items: [duration, recent watts, best watts, group]; groups: [name, durations]; series: [recent, best]."""
    items, groups, names = rows(b, 'items', 4, w), rows(b, 'groups', 2, w), need(b, 'series', w)
    now, best = values(items, 1, w), values(items, 2, w)
    if len(items) < 5 or any(n > m or m == 0 for n, m in zip(now, best)):
        raise DataError(f'{w}: at least 5 durations, and the recent value never above the best one')
    if any(not isinstance(i[3], int) or not 0 <= i[3] < min(len(groups), 3) for i in items):
        raise DataError(f'{w}: group must be the position of one of at most 3 groups, from 0')
    n, fills = len(items), (VIOLET, BLUE, SKY)
    at, poly, out = web(n, 250, 132, 92)
    share = [a / c for a, c in zip(now, best)]
    out += poly([1] * n, f'fill="none" stroke="{DEEP}" stroke-width="2" stroke-dasharray="6 4"')
    out += poly(share, f'fill="{BLUE}" fill-opacity=".2" stroke="{BLUE}" stroke-width="2.5" stroke-linejoin="round"')
    for i, (label, a, c, g) in enumerate(items):
        (x, y), (anchor, dx, dy) = at(i, 1), side(i, n)
        out += dot(*at(i, share[i]), 5, fills[g]) + text(x + dx, y + dy, label, 's', anchor)
        out += text(x + dx, y + dy + 15, f'{doc.num(a)} {doc.labels["of"]} {doc.num(c)} W', 'm', anchor)
    for i, (name, what) in enumerate(groups):
        out += rect(488, 52 + i * 38, 11, 11, fills[i]) + text(506, 62 + i * 38, name, 's', 'start') + text(506, 77 + i * 38, what, 'm', 'start')
    y = 62 + len(groups) * 38
    out += line(488, y - 4, 502, y - 4, BLUE, 2.5) + text(508, y, names[0], 'm', 'start')
    out += f'<path d="M488 {y + 16}h16" stroke="{DEEP}" stroke-width="2" stroke-dasharray="6 3"/>' + text(508, y + 20, names[1], 'm', 'start')
    return svg(262, out, ', '.join(f'{i[0]} {i[1]} / {i[2]} W' for i in items))


def day(value, where):
    try:
        return date.fromisoformat(value).toordinal()
    except (TypeError, ValueError):
        raise DataError(f'{where}: dates look like 2027-04-29, got {value}') from None


def spread(xs, width):
    """Moves labels apart so that neighbours keep `width` between them, inside the drawing."""
    out = list(xs)
    for i in range(1, len(out)):
        out[i] = max(out[i], out[i - 1] + width)
    limit = 620 - width / 2
    for i in reversed(range(len(out))):
        out[i] = min(out[i], limit)
        limit = out[i] - width
    return [max(x, width / 2 + i * width) for i, x in enumerate(out)] if out else out


def timeline(doc, b, w):
    """events: [date, name, date in words, weight], weight main, goal or small; periods: [first day, last day, label]."""
    events, periods = rows(b, 'events', 4, w), rows(b, 'periods', 3, w) if b.get('periods') else []
    if len(events) + len(periods) < 2:
        raise DataError(f'{w}: one event is no timeline; leave it out')
    days = [day(e[0], w) for e in events]
    spans = [(day(p[0], w), day(p[1], w) + 1, p[2]) for p in periods]
    if days != sorted(days) or any(a >= z for a, z, _ in spans):
        raise DataError(f'{w}: events in order of date, and each period ends on or after its first day')
    lo, hi = min(days + [s[0] for s in spans]), max(days + [s[1] for s in spans])
    px = lambda d: 24 + (d - lo) / max(hi - lo, 1) * 572
    weights = [e[3] for e in events]
    if set(weights) - {'main', 'goal', 'small'}:
        raise DataError(f'{w}: the weight of an event is main, goal or small')
    big = [i for i, k in enumerate(weights) if k != 'small']
    small = [i for i, k in enumerate(weights) if k == 'small']
    place = {}
    for group in (big, small):
        width = max([max(len(events[i][1]) * 7.9, len(events[i][2]) * 6.6) + 10 for i in group], default=0)
        place.update(zip(group, spread([px(days[i]) for i in group], width)))
    base = 58
    out = line(px(lo), base, px(hi), base, WEB, 3)
    for i, (d, name, when, kind) in enumerate(events):
        x, y = px(days[i]), 16 if kind != 'small' else base + 26
        r, fill = {'main': (11, DEEP), 'goal': (8, BLUE), 'small': (6, '#fff')}[kind]
        out += dot(x, base, r, fill, BLUE if kind == 'small' else '#fff')
        out += text(place[i], y, name, 's' if kind != 'small' else '') + text(place[i], y + 16, when, 'm')
    height = base + (48 if small else 18)
    for i, (a, z, label) in enumerate(spans):
        x, wide = px(a), px(z) - px(a)
        out += rect(x, height, wide - 2, 28, ('#DCE6FB', SKY)[i % 2]) + text(x + wide / 2 - 1, height + 19, label, 's')
    return svg(height + (34 if spans else 2), out, ', '.join(f'{e[1]} {e[2]}' for e in events))


def tiles(doc, b, w):
    return '<div class="tiles">' + ''.join(f'<div class="tile"><div class="n">{escape(doc.num(n))}</div><div class="l">{escape(l)}</div></div>' for n, l in rows(b, 'items', 2, w)) + '</div>'


def goal(doc, b, w):
    facts = ''.join(f'<div><div class="n">{escape(doc.num(n))}</div><div class="l">{escape(l)}</div></div>' for n, l in (rows(b, 'facts', 2, w) if b.get('facts') else []))
    return (f'<div class="goal{" main" if b.get("main") else ""}"><h2>{escape(need(b, "title", w))}</h2>'
            + (f'<div class="facts">{facts}</div>' if facts else '') + f'<p>{escape(need(b, "text", w))}</p></div>')


def table(doc, b, w):
    head = need(b, 'head', w)
    body = rows(b, 'rows', len(head), w)
    short = [' class="one"' if i < len(head) - 1 and all(len(str(r[i])) <= 28 for r in body) else '' for i in range(len(head))]
    return '<table><tr>' + ''.join(f'<th>{escape(h)}</th>' for h in head) + '</tr>' + ''.join('<tr>' + ''.join(f'<td{short[i]}>{escape(doc.num(c))}</td>' for i, c in enumerate(r)) + '</tr>' for r in body) + '</table>'


def callout(doc, b, w):
    return f'<div class="callout"><h3>{escape(need(b, "title", w))}</h3><p>{escape(need(b, "text", w))}</p></div>'


def work(doc, b, w):
    """goals: names; items: {title, now, reach, now_text, reach_text, effects: one per goal}."""
    goals = need(b, 'goals', w)
    out = f'<div class="work" style="grid-template-columns:1.45fr {"1fr " * len(goals)}"><div class="h x">{escape(need(b, "head", w))}</div>' + ''.join(f'<div class="h">{escape(g)}</div>' for g in goals)
    for i, item in enumerate(need(b, 'items', w), 1):
        now, reach, effects = item.get('now'), item.get('reach'), need(item, 'effects', w)
        if len(effects) != len(goals):
            raise DataError(f'{w}: item {i} needs one effect per goal')
        out += f'<div class="x"><div class="t">{i}. {escape(need(item, "title", w))}</div>'
        if now is not None and reach:
            out += (f'<div class="bar"><i style="width:{min(100, now / reach * 100):.1f}%"></i></div><div class="v"><span>{escape(need(item, "now_text", w))}</span>'
                    f'<span>{escape(need(item, "reach_text", w))}</span></div>')
        out += '</div>' + ''.join(f'<div class="e">{escape(e)}</div>' for e in effects)
    return out + '</div>'


def form(doc, b, w):
    """Expected fitness, fatigue and form up to the last goal, one point a week and one for now, from the "form" part of the data."""
    plan = need(doc.data, 'form', 'data')
    outlook(plan)  # refuses a goal outside the days worked out
    values, goals = mornings(plan), {day(g[0], w): g[1] for g in plan['goals']}
    now, last = min(values), max(goals)
    points = sorted({now, *goals, *(d for d in range(last, now, -7) if all(d == g or abs(d - g) > 3 for g in (now, *goals)))})
    fresh = {d: values[d][0] - values[d][1] for d in points}
    top = math.ceil(max(max(values[d][:2]) for d in points) / 50) * 50
    low = math.floor(min(min(fresh.values()), -1) / 50) * 50
    left, right, head = 40, 612, 64
    scale = min(1.5, 300 / (top - low))
    px = lambda d: left + 14 + (d - points[0]) / (last - points[0]) * (right - left - 32)
    py = lambda v: head + (top - v) * scale
    names = doc.labels['form']
    out, x = '', 0
    for i, name in enumerate(names):
        out += rect(x, 7, 12, 12, WEB) if i == 2 else line(x, 13, x + 20, 13, (BLUE, SKY)[i], (4, 2.5)[i])
        out += text(x + (18 if i == 2 else 26), 17, name, '', 'start')
        x += 52 + len(name) * 7
    for v in range(low, top + 1, 50):
        out += line(left, py(v), right, py(v), '#605A8C' if v == 0 else GRID, 1) + text(left - 8, py(v) + 4, str(v).replace('-', '\u2212'), 'm', 'end')
    wide = min(18, min(px(z) - px(a) for a, z in zip(points, points[1:])) * .62)
    for d in points:
        out += rect(px(d) - wide / 2, min(py(0), py(fresh[d])), wide, max(abs(fresh[d]) * scale, 1), WEB)
    for i in (1, 0):
        path = ' '.join(f'{px(d):.1f},{py(values[d][i]):.1f}' for d in points)
        out += f'<polyline points="{path}" fill="none" stroke="{(BLUE, SKY)[i]}" stroke-width="{(4, 2.5)[i]}" stroke-linejoin="round"/>'
    for (d, name), at in zip(sorted(goals.items()), spread([px(d) for d in sorted(goals)], max(len(n) for n in goals.values()) * 7.9 + 10)):
        out += text(at, head - 20, name, 's') + line(px(d), head - 13, px(d), py(max(values[d][:2])) - 5, '#605A8C', 1)
        value = round(fresh[d])
        out += text(px(d), py(0) + (17 if value >= 0 else -7), f'{value:+d}'.replace('-', '\u2212') if value else '0', 's')
    bottom = py(low)
    first, end = date.fromordinal(points[0]), date.fromordinal(last)
    for k in range(first.year * 12 + first.month - 1, end.year * 12 + end.month):
        a, z = (px(date(n // 12, n % 12 + 1, 1).toordinal()) for n in (k, k + 1))
        name = doc.labels['months'][k % 12]
        a, z = max(a, left), min(z, right)
        out += line(a, bottom, a, bottom + 22, WEB, 1) if a > left else ''
        out += text((a + z) / 2, bottom + 17, name, 'm') if z - a > len(name) * 7 else ''
    return svg(bottom + 26, out, ', '.join(names))


CHARTS = {f.__name__: f for f in (form, curve, columns, compare, bars, type_web, power_web, timeline, work)}
PLAIN = {f.__name__: f for f in (tiles, goal, table, callout)}


def block(doc, b, where):
    kind = need(b, 'kind', where)
    where = f'{where}, {kind}'
    if kind in PLAIN:
        return f'<div class="b">{PLAIN[kind](doc, b, where)}</div>'
    if kind not in CHARTS:
        raise DataError(f'{where}: unknown kind; use one of {", ".join([*CHARTS, *PLAIN])}')
    drawn = CHARTS[kind](doc, b, where)
    if kind == 'timeline' and not b.get('title'):
        return f'<div class="b">{drawn}</div>'
    return (f'<div class="b"><h2>{escape(need(b, "title", where))}</h2>'
            f'<p>{escape(need(b, "text", where))}</p>{drawn}<p class="src">{escape(need(b, "source", where))}</p></div>')


def cover(doc):
    c = need(doc.data, 'cover', 'data')
    title = need(c, 'title', 'cover')
    drawing = ''
    points = next((b['points'] for p in doc.data['pages'] for b in p.get('blocks', []) if b.get('kind') == 'curve'), None)
    if points:
        lo, hi, top = math.log(points[0][0]), math.log(points[-1][0]), max(p[1] for p in points)
        path = ' '.join(f'{(math.log(p[0]) - lo) / (hi - lo) * 794:.1f},{300 - p[1] / top * 220:.1f}' for p in points)
        drawing = f'<svg viewBox="0 0 794 400" preserveAspectRatio="none" aria-hidden="true"><polygon points="0,400 {path} 794,400" fill="#fff" opacity=".07"/><polyline points="{path}" fill="none" stroke="#fff" stroke-width="2" opacity=".55"/></svg>'
    size = 92 if len(title) <= 9 else 64 if len(title) <= 14 else 46
    return (f'<section class="cover">{drawing}<div class="top"><span></span><span>{escape(c.get("season", ""))}</span></div><div class="mid">'
            f'<h1 style="font-size:{size}px">{escape(title)}</h1><p class="s">{escape(need(c, "subtitle", "cover"))}</p></div><div class="foot"><span>{escape(need(c, "document", "cover") + " " + c.get("name", ""))}</span><span>{escape(need(c, "date", "cover"))}</span></div></section>')


def fonts():
    ext = 'unicode-range:U+0100-024F,U+0259,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20CF,U+2113,U+2C60-2C7F,U+A720-A7FF;'
    out = ''
    for path in sorted((HERE.parent / 'fonts').glob('*.woff2')):
        family, weight = path.stem.split('-')[:2]
        data = base64.b64encode(path.read_bytes()).decode()
        out += f"@font-face{{font-family:'{'PT Sans' if family == 'PTSans' else family}';font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2');{ext if path.stem.endswith('-ext') else ''}}}"
    return out


def html(data):
    doc, body = Doc(data), ''
    for i, page in enumerate(need(data, 'pages', 'data'), 2):
        where = f'page {i}'
        body += f'<section class="page"><h1>{escape(need(page, "title", where))}</h1>'
        body += f'<p class="lead">{escape(page["lead"])}</p>' if page.get('lead') else ''
        body += ''.join(block(doc, b, where) for b in need(page, 'blocks', where)) + '</section>'
    return (f'<!DOCTYPE html><html lang="{escape(data["lang"], quote=True)}"><head><meta charset="utf-8"><title>{escape(data["cover"]["document"] + " " + data["cover"]["title"])}</title>'
            f'<style>{fonts()}{(HERE / "style.css").read_text(encoding="utf-8")}</style></head><body>{cover(doc)}{body}</body></html>')


# ----------------------------------------------------------------- rendering
def browser():
    """First Chrome, Edge or Chromium found; RIDER_PROFILE_BROWSER overrides it ("none" = act as if there is none)."""
    chosen = os.environ.get('RIDER_PROFILE_BROWSER')
    if chosen:
        return None if chosen == 'none' else chosen
    apps = [f'/Applications/{a}.app/Contents/MacOS/{a}' for a in ('Google Chrome', 'Microsoft Edge', 'Chromium', 'Brave Browser')]
    apps += [str(Path.home()) + a for a in apps]
    for root in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA'):
        if os.environ.get(root):
            apps += [os.path.join(os.environ[root], *p) for p in (('Google', 'Chrome', 'Application', 'chrome.exe'), ('Microsoft', 'Edge', 'Application', 'msedge.exe'))]
    found = next((a for a in apps if os.path.isfile(a)), None)
    found = found or next(filter(None, map(shutil.which, ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge', 'chrome'))), None)
    if found:
        return found
    roots = [os.environ.get('PLAYWRIGHT_BROWSERS_PATH'), '~/.cache/ms-playwright', '~/Library/Caches/ms-playwright', '/opt/pw-browsers', '/ms-playwright']
    for root in filter(None, roots):
        for pattern in ('chromium', 'chromium/chrome-linux*/chrome', 'chromium-*/chrome-linux*/chrome', 'chromium-*/chrome-mac*/*.app/Contents/MacOS/*', 'chromium_headless_shell-*/*/*headless*shell'):
            hits = sorted(h for h in glob.glob(os.path.join(os.path.expanduser(root), pattern)) if os.path.isfile(h))
            if hits:
                return hits[-1]
    return None


CHECK = '''<script>document.fonts.ready.then(()=>{const r=[];
document.querySelectorAll('.page').forEach((p,i)=>{const n=i+2,h=p.getBoundingClientRect().height;if(h>%d)r.push(`page ${n}: ${Math.ceil(h-%d)} px too long; shorten the text or move a block`);
p.querySelectorAll('h1,td,th,.n,.t,.v span').forEach(e=>{if(e.scrollWidth>e.clientWidth+1&&e.clientWidth)r.push(`page ${n}: "${e.textContent}" is too wide`)});
p.querySelectorAll('svg').forEach(s=>{const b=s.getBoundingClientRect(),t=[...s.querySelectorAll('text')].map(e=>[e.textContent,e.getBoundingClientRect()]);
t.forEach(([a,q],j)=>{if(q.left<b.left-1||q.right>b.right+1||q.top<b.top-3||q.bottom>b.bottom+3)r.push(`page ${n}: "${a}" falls outside its chart; shorten it`);
t.slice(j+1).forEach(([c,z])=>{if(Math.min(q.right,z.right)-Math.max(q.left,z.left)>1&&Math.min(q.bottom,z.bottom)-Math.max(q.top,z.top)>4)r.push(`page ${n}: "${a}" and "${c}" overlap`)})})})});
const c=document.querySelector('.cover h1');if(c.scrollHeight>c.clientHeight+12||c.getBoundingClientRect().height>220)r.push('cover: the title is too long');
document.body.innerHTML='<pre id="report">'+btoa(unescape(encodeURIComponent(JSON.stringify(r))))+'</pre>'})</script>''' % (PAGE_HEIGHT, PAGE_HEIGHT)


def run(program, *args):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        root = ['--no-sandbox'] if hasattr(os, 'geteuid') and os.geteuid() == 0 else []
        return subprocess.run([program, '--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions', f'--user-data-dir={profile}', *root, *args],
                              capture_output=True, timeout=90)


def build(data, target):
    """Writes the PDF and returns a list of layout problems; without a browser writes HTML and returns None."""
    page, program = html(data), browser()
    if not program:
        target.with_suffix('.html').write_text(page, encoding='utf-8')
        return None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        source, check, pdf = (Path(folder) / n for n in ('page.html', 'check.html', 'out.pdf'))
        source.write_text(page, encoding='utf-8')
        check.write_text(page.replace('</body>', CHECK + '</body>'), encoding='utf-8')
        seen = run(program, '--virtual-time-budget=4000', '--window-size=1000,1400', '--dump-dom', check.as_uri()).stdout.decode('utf-8', 'replace')
        report = re.search(r'<pre id="report">([^<]*)</pre>', seen)
        if not report:
            raise RuntimeError('the browser did not answer the layout check')
        result = run(program, '--no-pdf-header-footer', '--virtual-time-budget=4000', f'--print-to-pdf={pdf}', source.as_uri())
        if not pdf.is_file():
            raise RuntimeError('the browser made no PDF: ' + result.stderr.decode('utf-8', 'replace')[-300:])
        problems = json.loads(base64.b64decode(report.group(1)))
        pages = len(re.findall(rb'/Type\s*/Page\b', pdf.read_bytes()))
        if pages != len(data['pages']) + 1 and not problems:
            problems.append(f'{pages} pages came out instead of {len(data["pages"]) + 1}')
        shutil.copyfile(pdf, target)
        return problems


def main(args):
    if len(args) not in (2, 3) or args[0] not in ('types', 'form', 'build') or (args[0] == 'build') != (len(args) == 3):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(args[1]).read_text(encoding='utf-8'))
        if args[0] == 'types':
            print(json.dumps(verdict(need(data, 'power', 'data')), indent=1))
            return 0
        if args[0] == 'form':
            print(json.dumps(outlook(need(data, 'form', 'data')), indent=1))
            return 0
        target = Path(args[2])
        problems = build(data, target)
    except (DataError, OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f'Not made: {error}', file=sys.stderr)
        return 1
    if problems is None:
        print(f'No Chrome, Edge or Chromium here. Written instead: {target.with_suffix(".html")} (open it in a browser and save it as PDF)')
        return 3
    print(f'Written: {target}')
    for problem in problems:
        print(f'FIX {problem}')
    return 4 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
