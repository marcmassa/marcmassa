#!/usr/bin/env python3
"""Generate GitHub-safe, font-outlined SVG navigation/heading assets.

Usage: python scripts/render_editorial_badges.py /path/to/Limelight-Regular.ttf /path/to/SpaceGrotesk-Bold.ttf
Requires fonttools only at generation time. Assets are standalone SVGs with no external references.
"""
from pathlib import Path
import sys
import html
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT=Path(__file__).resolve().parents[1]/'assets/github/editorial'
ROOT.mkdir(parents=True,exist_ok=True)
DISPLAY=TTFont(sys.argv[1]);BODY=TTFont(sys.argv[2])
P={'light':{'bg':'#F6F0E7','ink':'#30242D','accent':'#78592F','plum':'#47253D','line':'#D3C4B7','button':'#F6F0E7','button_ink':'#47253D'},'dark':{'bg':'#201B22','ink':'#F6F0E7','accent':'#D2AE80','plum':'#47253D','line':'#675363','button':'#392B37','button_ink':'#F6F0E7'}}
def outline(s,font,size,x,y,color):
 gs=font.getGlyphSet();cm=font.getBestCmap();scale=size/font['head'].unitsPerEm;pen=SVGPathPen(gs); pos=x
 for ch in s:
  g=cm[ord(ch)];gs[g].draw(TransformPen(pen,(scale,0,0,-scale,pos,y)));pos+=gs[g].width*scale
 return f'<path fill="{color}" d="{pen.getCommands()}"/>', pos-x

def svg(w,h,title,body):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}"><title>{html.escape(title)}</title>{body}</svg>\n'
def button(key,label,w,p,mode):
 h=48;txt,tw=outline(label,BODY,18,0,0,p['button_ink']);x=max(14,(w-30-tw)/2);txt,_=outline(label,BODY,18,x,30,p['button_ink']);arrow=f'<path d="M{w-26} 30l11-11m-8 0h8v8" stroke="{p["accent"]}" stroke-width="1.7" stroke-linecap="square" fill="none"/>'
 frame=f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="2" fill="{p["button"]}" stroke="{p["accent"]}" stroke-width="1.5"/><path d="M6 17V6H17 M{w-17} 41H{w-6}V30" stroke="{p["accent"]}" stroke-width="1" fill="none"/>'
 (ROOT/f'{key}-{mode}.svg').write_text(svg(w,h,label,frame+txt+arrow))
def heading(key,label,num,p,mode):
 w,h=1200,100;st,_=outline(num,BODY,28,30,60,p['accent']);tt,tw=outline(label,DISPLAY,53,112,68,p['ink']); line_start=max(112+tw+32,670);frame=f'<rect width="1200" height="100" fill="{p["bg"]}"/><path d="M12 30V12H37 M12 70V88H37 M1163 12H1188V30 M1163 88H1188V70" stroke="{p["accent"]}" stroke-width="1.5" fill="none"/><path d="M84 30V70 M{line_start:.1f} 50H1164 M{line_start:.1f} 56H1164" stroke="{p["line"]}" stroke-width="1.5"/>'
 (ROOT/f'{key}-{mode}.svg').write_text(svg(w,h,label,frame+st+tt))
for mode,p in P.items():
 for key,label,w in [('portfolio','Portfolio',142),('linkedin','LinkedIn',144),('bluesky','Bluesky',137),('kofi','Ko-fi',108),('source','Source on GitHub',205),('repos','All public repositories',235),('calendar','Live contributions',205)]:button(key,label,w,p,mode)
 for i,(key,label) in enumerate([('about','About'),('work','Selected work'),('contributions','Contributions'),('focus','Current focus')],1):heading(key,label,f'0{i}',p,mode)
