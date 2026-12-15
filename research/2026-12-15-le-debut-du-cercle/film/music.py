"""Counterturn. An original 40-second instrumental score, stereo 48 kHz."""
from array import array
import math
import sys
import wave

rate = 48000
n = 40 * rate
left = array('f', [0.0]) * n
right = array('f', [0.0]) * n


def sound(time, key, strength, pan=0, sustained=False):
    f = 440 * 2**((key-69)/12)
    w = 2 * math.pi * f / rate
    start = round(time*rate)
    lg,rg = math.cos((1+pan)*math.pi/4),math.sin((1+pan)*math.pi/4)
    duration = 3.2 if not sustained else 5.5
    fall = 1.9 if not sustained else .68
    rise = 480.0 if not sustained else 2.7
    speed = math.exp(-fall/rate)
    attack = math.exp(-rise/rate)
    damp = math.exp(-4.5/rate)
    down = 1.0
    up = 1.0
    high = 1.0
    norm = strength * (.9 if not sustained else 1.)
    stop = min(n, start + round(duration*rate))
    sin = math.sin
    for j in range(start,stop):
        x = w * (j-start)
        envelope = norm * down * (1-up)
        if stop-j < 3600:
            envelope *= (stop-j)/3600
        y = sin(x)+.35*sin(2.001*x)+.09*sin(3.003*x)
        if not sustained:
            y += high * (.24*sin(3.973*x)+.13*sin(6.015*x))
        else:
            y += .30*sin(1.0041*x)
        left[j] += lg * envelope * y
        right[j] += rg * envelope * y
        down *= speed
        up *= attack
        high *= damp


# Two-bar cells rotate through a small set of pitches. Leave air for the numbers.
cells = [
    (38,45,53, [69,72,76,74]),
    (34,41,50, [65,69,72,69]),
    (36,43,52, [67,64,62,60]),
    (41,48,57, [69,72,76,79]),
    (33,40,48, [64,67,71,69]),
    (38,45,53, [69,72,74,76]),
    (34,41,50, [69,65,72,69]),
    (36,43,52, [67,72,69,64]),
    (33,40,55, [64,67,71,73]),
    (38,45,53, [74,69,65,62]),
]
for i,(bass,fifth,third,melody) in enumerate(cells):
    time = i*4
    sound(time,bass,.50,-.15,True)
    sound(time+.09,fifth,.28,.27,True)
    sound(time+.29,third,.22,-.49,True)
    for j,note in enumerate(melody):
        sound(time+[.13,.89,1.64,2.65][j],note,[.47,.32,.35,.43][j],[.22,-.37,.26,-.17][j])
    if i<9:
        sound(time+3.22,third+12,.15,.6)

for t,key,level,pos in [(.53,86,.105,.38),(5.06,81,.115,-.58),(5.67,84,.10,.49),
        (10.41,79,.113,-.51),(10.81,79,.096,0),(11.20,79,.116,.54),
        (17.23,83,.13,.25),(22.7,77,.13,-.4),(24.5,74,.22,-.42),
        (24.9,76,.165,0),(25.69,74,.24,.42),(30.66,81,.12,-.3),(34.9,85,.11,.3)]:
    sound(t,key,level,pos)

# Separate early reflection and short stereo tail.
for delay, gain in ((.177,.11),(.298,.08),(.449,.06)):
    step = round(delay*rate)
    for j in range(step,n):
        left[j] += gain*right[j-step]
        right[j] += gain*left[j-step]

peak = max(max(left),max(right),-min(left),-min(right))
scale = .76*32767/peak
pcm = array('h')
for j,(l,r) in enumerate(zip(left,right)):
    fade = min(1,j/(rate*.05),(n-1-j)/(rate*1.47))
    f = scale * (.5-.5*math.cos(math.pi*fade))
    pcm.append(round(l*f))
    pcm.append(round(r*f))
if sys.byteorder=='big':
    pcm.byteswap()
with wave.open(sys.argv[1],'wb') as out:
    out.setparams((2,2,rate,n,'NONE','not compressed'))
    out.writeframes(pcm.tobytes())
