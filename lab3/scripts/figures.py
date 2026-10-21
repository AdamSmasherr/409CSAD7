"""Extract lossless waveform windows from GHDL VCD and draw FSMs."""
from pathlib import Path
from bisect import bisect_right
import json, math, os, subprocess, argparse
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT/'images'; IMAGES.mkdir(exist_ok=True)
WINDOWS = ROOT/'results/windows'; WINDOWS.mkdir(exist_ok=True)
events = {}; codes = {}; scope = []
time = 0; header = True
with (ROOT/'results/uart.vcd').open() as f:
    for raw in f:
        s = raw.strip()
        if header:
            fields = s.split()
            if s.startswith('$scope'): scope.append(fields[2])
            elif s.startswith('$upscope'): scope.pop()
            elif s.startswith('$var') and scope == ['tb_uart']:
                width, code, name = int(fields[2]), fields[3], fields[4]
                codes[code] = (name,width); events[name] = []
            elif s.startswith('$enddefinitions'): header = False
        elif s.startswith('#'): time = int(s[1:])
        elif s and s[0] in '01UXZuxz':
            if s[1:] in codes: events[codes[s[1:]][0]].append((time,s[0]))
        elif s.startswith('b'):
            value,code = s[1:].split()
            if code in codes: events[codes[code][0]].append((time,value))
def rises(name): return [t for t,v in events[name] if v=='1']
tx = rises('tx_busy')[165]
switch = next(t for t,v in events['loopback'] if v=='0')
external = next(t for t,v in events['serial_in'] if t>switch and v=='0')
error = rises('rx_error')[0]
reset = rises('reset')[-1]
windows = {
    'loopback_a5':(tx-2_000_000_000,tx+90_000_000_000,
        ['clk','tx_start','txd','tx_busy','tx_done','rx_data[7:0]','rx_valid','rx_error']),
    'independent_rx':(external-2_000_000_000,external+180_000_000_000,
        ['clk','rxd','rx_busy','rx_data[7:0]','rx_valid','rx_error']),
    'framing_recovery':(error-90_000_000_000,error+220_000_000_000,
        ['clk','rxd','rx_busy','rx_data[7:0]','rx_valid','rx_error']),
    'reset_abort':(reset-30_000_000_000,reset+40_000_000_000,
        ['clk','reset','txd','tx_busy','tx_done','rxd','rx_busy','rx_valid','rx_error'])}
meta = {}
for name,(start,end,names) in windows.items():
    lines=['$timescale 1 fs $end','$scope module tb_uart $end']
    selected = {c:(n,w) for c,(n,w) in codes.items() if n in names}
    for c,(n,w) in selected.items(): lines.append(f'$var wire {w} {c} {n} $end')
    lines += ['$upscope $end','$enddefinitions $end','#0']
    changes = []
    for c,(n,w) in selected.items():
        ev = events[n]; times=[t for t,v in ev]; index=bisect_right(times,start)-1
        initial=ev[index][1] if index>=0 else 'x'*w
        lines.append((initial+c) if w==1 else f'b{initial} {c}')
        for t,v in ev[max(0,index+1):]:
            if t>end: break
            changes.append((t-start,c,v,w))
    last = 0
    for t,c,v,w in sorted(changes):
        if t!=last: lines.append(f'#{t}'); last=t
        lines.append(v+c if w==1 else f'b{v} {c}')
    lines.append(f'#{end-start}')
    (WINDOWS/f'{name}.vcd').write_text('\n'.join(lines)+'\n')
    gtkw = ['[size] 1500 800','[pos] -1 -1','[timestart] 0',
        '*-25.000000 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0']
    for n in names:
        gtkw += ['@22' if '[' in n else '@28',f'tb_uart.{n}']
    (WINDOWS/f'{name}.gtkw').write_text('\n'.join(gtkw)+'\n')
    meta[name]={'source_start_us':start/1e9,'source_end_us':end/1e9,'signals':names}
(WINDOWS/'windows.json').write_text(json.dumps(meta,indent=2))

FONT = Path('C:/Windows/Fonts')
def font(size,bold=False):
    return ImageFont.truetype(str(FONT/('arialbd.ttf' if bold else 'arial.ttf')),size)
