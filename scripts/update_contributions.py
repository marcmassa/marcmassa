#!/usr/bin/env python3
"""Render a dated snapshot of the public GitHub contribution calendar.

No tokens, cookies, or private repository APIs are needed. GitHub can change
its HTML; fail closed rather than publishing an empty or fabricated graph.
"""

from __future__ import annotations

import argparse
import calendar
import datetime as dt
import html
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

PROFILE = 'marcmassa'
SOURCE = f'https://github.com/users/{PROFILE}/contributions'
BASE = Path(__file__).resolve().parents[1] / 'assets' / 'github'


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.days = {}
        self.tooltips = {}
        self.tooltip = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and 'ContributionCalendar-day' in a.get('class', '').split() and 'data-date' in a:
            date = dt.date.fromisoformat(a['data-date'])
            level = int(a['data-level'])
            if level not in range(5) or date in self.days:
                raise ValueError(f'Unexpected or duplicate cell: {date}')
            self.days[date] = (level, a['id'])
        if tag == 'tool-tip' and a.get('for', '').startswith('contribution-day-component-'):
            self.tooltip = a['for']
            self.text = []

    def handle_data(self, data):
        if self.tooltip is not None:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == 'tool-tip' and self.tooltip is not None:
            label = ' '.join(''.join(self.text).split())
            match = re.match(r'^(No|[\d,]+) contributions? on ', label)
            if not match:
                raise ValueError(f'Unrecognized GitHub tooltip: {label!r}')
            self.tooltips[self.tooltip] = 0 if match[1] == 'No' else int(match[1].replace(',', ''))
            self.tooltip = None

    def records(self):
        dates = sorted(self.days)
        if not 360 <= len(dates) <= 375:
            raise ValueError(f'Expected a year of calendar dates, got {len(dates)}')
        if any((b-a).days != 1 for a, b in zip(dates, dates[1:])):
            raise ValueError('Missing dates in GitHub contribution calendar')
        rows = [(day, self.days[day][0], self.tooltips[self.days[day][1]]) for day in dates]
        if any((level == 0) != (count == 0) for _, level, count in rows):
            raise ValueError('Counts disagree with GitHub contribution levels')
        return rows


THEMES = {
    'light': dict(bg='#F6F0E7', ink='#30242D', soft='#66545D', accent='#78592F', line='#C7B5A0', panel='#47253D', levels=('#E5D9CA', '#C7ADBD', '#99768E', '#744B69', '#47253D')),
    'dark': dict(bg='#201B22', ink='#F6F0E7', soft='#CFC1C8', accent='#D2AE80', line='#675363', panel='#47253D', levels=('#3B303C', '#855672', '#A97591', '#CF9BA5', '#D2AE80')),
}


