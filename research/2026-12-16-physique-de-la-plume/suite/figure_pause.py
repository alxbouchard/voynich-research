"""Original English scientific poster and short silent film.
Run python3 -B figure_pause.py --poster new.png --film new.mp4 from this folder.
Data from frames.js and prediction.csv. No manuscript image is used.
"""
from pathlib import Path
from csv import DictReader
import sys
import json
import subprocess
import argparse
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from figure import (label, box, make_panel, quill, DPI, FPS, SIZE,
                    TEAL, RUST, TEXT, LIGHT, GUIDE, PAPER, FLUID, smooth)

MODEL = json.loads(subprocess.check_output(["node", str(HERE / "frames.js")]))
with (HERE / "prediction.csv").open(encoding="utf8", newline="") as stream:
    SERIES = [{k: float(v) for k,v in row.items()} for row in DictReader(stream)]
assert len(SERIES) == 20
for i,row in enumerate(SERIES):
    for mode,field in (("a","zero_nL"),("b","rest5_nL"),("f","full_nL")):
        z = MODEL[mode]
        diff = (z[50*i]["reserve"]-z[50*i+50]["reserve"]) * MODEL["capacity_nL"]
        assert abs(diff-row[field]) < 1e-8

C = MODEL["capacity_nL"]
TIP, UP, WEAK = TEAL, FLUID, "#dcd8cb"
W = MODEL["waits"]
TIP0, TIP1 = W[0], W[-1]


def base(ax, number, title, sub):
    ax.clear()
    ax.set(xlim=(0, SIZE), ylim=(SIZE,0))
    ax.set_axis_off()
    label(ax, 68, 55, "VOYNICH RESEARCH    /    INK PHYSICS", 22, TEAL, True)
    label(ax, 1132, 55, number, 22, RUST, True, True)
    box(ax, 68, 90, 1064, 2, TEXT)
    label(ax, 66, 155, title, 54, serif=True)
    label(ax, 68, 222, sub, 27, LIGHT)


def footer(ax, sec=None):
    box(ax, 68, 1097, 1064, 4, GUIDE)
    if sec is not None:
        box(ax, 68, 1097, 1064*min(sec/30,1), 4, TEAL)
    label(ax, 68, 1144, "Hypothetical quill    /    No measurement from the manuscript", 24, RUST, True)


def inkbar(ax, y, s, caption):
    # The two bars use the same scale of volume. The tip holds half as
    # much as the upper compartment. Each local percentage has its own denominator.
    label(ax, 68, y, caption, 26, TEXT, True)
    for x, w, key, col in ((331, 360, "upper", UP), (732, 180, "tip", TIP)):
        box(ax, x, y-20, w, 40, GUIDE)
        box(ax, x, y-20, w*s[key], 40, col)
        label(ax, x, y+46, f"{100*s[key]:.1f}% full", 23, col)
    label(ax, 1132, y, f"{s['reserve']*C:.1f} nL", 27, TEXT, True, True)


def bars_head(ax, y):
    for x, title, col, tail in [(331,"UPPER PART",UP,False),(732,"TIP",TIP,False),
                                 (1132,"TOTAL INK",TEXT,True)]:
        label(ax,x,y,title,21,col,True,tail)


def contrast(ax, y, n=20, scale=32, annotate=True):
    # Uniform signed bar heights. Each bar compares the same 5 mm interval.
    x0,w=120,50
    for val in [6,3,0,-1]:
        yy=y-val*scale
        label(ax,100,yy,("+" if val>0 else "")+str(val).replace("-","−"),21,LIGHT,right=True)
        box(ax,x0,yy-1,w*20,2,TEXT if val==0 else GUIDE)
    for j,d in enumerate(SERIES):
        gap=d["rest5_minus_zero_nL"]
        frac=min(1,max(0,n-j))
        if frac<=0: break
        height=abs(gap)*scale*frac
        box(ax,x0+j*w+4,y-height if gap>0 else y,w-8,height,TEAL if gap>0 else RUST)
    for j in range(0,21,4):
        label(ax,x0+j*w-(9 if j<2 else 18 if j<=16 else 25),y+scale+32,str(j*5),22,LIGHT)
    label(ax,396,y+scale+78,"Distance after the pause (mm)",25,LIGHT)
    if annotate:
        label(ax,190,y-5.5*scale,"+5.86 nL in the first 5 mm",24,TEAL,True)
        label(ax,638,y-3.85*scale,"−0.40 nL from 70 to 75 mm",24,RUST,True)
        ax.plot([844,845],[y-3.18*scale,y-12],color=RUST,lw=1,ls="--",zorder=3)


def poster(ax):
    base(ax,"SIMULATION","A pause can imitate a refill",
         "After 25 mm of writing, the tip rests for 5 seconds above the page.")
    bars_head(ax,302)
    inkbar(ax,362,TIP0,"At lift-off")
    inkbar(ax,467,TIP1,"After the pause")
    box(ax,68,551,1064,2,TEXT)
    label(ax,68,598,"Ink deposited after a pause",32,TEXT,True)
    label(ax,68,644,"Compared with uninterrupted writing at 5 mm/s, in nanolitres per 5 mm.",25,LIGHT)
    contrast(ax,872,scale=30)
    label(ax,68,1048,"After 37 mm, the rested pen leaves less ink per millimetre.",29,TEXT,True)
    footer(ax)