def draw_fsm(kind):
    im=Image.new('RGB',(1800,870),'white'); d=ImageDraw.Draw(im)
    def text(x,y,t,size=28,bold=False,anchor='mm'):
        d.multiline_text((x,y),t,fill='#17212b',font=font(size,bold),anchor=anchor,align='center',spacing=8)
    def box(x,y,label,detail):
        d.rounded_rectangle((x-150,y-62,x+150,y+62),radius=15,fill='#f1f5f7',outline='#263847',width=3)
        text(x,y-16,label,29,True); text(x,y+27,detail,23)
    def arrow(points,label=None,pos=None):
        d.line(points,fill='#263847',width=4)
        x,y=points[-1]; px,py=points[-2]; a=math.atan2(y-py,x-px)
        d.polygon([(x,y),(x-16*math.cos(a-.45),y-16*math.sin(a-.45)),
                   (x-16*math.cos(a+.45),y-16*math.sin(a+.45))],fill='#263847')
        if label:text(*pos,label,24)
    if kind=='tx':
        text(900,55,'UART Tx   Діаграма станів',40,True)
        xs=[220,670,1120,1570]; y=325
        for x,l,de in zip(xs,['IDLE','START_BIT','DATA_BITS','STOP_BIT'],
            ['txd = 1, busy = 0','txd = 0, N тактів','txd = payload[i]','txd = 1, N тактів']):box(x,y,l,de)
        for i,l in enumerate(['start = 1','N тактів','i = 7, N тактів']):
            arrow([(xs[i]+150,y),(xs[i+1]-150,y)],l,((xs[i]+xs[i+1])/2,y-55))
        arrow([(1570,387),(1570,565),(220,565),(220,387)],'N тактів / done = 1',(900,595))
        arrow([(1120,263),(1120,175),(1380,175),(1380,325),(1270,325)],
            'N тактів, i < 7 / i = i + 1',(1270,120))
        text(900,735,'reset = 1 з будь-якого стану → IDLE; done = 0\nstart під час busy = 1 ігнорується; done активний один такт',29)
    else:
        text(900,55,'UART Rx   Діаграма станів',40,True)
        xs=[220,670,1120,1570]; y=325
        for x,l,de in zip(xs,['IDLE','START_BIT','DATA_BITS','STOP_BIT'],
            ['очікування rx_sync = 0','пауза N/2 тактів','вибірка кожні N тактів','перевірка стоп-біта']):box(x,y,l,de)
        arrow([(370,y),(520,y)],'rx_sync = 0',(445,270))
        arrow([(820,y),(970,y)],'rx_sync = 0',(895,270))
        arrow([(1270,y),(1420,y)],'i = 7',(1345,270))
        arrow([(670,263),(670,150),(220,150),(220,263)],'rx_sync = 1 / хибний старт',(445,115))
        arrow([(1120,263),(1120,160),(1375,160),(1375,325),(1270,325)],
            'i < 7 / i = i + 1',(1285,120))
        box(1310,620,'RECOVER','очікування rx_sync = 1')
        arrow([(1570,387),(1570,620),(1460,620)],'stop = 0\nframe_error = 1',(1655,495))
        arrow([(1570,263),(1570,90),(1760,90),(1760,795),(220,795),(220,387)])
        text(900,825,'stop = 1 / data_out = payload, valid = 1',27)
        arrow([(1160,620),(220,620),(220,387)],'rx_sync = 1',(660,650))
        text(815,485,'reset = 1 → IDLE; valid = frame_error = 0\nvalid та frame_error активні один такт',27)
    im.save(IMAGES/f'fsm_{kind}.png')
draw_fsm('tx'); draw_fsm('rx')

# Print-friendly plots use actual VCD transitions; time is relative to window.
def waveform(name,start,end,names,title):
    width=1800; left=245; right=1740; top=160; step=77
    height=top+step*len(names)+90
    im=Image.new('RGB',(width,height),'white'); d=ImageDraw.Draw(im)
    d.text((width/2,40),title,font=font(36,True),fill='#17212b',anchor='mm')
    x=lambda t: left+(t-start)/(end-start)*(right-left)
    for i in range(11):
        xx=left+(right-left)*i/10
        d.line((xx,top-40,xx,height-65),fill='#d9e0e5',width=2)
        d.text((xx,top-65),f'{(end-start)/1e9*i/10:.2f}',font=font(22),fill='#333333',anchor='mm')
    for row,n in enumerate(names):
        yy=top+row*step; ev=events[n]; times=[t for t,v in ev]
        idx=bisect_right(times,start)-1
        values=[(start,ev[idx][1])]+[(t,v) for t,v in ev[max(idx+1,0):] if start<t<end]
        values.append((end,values[-1][1]))
        d.text((left-20,yy+10),n.replace('[7:0]',''),font=font(28),fill='#17212b',anchor='rm')
        bus='[' in n
        for j,((t,v),(t2,v2)) in enumerate(zip(values,values[1:])):
            xa,xb=x(t),x(t2)
            if bus:
                d.line((xa,yy-9,xb,yy-9),fill='#176d75',width=3)
                d.line((xa,yy+26,xb,yy+26),fill='#176d75',width=3)
                if xb-xa>45 and all(c in '01' for c in v):
                    d.text(((xa+xb)/2,yy+9),f'{int(v,2):02X}',font=font(26,True),fill='#17212b',anchor='mm')
                if j:d.line((xa,yy-9,xa,yy+26),fill='#176d75',width=3)
            else:
                y=yy-9 if v=='1' else yy+26
                d.line((xa,y,xb,y),fill='#176d75',width=3)
                if j:
                    pv=values[j-1][1]; py=yy-9 if pv=='1' else yy+26
                    d.line((xa,py,xa,y),fill='#176d75',width=3)
    d.text((width/2,height-28),'Час від початку вікна, мкс',font=font(26),fill='#333333',anchor='mm')
    im.save(IMAGES/f'{name}.png')
waveform('vcd_error',*windows['framing_recovery'][:2],
    ['rxd','rx_busy','rx_data[7:0]','rx_valid','rx_error'],
    'Помилковий стоп-біт, break та відновлення прийому')
waveform('vcd_clock',tx,tx+833_333_340,
    ['clk','txd','tx_busy'],'Збільшений фрагмент системного тактування')

# Preserve full screenshots; crop only unused GUI space for the report.
for source,target,bounds in [
    ('gtkwave_loopback_full.jpg','gtkwave_loopback.png',(205,75,1700,320)),
    ('gtkwave_rx_full.jpg','gtkwave_rx.png',(223,90,1008,280))]:
    path=IMAGES/source
    if path.exists():Image.open(path).crop(bounds).save(IMAGES/target)
print(json.dumps(meta,indent=2))