def render(rows, theme, captured):
    p = THEMES[theme]
    first, last = rows[0][0], rows[-1][0]
    sunday = first - dt.timedelta(days=(first.weekday()+1) % 7)
    total = sum(count for _, _, count in rows)
    active = sum(count > 0 for _, _, count in rows)
    w, h = 1440, 420
    # One column per week, one row per weekday; GitHub's 0–4 levels retained.
    gx, gy, pitch, cell = 98, 181, 24, 19
    def text(x, y, value, size=22, color=None, weight='normal', family='system-ui, -apple-system, sans-serif', anchor='start'):
        return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color or p["ink"]}">{html.escape(str(value))}</text>'
    def rect(x,y,width,height,fill,rx=0):
        return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{rx}" fill="{fill}"/>'
    def line(x1,y1,x2,y2,stroke,width=2):
        return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{stroke}" stroke-width="{width}" fill="none"/>'
    date_range = f'{first:%d %b %Y} – {last:%d %b %Y}'
    items = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
             '<title id="title">GitHub contribution activity</title>',
             f'<desc id="desc">{total:,} publicly visible contributions on {active} active days from {date_range}. Colors reproduce GitHub’s relative intensity levels. Snapshot captured {captured:%d %b %Y}.</desc>',
             rect(0,0,w,h,p['bg'])]
    # Art Deco stepped corners, matching the brand posters.
    for x,y,sx,sy in ((24,24,1,1),(w-24,24,-1,1),(24,h-24,1,-1),(w-24,h-24,-1,-1)):
        items.extend([line(x,y,x+sx*47,y,p['accent']),line(x,y,x,y+sy*47,p['accent']),line(x+sx*9,y+sy*9,x+sx*28,y+sy*9,p['accent']),line(x+sx*9,y+sy*9,x+sx*9,y+sy*28,p['accent'])])
    items.extend([text(64,55,'ENGINEERING IN PRACTICE  /  ACTIVITY',20,p['accent'],family='monospace'),
                  line(64,73,w-64,73,p['line']),
                  text(64,126,'Contribution calendar',44,p['ink'],'bold'),
                  text(w-64,112,f'{total:,} contributions   ·   {active} active days',27,p['ink'],'bold',anchor='end'),
                  text(w-64,143,date_range,23,p['soft'],anchor='end')])
    shown_months = set()
    for day, level, count in rows:
        offset = (day-sunday).days
        week, dow = divmod(offset, 7)
        x,y = gx+week*pitch, gy+dow*pitch
        # First cell of a new month, with a label aligned to its week.
        month = (day.year,day.month)
        if month not in shown_months:
            shown_months.add(month)
            # Avoid adjacent labels when the start date is late in a month.
            if day.day <= 7 or day == first:
                if day == first and day.day > 14:
                    pass
                else:
                    items.append(text(x,gy-12,calendar.month_abbr[day.month],19,p['soft']))
        items.append(f'<g>{rect(x,y,cell,cell,p["levels"][level],3)}<title>{day.isoformat()}: {count} contribution{"s" if count != 1 else ""}</title></g>')
    for dow, label in ((1,'Mon'),(3,'Wed'),(5,'Fri')):
        items.append(text(gx-12,gy+dow*pitch+15,label,17,p['soft'],anchor='end'))
    items.extend([line(64,360,w-64,360,p['line']),
                  text(64,390,f'SNAPSHOT  /  {captured:%d %b %Y}'.upper(),19,p['accent'],family='monospace'),
                  text(1102,390,'Less',19,p['soft'])])
    for i, color in enumerate(p['levels']):
        items.append(rect(1150+i*24,373,19,19,color,3))
    items.extend([text(1282,390,'More',19,p['soft']),'</svg>'])
    return '\n'.join(items)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, help='Use previously captured public calendar HTML (for offline smoke tests).')
    parser.add_argument('--captured-date', type=dt.date.fromisoformat, help='UTC capture date (YYYY-MM-DD), required for --html.')
    args = parser.parse_args()
    if args.html:
        if args.captured_date is None:
            parser.error('--html requires its original --captured-date')
        source = args.html.read_text()
    else:
        # Public, unauthenticated request: no local credentials or tokens read.
        req = Request(SOURCE, headers={'User-Agent':'marcmassa-profile-contribution-snapshot/1.0','Accept':'text/html'})
        with urlopen(req, timeout=30) as reply:
            source = reply.read().decode('utf-8')
    cp = CalendarParser()
    cp.feed(source)
    rows = cp.records()
    captured = args.captured_date if args.html else dt.datetime.now(dt.timezone.utc).date()
    if abs((captured-rows[-1][0]).days) > 1:
        raise ValueError('GitHub calendar is not current')
    # Complete validation and both renders before writing either output.
    outputs = {theme: render(rows, theme, captured) for theme in THEMES}
    for theme, svg in outputs.items():
        (BASE / f'contributions-{theme}.svg').write_text(svg, encoding='utf-8')
    print(f'{len(rows)} dates, {sum(c for _, _, c in rows):,} contributions; {rows[0][0]} to {rows[-1][0]}')


if __name__ == '__main__':
    main()