def stroke(ax,y,portion):
    x0,x1=80,1060
    f=np.array([z["tip"] for z in MODEL["prep"]])
    end=max(0,min(1,portion))
    i=round(end*250)
    dx=x0+(x1-x0)*np.arange(i+1)/250
    if i:
        ax.fill_between(dx,y-23*f[:i+1],y+23*f[:i+1],color=FLUID,lw=0,zorder=3)
    box(ax,x0,y+65,x1-x0,2,WEAK)
    for s in range(6):
        xx=x0+(x1-x0)*s/5
        box(ax,xx,y+62,2,10,LIGHT)
        label(ax,xx-(7 if s<2 else 15),y+105,f"{5*s}",22,LIGHT)
    label(ax,1117,y+105,"mm",21,LIGHT,False,True)
    quill(ax,dx[-1],y,-.86-.55*smooth((dx[-1]-950)/100),.98)


def first(ax,t):
    base(ax,"MODEL    01 / 03","What happens inside a quill?",
         "Imagine two connected stores of ink. Only the tip touches the page.")
    u=min(1,max(0,t-.45)/5)
    state=MODEL["prep"][round(250*u)]
    label(ax,68,315,"WRITING AT 5 mm/s",23,TEAL,True)
    label(ax,1132,315,f"{25*u:.1f} mm",26,TEXT,True,True)
    stroke(ax,522,u)
    bars_head(ax,737)
    inkbar(ax,803,state,"Inside the pen")
    label(ax,68,966,"The tip loses ink faster than it gets it.",37,TEXT,True)
    label(ax,68,1030,"Band thickness shows the amount of liquid per millimetre.",26,LIGHT)


def second(ax,t):
    base(ax,"MODEL    02 / 03","Five seconds in the air",
         "The hand pauses. No new ink enters the pen.")
    idx=min(120,max(0,round((t-.75)*24)))
    state=W[idx]
    bars_head(ax,328)
    inkbar(ax,400,TIP0,"At lift-off")
    inkbar(ax,538,state,f"After {idx/24:.1f} s")
    box(ax,68,643,1064,2,TEXT)
    label(ax,68,708,"Ink moves from the upper part to the tip.",33,TEXT,True)
    z=(state["tip"]-TIP0["tip"])*C/3
    label(ax,68,835,f"{z:.1f} nL",66,TEAL,serif=True)
    label(ax,396,836,"redistributed inside the pen",31,TEXT)
    label(ax,68,971,"The total volume stays the same.",37,TEXT,True)
    label(ax,68,1031,"The exchange rate is an assumption in this model.",26,LIGHT)


def third(ax,t):
    base(ax,"MODEL    03 / 03","More ink now. Less ink later.",
         "Compare two identical starts. Only one pen pauses for 5 seconds.")
    label(ax,68,333,"Pause minus no pause",32,TEXT,True)
    label(ax,68,389,"Liquid per 5 mm, in nanolitres. Both pens move at 5 mm/s.",26,LIGHT)
    n=min(20,max(0,t-0.4)*2.5)
    contrast(ax,697,n,41,n>=20)
    label(ax,68,947,"After 37 mm, the rested pen leaves less ink.",35,TEXT,True)
    label(ax,68,1014,"The trace alone cannot tell us why a scribe stopped.",28,LIGHT)


def draw(ax,sec):
    if sec<8: first(ax,sec)
    elif sec<16: second(ax,sec-8)
    else: third(ax,sec-16)
    footer(ax,sec)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--poster",type=Path)
    cli.add_argument("--film",type=Path)
    cli.add_argument("--preview",type=Path)
    opt=cli.parse_args()
    fig,ax=make_panel()
    def check():
        fig.canvas.draw()
        for t in ax.texts:
            b=t.get_window_extent(renderer=fig.canvas.get_renderer())
            assert b.x0>=0 and b.x1<=SIZE and b.y0>=0 and b.y1<=SIZE, (t.get_text(),b)
    if opt.poster:
        poster(ax)
        check()
        fig.savefig(opt.poster,dpi=DPI)
    if opt.preview:
        opt.preview.mkdir(exist_ok=True)
        for frame in [0,72,164,200,304,372,450,525,665,719]:
            draw(ax,frame/FPS)
            check()
            fig.savefig(opt.preview/f"{frame:03}.png",dpi=DPI)
    if opt.film:
        command=["ffmpeg","-loglevel","error","-n","-f","rawvideo","-pix_fmt","rgba",
            "-s",f"{SIZE}x{SIZE}","-r",str(FPS),"-i","-","-c:v","libx264","-threads","3",
            "-preset","fast","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",str(opt.film)]
        with subprocess.Popen(command,stdin=subprocess.PIPE) as enc:
            for i in range(FPS*30):
                draw(ax,i/FPS)
                check()
                enc.stdin.write(fig.canvas.buffer_rgba())
            enc.stdin.close()
            if enc.wait()!=0:
                raise RuntimeError("encoding failed")


if __name__=="__main__":
    main()
