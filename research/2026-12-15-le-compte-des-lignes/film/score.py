"""Margins. An original 32-second instrumental cue.

Run with Python 3, NumPy and ffmpeg. All pitches, gestures, room responses and
instrument excitations are synthesized here. No sound library is required.
"""
from pathlib import Path
import hashlib
import json
import math
import re
import subprocess
import numpy as np

HOME = Path(__file__).resolve().parent
WAV = HOME / 'Margins.wav'
RATE = 48000
DURATION = 32
N = DURATION * RATE
rng = np.random.default_rng(408146)
TAU = math.tau
mix = np.zeros((N, 2))
foley = np.zeros_like(mix)


def pitch(note):
    key = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)[note[0]]
    key += note.count('#') - note.count('b') + (int(note[-1])+1)*12
    return 440.0 * 2.0**((key - 69) / 12.0)


def clock(duration):
    return np.arange(round(duration*RATE)) / RATE


def ease(y):
    u = np.clip(y, 0, 1)
    return u*u*(3 - 2*u)


def fade(t, attack, release):
    return ease(t/attack)*ease((t[-1]-t)/release)


def place(bus, start, wave, pan):
    first = round(start*RATE)
    n = min(len(wave), N-first)
    phi = (pan+1)*math.pi/4
    bus[first:first+n, 0] += math.cos(phi)*wave[:n]
    bus[first:first+n, 1] += math.sin(phi)*wave[:n]


def breath(t, lo, hi, power=2):
    """Band-shaped noise normalized before amplitude envelopes."""
    nf = np.fft.rfftfreq(len(t), 1/RATE)
    response = (nf/(nf+lo))**2 / np.sqrt(1 + (nf/hi)**(2*power))
    wave = np.fft.irfft(np.fft.rfft(rng.normal(size=len(t)))*response, n=len(t))
    return wave / np.std(wave)


def wood(f):
    # Broad soundboard and body resonances, kept fixed across the score.
    peaks = [(112, .27, 23), (212, .33, 48), (420, .26, 63),
             (705, .25, 110), (1160, .18, 135)]
    return .83 + sum(a/(1 + ((f-c)/w)**2) for c,a,w in peaks)


def key_on(start, note, vel, duration, muted=False):
    """Short felt-hammer notes and finger-damped plucks with a common body."""
    hz = pitch(note)
    t = clock(duration)
    wave = np.zeros_like(t)
    fundamental = hz * 2**(rng.normal(0, .55)/1200)
    strike = rng.uniform(.17, .24) if muted else rng.uniform(.109, .135)
    stiffness = .000048 + .000035*(hz/310)**1.65
    decay = (1.05 if muted else 2.05)*(180/hz)**.28
    initial = rng.uniform(.0035, .006) if muted else rng.uniform(.004, .008)
    spread = rng.uniform(.00068, .00142)
    for h in range(1, 15):
        freq = fundamental*h*math.sqrt(1+stiffness*(h*h-1))
        if freq > 4200:
            break
        # Soft felt preferentially absorbs the highest modes. Two slightly
        # unequal bridge paths let the lower partials ring and slowly beat.
        gain = math.sin(math.pi*h*strike)/(h**1.61*math.sin(math.pi*strike))
        gain *= wood(freq)*math.exp(-freq/(1420+1250*vel))
        phase = rng.normal(0, .09)*h**.5
        arg = TAU*freq*t
        tone = np.sin(arg+phase)
        if h <= 5 and not muted:
            tone *= .64
            tone += .36*np.sin(arg*(1+spread)+phase+.054)
        rate = (1+.21*(h-1)+.009*h*h)/decay
        wave += gain*tone*(.62*np.exp(-rate*t)+.30*np.exp(-3.6*rate*t)+
                            (.19+.15*min(h,6))*np.exp(-(14+1.45*h)*t))
    wave *= fade(t, initial, min(.42, duration*.40))
    # Mechanical thumps and fibre noise live below the pitched transient.
    s = clock(.14)
    knock = breath(s, 72, 430, 3)*.145 + breath(s, 900, 2180, 3)*.035
    # The hammer excites the body between the pitched modes as well.
    for f, gain in ((128,.14), (249,.07), (381,.049), (628,.031), (902,.019)):
        knock += gain*np.sin(TAU*f*s + .44)*np.exp(-s/.072)
    wave[:len(s)] += knock*fade(s,.003,.034)*np.exp(-s/.026)
    pan = np.clip(.19*math.log2(hz/240)+rng.normal(0,.027), -.32, .34)
    place(mix, start, wave*vel*(.85 if muted else 1.), pan)


