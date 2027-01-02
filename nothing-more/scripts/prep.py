#!/usr/bin/env python3
"""Cut, HDR->SDR convert, stabilise, reframe, grade and upscale every shot.
usage: prep.py <uploads dir> [shot ids...]"""
import glob,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
SRC=sys.argv[1]; ONLY=sys.argv[2:]; OUT="public/shots"; TMP=os.environ.get("TMPDIR","/tmp"); W,H=2160,3840
# id: (clip, src in, out duration, speed, crop width 0-1, cx, cy, stabilise, grade, extra)
S={
"A1":("7249",11.2,2.6,1,1,0.5,0.5,0,"kitchen",""),
"A2":("6611",.55,2.1,1,.64,.42,.36,1,"butter",""),
"A3":("6615",6.35,2.1,1,.74,.40,.62,1,"oil",""),
"A4":("7249",4.5,1.6,1,1,0.5,0.5,0,"kitchen",""),
"A5":("6611",3.5,1.1,1,.66,.60,.38,1,"butter",""),
"A6":("6615",2.95,1.1,1,.72,.42,.52,1,"oil",""),
"A7":("6615",7.3,1.1,1,.62,.48,.58,1,"oil",""),
"A8":("6611",6.0,.85,1,0.72,0.45,0.44,1,"butter",""),
"A9":("7249",14.35,.85,1,.56,.50,.52,0,"kitchen",""),
"B1":("6635",5.1,1.1,1,.72,.42,.64,1,"sample",""),
"B2":("6645",.15,2.1,1,.86,.50,.42,1,"day",""),
"B3":("7293",1.7,1.1,1,.84,.48,.56,1,"fair",""),
"B4":("7293",7.6,1.1,1,.80,.52,.60,1,"fair",""),
"C1":("6615",6.3,2.8,.75,.40,.46,.64,1,"oil","gblur=sigma=7,"),
"C2":("7249",6.7,2.1,1,1,0.5,0.5,0,"kitchen",""),
"T1":("6611",1.3,.6,1,0.78,0.47,0.42,1,"butter",""),
"T2":("6615",8.4,.6,1,0.8,0.5,0.58,1,"oil",""),
"T3":("7249",2.4,.6,1,0.92,0.5,0.52,0,"kitchen",""),
"T4":("7249",9.25,.6,1,0.92,0.5,0.54,0,"kitchen",""),
"T5":("7249",12.5,3.15,.78,0.92,0.5,0.5,0,"kitchen",""),
"G1":("7787",.25,1.65,1,.76,.50,.66,0,"garden",""),
"G2":("7796",10.55,1.5,.60,.72,.50,.70,0,"garden",""),
"G3":("7785",.05,1.5,1,.74,.50,.66,0,"garden",""),
"D1":("7784",4.15,2.9,.95,0.84,0.56,0.62,0,"garden",""),
"D2":("7794",.4,1.9,.9,0.86,0.47,0.62,0,"garden",""),
"M1":("7293",3.3,1.8,1,.84,.52,.58,1,"fair",""),
"N1":("6643",.03,1.6,1,.80,.50,.43,1,"day",""),
"J1":("6621",2.9,1.4,1,.86,.50,.46,1,"sample",""),
"M2":("7293",8.7,1.5,1,.84,.50,.58,1,"fair",""),
"K0":("7747b",.45,1.15,1,1,.5,.5,1,"pack","huesaturation=hue=-8:saturation=-0.28:colors=y,"), # 4K original, trimmed
"K1":("7747",6.55,1.6,.62,0.62,0.655,0.52,1,"pack","huesaturation=hue=-8:saturation=-0.28:colors=y,"),
"K2":("5636",4.45,.9,.9,.50,.56,.74,1,"plant",""),
"K3":("5634",.15,1.6,.8,.46,.69,.755,1,"plant",""),
"R1":("5644",1.0,1.1,.8,.64,.62,.76,1,"plant",""),
"R2":("5647",1.3,7.75,.5,1,.5,.5,1,"hero",""),
}
# overhead label shot turned so the NOTHING MORE sticker reads upright
TURN={"K0":"crop=1374:1374:329:1517,rotate=52.5*PI/180:bilinear=1,crop=680:1208:347:83,format=gbrp,split[p][q];[q]gblur=sigma=17[r];[p][r]blend=all_expr='A+(B-A)*clip((Y/H-0.6)/0.06,0,1)',","K1":"crop=560:560:150:460,rotate=200*PI/180:bilinear=1,crop=314:560:122:0,"}
HDR="zscale=t=linear:npl=400,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p10le,"
G={ # per-location correction
"kitchen":"eq=brightness=0.02:contrast=1.06:saturation=0.86,colorbalance=rm=.03:bm=-.02",
"butter":"eq=brightness=-0.02:contrast=1.04:saturation=0.80,huesaturation=hue=-6:saturation=-0.1:colors=y,colorbalance=rm=.07:bm=-.05:rs=.03:bs=-.03",
"oil":"eq=brightness=0.0:contrast=1.03:saturation=0.82",
"sample":"eq=brightness=-0.01:contrast=1.06:saturation=0.72,colorbalance=rm=.03:bm=-.05",
"day":"eq=brightness=0.01:contrast=1.02:saturation=0.76,huesaturation=saturation=-0.25:colors=m+r",
"fair":"eq=brightness=0.01:contrast=1.0:saturation=0.78,huesaturation=saturation=-0.38:colors=b+m+c,colorbalance=rm=.02:bm=-.03",
"garden":"eq=brightness=0.03:contrast=1.06:saturation=0.90,huesaturation=hue=-8:saturation=-0.22:colors=g,colorbalance=rm=.05:bm=-.06:rh=.04:bh=-.05",
"pack":"eq=brightness=0.05:contrast=1.08:saturation=0.84,colorbalance=rm=.02:bm=-.02",
"plant":"eq=brightness=-0.03:contrast=1.04:saturation=0.80,huesaturation=hue=-10:saturation=-0.35:colors=g+y,colorbalance=rm=.04:bm=-.03",
"hero":"eq=brightness=-0.01:contrast=1.05:saturation=0.86,huesaturation=hue=-8:saturation=-0.34:colors=g+y,colorbalance=rm=.04:bm=-.03",
}
# shared look: soft toe, rolled highlights, warm highs / olive shadows
LOOK="curves=master='0/0.025 0.25/0.235 0.5/0.505 0.78/0.80 1/0.965',colorbalance=rs=.012:gs=.010:bs=-.018:rh=.018:bh=-.025"
def run(a): subprocess.run(a,check=True)
SOFT={"7249","7747","7784","7794","5647"} # 720p copies
def one(k):
    c,ss,d,sp,w,cx,cy,st,g,ex=S[k]; f=glob.glob(f"{SRC}/*IMG_{c}.*")[0]; hdr="arib" in subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=color_transfer","-of","csv=p=0",f],capture_output=True,text=True).stdout
    srcd=d*sp+.1; pre=(HDR if hdr else "")
    base=["ffmpeg","-v","error","-y","-threads","2","-ss",str(ss),"-t",str(srcd),"-i",f]
    stab=""
    if st:
        trf=f"{TMP}/{k}.trf"; run(base+["-an","-vf",f"vidstabdetect=shakiness=6:accuracy=12:result={trf}","-f","null","-"])
        stab=f"vidstabtransform=input={trf}:smoothing=18:maxangle=0.05:zoom=3:optzoom=0:crop=black:interpol=bicubic,"
    x=max(0,min(1-w,cx-w/2)); y=max(0,min(1-w,cy-w/2))
    vf=(f"{pre}{stab}{TURN.get(k,'')}crop=trunc(iw*{w}/2)*2:trunc(ih*{w}/2)*2:iw*{x}:ih*{y},setpts=(PTS-STARTPTS)/{sp},fps=30,"
        f"{"hqdn3d=.8:.6:2:2" if c in SOFT else "hqdn3d=1.5:1.2:3:3"},{ex}{G[g]},{LOOK},{"cas=0.45," if c in SOFT else ""}scale={W}:{H}:flags=lanczos,unsharp=5:5:0.35:3:3:0,format=yuv420p")
    run(base+["-an","-vf",vf,"-frames:v",str(round(d*30)),"-c:v","libx264","-preset","veryfast","-crf","15","-g","15","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv",f"{OUT}/{k}.mp4"])
    return k
with ThreadPoolExecutor(4) as p:
    for k in p.map(one,ONLY or S): print(k,end=" ",flush=True)
