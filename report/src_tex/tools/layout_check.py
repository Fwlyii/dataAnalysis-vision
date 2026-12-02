import subprocess, re, sys, html
from PIL import Image
import numpy as np
pdf=sys.argv[1]; first=int(sys.argv[2]); last=int(sys.argv[3])
DPI=36; cm=DPI/2.54
import os
FILL=float(os.environ.get("FILL","0.45")); GAP=float(os.environ.get("GAP","0.22"))
top=int(2.6*cm); bot=int((29.7-2.6)*cm)
subprocess.run(['pdftoppm','-r',str(DPI),'-gray','-png','-f',str(first),'-l',str(last),pdf,'/tmp/lc'],check=True)
import glob
print(f'== pages: fill<{FILL} or gap>{GAP} of text height')
for f in sorted(glob.glob('/tmp/lc-*.png')):
    pg=int(re.findall(r'-(\d+)\.png',f)[0])
    a=np.array(Image.open(f)); body=a[top:bot, int(2.4*cm):int((21-2.4)*cm)]
    ink=(body<215).sum(axis=1)>1
    rows=np.where(ink)[0]
    if len(rows)==0: print(f'p{pg}: EMPTY'); continue
    fill=(rows[-1]+1)/body.shape[0]
    gaps=np.diff(rows); g=gaps.max()/body.shape[0] if len(gaps) else 0
    if fill<FILL or g>GAP: print(f'p{pg}: fill={fill:.2f} maxgap={g:.2f}')
import os
for f in glob.glob('/tmp/lc-*.png'): os.remove(f)
# short last lines of body paragraphs
out=subprocess.run(['pdftotext','-bbox-layout','-f',str(first),'-l',str(last),pdf,'-'],capture_output=True,text=True).stdout
print('== short body lines (<=4 chars at left margin, body font)')
page=first-1
for blk in re.split(r'(<page |<line)',out):
    pass
pages=out.split('<page ')[1:]
for i,pg in enumerate(pages):
    pno=first+i
    for ln in re.findall(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>',pg,re.S):
        x0,y0,x1,y1,body=float(ln[0]),float(ln[1]),float(ln[2]),float(ln[3]),ln[4]
        words=re.findall(r'>([^<]*)</word>',body); text=html.unescape(''.join(words))
        h=y1-y0
        if 72<=x0<=76 and h>=11.0 and len(text)<=4 and re.search(r'[\u4e00-\u9fff]',text) and 80<y0<770:
            print(f'p{pno}: "{text}" (y={y0:.0f})')