def arco(start, note, length, strength, pan, attack=.83, release=1.05):
    """A quiet divided string line, staggered bow changes and restrained vibrato."""
    hz = pitch(note)
    t = clock(length)
    env = fade(t, attack, release)
    centre = rng.uniform(.45,.62)*length
    env *= .77 + .23*np.cos((t-centre)*math.pi/length*1.52)
    for player in (-1, 1):
        drift = rng.uniform(.14,.29)
        freq = hz*2**((player*rng.uniform(1.8,3.9))/1200.)
        vib = .00145*np.sin(TAU*rng.uniform(4.4,5.4)*t+rng.random()*TAU)*ease(t/.87)
        vib += .00163*np.sin(TAU*drift*t+rng.random()*TAU)
        phase = (TAU*freq/RATE)*np.cumsum(1+vib)+rng.random()*TAU
        voice = np.zeros_like(t)
        for h in range(1,14):
            f = h*freq
            a = wood(f)*math.exp(-f/1430)/h**1.16
            voice += a*np.sin(h*phase+rng.normal(0,.23))
        voice += .054*breath(t, 210, 1000, 3)+.009*breath(t, 1250, 3070, 3)
        amp = .94+.06*np.cos(TAU*rng.uniform(.28,.55)*t+rng.random()*TAU)
        place(mix,start,.63*strength*voice*env*amp,pan+player*.17)


def sweep(start, duration, strength, pan):
    """A paper leaf bending, creasing, then coming to rest."""
    t = clock(duration)
    u = t/duration
    bend = breath(t,140,570,3)
    fibres = breath(t,960,3180,3)
    tiny = rng.uniform(.12, .88, 42)
    flutter = sum(rng.uniform(.03,.26)*np.exp(-((u-x)/rng.uniform(.002,.024))**2)
                  for x in tiny)
    env = (.65*np.exp(-((u-.33)/.19)**2)+.94*np.exp(-((u-.72)/.105)**2))
    sound = (.61*bend+.39*fibres)*env*fade(t,.16*duration,.22*duration)*(.55+flutter)
    place(foley,start,strength*sound*(1-u),pan)
    place(foley,start,strength*sound*u,-pan)


def write(start, lengths, pan):
    """Short irregular pen movements. The grain is noise, never a pitched click."""
    for duration in lengths:
        t = clock(duration)
        u = t/duration
        grain = (.34*breath(t,1400,3910,3)+.42*breath(t,690,1770,3)+
                 .27*breath(t,120,620,3))
        friction = rng.uniform(.014,.027)*grain*(.45+.55*np.sin(math.pi*u))
        friction *= 1+.2*np.sin(TAU*rng.uniform(19,39)*t+u*u*3)
        place(foley,start,friction*fade(t,.012,.024),pan)
        start += duration+rng.uniform(.037,.099)
        pan += .023


def compose():
    # A small interval repeats an octave away, like the neighboring marks.
    # Sustain the low string just beyond each change in the keyboard.
    chord = [
        (0.00, 'C3', 'G3', 'D4', 'E4', 'B3'),
        (3.82, 'A2', 'E3', 'C4', 'D4', 'G3'),
        (7.98, 'F2', 'C3', 'A3', 'G4', 'E4'),
        (11.32, 'D3', 'A3', 'E4', 'F4', 'C4'),
        (14.97, 'G2', 'D3', 'A3', 'B3', 'D4'),
        (18.39, 'B2', 'F#3', 'B3', 'D4', 'A3'),
        (21.87, 'E2', 'B2', 'G3', 'C4', 'B3'),
        (25.62, 'F2', 'C3', 'G3', 'A3', 'E4'),
        (28.12, 'C3', 'G3', 'D4', 'E4', 'D4')]
    for i,(s,bass,fifth,first,second,tail) in enumerate(chord):
        end = chord[i+1][0] if i+1<len(chord) else 32.
        hold=end-s
        arco(s,bass,hold+.87,.177,-.18,.58,1.16)
        arco(s+.29,fifth,hold+.68,.102,.29,.74,1.27)
        if i in [0,2,3,6,7,8]:
            arco(s+.79,tail,hold+.48,.054,-.23,.8,.85)
        for offset,note,velocity,release in [
            (.019,bass,.40,3.5),(.13,fifth,.25,2.22),(.46,first,.40,2.42),
            (1.24,second,.45,2.24),(hold*.71,tail,.25,1.63)]:
            key_on(s+offset,note,velocity,release)
        if i in (2,3,4,5,6):
            for j,n in enumerate([fifth,first,bass,fifth]):
                key_on(s+.75+j*.58,n,[.106,.151,.182,.15][j],.65,True)
    for offset,note in [(2.35,'G4'),(3.03,'E4'),(6.13,'G4'),(6.82,'E4'),(10.02,'D4'),
                        (16.79,'G4'),(17.37,'E4'),(19.98,'F#4'),(20.72,'D4'),
                        (23.72,'G4'),(24.35,'E4'),(25.13,'D4'),(27.39,'C4')]:
        key_on(offset,note,.247,1.76)
    sweep(3.16,.89,.063,.37)
    write(4.61,[.29,.22,.37,.31,.19,.41],-.44)
    sweep(7.48,.9,.052,-.23)
    write(9.21,[.27,.26],-.18)
    write(11.61,[.27,.26],.24)
    sweep(14.32,1.,.048,-.14)
    sweep(20.22,.65,.043,.36)
    sweep(25.14,.88,.072,-.36)


