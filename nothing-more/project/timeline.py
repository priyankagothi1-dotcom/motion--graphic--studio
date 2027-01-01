"""NOTHING MORE - single source of truth for the edit. All times in seconds."""
FPS = 30
DUR = 44.5
BEAT = 0.805   # 74.5 BPM; every cut sits on this grid
# name: clip, in-point, speed, start, end  (pre-roll/tail handles via `lead`/`tail` for overlaps)
SHOTS = {
 'A': dict(clip='IMG_7785.mp4', t=0.05, speed=0.48, a=0, b=4.83),
 'B': dict(clip='IMG_7787.mp4', t=0.10, speed=0.40, a=4.83, b=7.245),
 'C': dict(clip='IMG_7787.mp4', t=5.20, speed=0.58, a=7.245, b=9.66),
 'D': dict(clip='IMG_7791.mp4', t=5.15, speed=0.50, a=9.66, b=12.075),
 'E': dict(clip='IMG_7796.mp4', t=7.55, speed=0.62, a=12.075, b=15.7),
 'F': dict(clip='IMG_7797.mp4', t=4.35, speed=0.55, a=15.7, b=20.125),
 'G': dict(clip='IMG_7783.mp4', t=2.50, speed=0.62, a=20.125, b=22.54),
 # licensed live-action ingredient B-roll (Pexels licence); crop = x-centre of the 9:16 window
 'P': dict(clip='licensed/pexels_3191750_butter.mp4', t=0.6, speed=1.0, a=22.54, b=23.75, crop=.64),
 'Q': dict(clip='licensed/pexels_5657574_oil.mp4', t=2.1, speed=.6, a=23.75, b=24.955, crop=.475),
 'R': dict(clip='licensed/pexels_1494270_herbs.mp4', t=6.0, speed=.8, a=24.955, b=26.565, crop=.5),
 'J': dict(clip='IMG_5635.mov', t=0.0,  speed=0.55, a=27.0, b=32.2),
 'K': dict(clip='IMG_5644.mov', t=0.30, speed=0.42, a=32.2, b=37.03),
 'L': dict(clip='IMG_7796.mp4', t=10.85,speed=0.50, a=37.03, b=39.445),
 'M': dict(clip='IMG_5647.mp4', t=3.90, speed=0.25, a=39.445, b=44.5),
}
def nframes(s): 
    d=SHOTS[s]; return int(round((d['b']-d['a'])*FPS))+(10 if s not in 'M' else 1)

MSTEP={'M':8,'K':4,'A':6}
def mkeys(s): n=nframes(s); return sorted(set(list(range(0,n,MSTEP.get(s,12)))+[n-1]))
