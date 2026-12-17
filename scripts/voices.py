"""Designed electronic sketch/production voices; no acoustic emulation claims."""
import numpy as np

SR = 48000
BEAT = 60 / 110
RNG = np.random.default_rng(7)


def configure(sample_rate, bpm, seed):
    global SR, BEAT, RNG
    SR = sample_rate
    BEAT = 60 / bpm
    RNG = np.random.default_rng(seed)


def hz(p):
    return 440*2**((p-69)/12)


def env(t,attack,hold,release):
    return np.minimum(t/attack,1)*np.exp(-np.maximum(t-hold,0)/release)


def synth(voice,p,dur,vel):
    f = hz(p)
    hold = dur*BEAT
    tails = dict(keys=2.2,lead=1.5,reply=1.6,pad=1.8,bass=.15,
                 kick=.55,snare=.35,hat=.13,openhat=.36)
    length = tails[voice] if voice in ['kick','snare','hat','openhat'] else hold+tails[voice]
    t = np.arange(round(length*SR),dtype=np.float64)/SR
    phase = 2*np.pi*f*t
    if voice == 'keys':
        # Tine-like FM with softened attack, decaying upper partials, stereo tremolo.
        mod = 1.2*np.sin(phase*2.002)*np.exp(-t*5.5)
        x = np.sin(phase+mod)*np.exp(-t*1.7)
        x += .13*np.sin(phase*3.001)*np.exp(-t*5)
        x *= env(t,.009,hold,.28)
        trem = .93+.07*np.sin(2*np.pi*4.2*t)
        x *= trem
    elif voice in ['lead','reply']:
        mod = .65*np.sin(phase*2)*np.exp(-t*6)
        x = np.sin(phase+mod)+.12*np.sin(phase*3)*np.exp(-t*5)
        x *= np.exp(-t*(2.1 if voice=='lead' else 3.0))*env(t,.007,hold,.21)
    elif voice == 'bass':
        x = np.sin(phase)+.23*np.sin(2*phase)*np.exp(-t*3)+.055*np.sin(3*phase)
        x *= env(t,.007,hold,.025)*(.85+.15*np.exp(-t*4))
    elif voice == 'pad':
        a = phase+.09*np.sin(2*np.pi*.32*t)
        x = np.stack([np.sin(a*.9991)+.14*np.sin(2*a*.9991),
                      np.sin(a*1.0009)+.14*np.sin(2*a*1.0009)],axis=1)
        x *= (env(t,.30,hold,.35)*(.95+.05*np.sin(2*np.pi*.19*t)))[:,None]
    elif voice == 'kick':
        x = np.sin(2*np.pi*(49*t+105*.026*(1-np.exp(-t/.026))))*np.exp(-t/ .105)
        n = RNG.standard_normal(len(t))
        x += .065*np.diff(n,prepend=0)*np.exp(-t/.005)
        x *= np.minimum(t/.0015,1)
    else:
        noise = RNG.standard_normal(len(t))
        high = noise-np.convolve(noise,np.ones(10)/10,mode='same')
        if voice == 'snare':
            clap = np.zeros_like(t)
            for pos,level in [(0,.45),(.011,.33),(.023,.3),(.034,.32)]:
                clap += level*np.exp(-np.maximum(t-pos,0)/.023)*(t>=pos)
            x = .3*high*(clap+.3*np.exp(-t/.065))
            x += .22*np.sin(2*np.pi*183*t)*np.exp(-t/.032)
            x *= np.minimum(t/.001,1)
        else:
            x = high*np.exp(-t/(.045 if voice=='openhat' else .017))*.33
            # Quiet inharmonic metallic partials keep noise from sounding like static.
            x += sum(.035*np.sin(2*np.pi*q*t) for q in [6320,8210,10980])*np.exp(-t/.018)
            x *= np.minimum(t/.0008,1)
    taper = np.minimum((length-t)/.014,1)
    x *= taper[:,None] if x.ndim==2 else taper
    return (x*(vel/127)**1.35).astype(np.float32)


def space(dry,voice,amount=1.0):
    result = dry.copy()
    if voice in ['bass','kick']:
        return result
    wet = amount * dict(keys=.14,lead=.24,reply=.30,pad=.22,snare=.07,hat=.035,openhat=.065)[voice]
    if voice in ['lead','reply','keys']:
        for beats,level in [(.75,.32),(1.5,.16),(2.25,.075)]:
            d = round(beats*BEAT*SR)
            result[d:] += dry[:-d,::-1]*wet*level
    # Diffuse, quiet early reflections; identical settings for reproducibility.
    for i in range(20):
        d = round((.041+i*.043+(.007 if i%2 else 0))*SR)
        g = wet*.13*np.exp(-i/6)
        result[d:] += dry[:-d,::-1 if i%2 else 1]*g
    return result