def room():
    """Small timber room with discrete first reflections and a diffuse tail."""
    size = 2**21
    for side in range(2):
        t = clock(2.35)
        tail = (.68*breath(t,80,2150,3)*np.exp(-t/.282) +
                .37*breath(t,620,4280,3)*np.exp(-t/.173))
        tail *= ease((t-.026)/.043)*ease((t[-1]-t)/.34)
        tail *= .092/np.linalg.norm(tail)
        for ms, amplitude in [(13,.12),(19,.082),(30,-.071),(37,.066),(54,.045),(79,-.036)]:
            sample = round((ms+rng.uniform(-2.3,2.3))*RATE/1000)
            tail[sample] += amplitude
        source = mix[:,side]*.66 + mix[:,1-side]*.34 + foley[:,side]*.37
        wet = np.fft.irfft(np.fft.rfft(source,size)*np.fft.rfft(tail,size),size)[:N]
        yield wet


def encode(raw):
    # A static gain preserves the dynamics. Measure twice on the actual 24-bit render.
    common = ['ffmpeg','-hide_banner','-nostats']
    subprocess.run(common+['-loglevel','error','-y','-f','f32le','-ar',str(RATE),
                   '-ac','2','-i','pipe:0','-map_metadata','-1','-fflags','+bitexact',
                   '-c:a','pcm_s24le',str(WAV)], input=raw.astype('<f4').tobytes(),check=True)
    proc = subprocess.run(common+['-i',str(WAV),'-af',
                          'loudnorm=I=-18:TP=-1.5:LRA=11:print_format=json',
                          '-f','null','-'],capture_output=True,check=True,text=True)
    values = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}',proc.stderr).group())
    return {key:float(values['input_'+key]) for key in ('i','tp','lra')}


def master():
    compose()
    stereo = mix+np.column_stack(list(room()))+.64*foley
    t = np.arange(N)/RATE
    stereo *= (ease(t/.041)*ease((31.84-t)/2.15))[:,None]
    stereo = 1.63*np.tanh(stereo/1.63)
    stereo *= .81/np.max(np.abs(stereo))
    first = encode(stereo)
    gain = min(-18-first['i'],-1.82-first['tp'])
    final = encode(stereo*10**(gain/20))
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
          '-show_entries','stream=duration,duration_ts,sample_rate,channels,bits_per_sample,codec_name',
          '-of','json',str(WAV)]))['streams'][0]
    assert int(info['duration_ts']) == N and int(info['sample_rate']) == RATE and info['channels']==2
    assert abs(final['i']+18)<.3 and final['tp']<=-1.5
    assert WAV.read_bytes()[-round(.16*RATE)*6:] == bytes(round(.16*RATE)*6)
    report = dict(file=WAV.name,format=info,integrated_LUFS=final['i'],true_peak_dBTP=final['tp'],
        loudness_range_LU=final['lra'],tail_silence_s_min=.16,
        analysis='FFmpeg loudnorm, input measurements on rendered PCM',
        sha256=hashlib.sha256(WAV.read_bytes()).hexdigest())
    print(json.dumps(report,indent=2))
    (HOME/'metrics.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    master()
