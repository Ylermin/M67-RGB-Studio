import colorsys
import math

EXTRA = {
    'aurora': 'Aurora Borealis',
    'galaxy': 'Galaxy',
    'nebula': 'Nebula',
    'cosmos': 'Cosmos',
    'ocean': 'Ocean',
    'deepsea': 'Deep Sea',
    'sunset': 'Sunset',
    'northern': 'Northern Lights',
    'storm': 'Thunderstorm',
    'clouds': 'Clouds',
    'spiral': 'Rainbow Spiral',
    'plasma': 'Plasma',
    'liquid': 'Liquid RGB',
    'morph': 'Color Morph',
    'flow': 'Gradient Flow',
    'vortex': 'Vortex',
    'meteor': 'Meteor Shower',
    'particles': 'Particle Flow',
    'scanner': 'Scanner',
    'dna': 'DNA Helix',
    'snake': 'Snake',
    'matrix': 'Matrix Rain',
    'glitch': 'Digital Glitch',
    'fire': 'Fire',
    'lava': 'Lava',
    'ripple': 'Ripple',
    'reactive_wave': 'Reactive Wave',
    'keyfade': 'Key Fade',
    'explosion': 'Reactive Explosion',
    'reactive_gradient': 'Reactive Gradient',
    'electric': 'Electric Pulse',
    'reactive_particles': 'Reactive Particles',
    'heatmap': 'Reactive Heatmap',
    'bass': 'Bass Pulse',
    'beat': 'Beat Wave',
    'spectrum': 'Audio Spectrum',
    'audio_gradient': 'Audio Gradient',
    'bars': 'Frequency Bars',
    'music_particles': 'Music Particles',
}
REACTIVE = {"reactive", "ripple", "reactive_wave", "keyfade", "explosion", "reactive_gradient", "electric", "reactive_particles", "heatmap"}
AUDIO = {"music", "bass", "beat", "spectrum", "audio_gradient", "bars", "music_particles"}

def wave(x): return .5 + .5 * math.sin(math.tau*x)
def noise(x): return (math.sin(x*12.9898)*43758.5453)%1
def smoothnoise(x):
    a=math.floor(x); f=x-a; f=f*f*(3-2*f)
    return noise(a)*(1-f)+noise(a+1)*f



def render(effect, t, mapping, base, speed=1, direction=1, intensity=1, frames=None, level=0, hits=None):
    phase = t * speed * direction * .16
    if effect == 'static':
        return base
    if effect == 'timeline':
        frames = frames or []
        if not frames:
            return base
        if len(frames) == 1:
            return frames[0]['colors']
        duration = max(.1, frames[-1]['time'])
        pos = (t * speed) % duration
        left = frames[0]
        if pos <= left['time']:
            return left['colors']
        for right in frames[1:]:
            if pos <= right['time']:
                f = (pos - left['time']) / (right['time'] - left['time'])
                return [[round(a + (b - a) * f) for a, b in zip(c, d)] for c, d in zip(left['colors'], right['colors'])]
            left = right
        return left['colors']
    if effect == 'dna':
        result = []
        p = t * (round(speed * 45) + 1) * 1000 / (512 * 256) * direction
        for k in mapping:
            x, y = k['px'], k['py']
            a = 10 + 51 * (.5 - .5 * math.cos(math.tau * ((x-7)*1.5/210 + p)))
            z = 71-a
            wa, wz = max(0, 1-abs(y-a)/16), max(0, 1-abs(y-z)/16)
            rung = 25/255 if ((x+7)//14)%3==1 and min(a,z)<y<max(a,z) else 0
            den = max(1,wa+wz+rung)
            result.append([round(max(0,min(1,intensity))*v/den) for v in
                           (255*wz+100*rung,234*wa+22*wz+100*rung,255*wa+141*wz+180*rung)])
        return result
    result = []
    for k, color in zip(mapping, base):
        x, y, i = k['px'] / 224, k['py'] / 72, k['index']
        hue, sat, value = colorsys.rgb_to_hsv(*(v / 255 for v in color))
        if effect in ('rainbow', 'horizontal', 'vertical'):
            hue, sat, value = (phase + (y if effect == 'vertical' else x if effect == 'horizontal' else i / 77)) % 1, .85, 1
        elif effect == 'breathing':
            value *= .08 + .92 * (.5 + .5 * math.sin(phase * math.tau))
        elif effect == 'gradient':
            hue, sat, value = (.72 + .18 * math.sin((x + phase) * math.tau)) % 1, .65, .9
        elif effect == 'comet':
            value = max(0, 1 - ((phase - x) % 1) * 5)
            hue, sat = .26, .65
        elif effect == 'rain':
            drop = (phase * 2 + math.sin(round(x * 16) * 41.3) * 19) % 1
            value = max(0, 1 - ((drop - y) % 1) * 6)
            hue, sat = (x + .55) % 1, .8
        elif effect == 'random':
            seed = smoothnoise(i*137 + t*speed*2)
            hue, sat, value = seed % 1, .8, .8
        elif effect == 'music':
            hue, sat = (.3 + x * .45) % 1, .75
            value = min(1, max(0, level * 5 - y * .6))
        elif effect == 'reactive':
            value = max(0, 1 - (t - (hits or {}).get(i, -100)) * speed * 1.8)
            hue, sat = .28, .6
        elif effect in EXTRA:
            r=math.hypot(x-.5,(y-.5)*.6); a=math.atan2((y-.5)*.6,x-.5)/math.tau
            z=phase; w=wave; n=smoothnoise; sat=.85
            if effect=='aurora': hue=.32+.43*w(x*.7+y*.8+z+w(x+z)*.3); value=.2+.8*w(y+x*.4+z*.6)
            elif effect=='galaxy': hue=.65+.22*w(a+z); value=.12+.88*n(i*91+z*2)**3
            elif effect=='nebula': hue=.68+.25*w(x+y+z); value=.15+.85*w(x*2+z+w(y*2-z)*.4)
            elif effect=='cosmos': hue=.55+.35*n(i*17+z); value=.12+.88*w(r*5-z*2)**4
            elif effect=='ocean': hue=.48+.15*w(x+z); value=.25+.75*w(x*2+y-z+w(y+z)*.3)
            elif effect=='deepsea': hue=.53+.13*w(y-z); value=.08+.72*w(r*3-z)**2
            elif effect=='sunset': hue=(.94+.20*w(y*.7+z*.3))%1; value=.35+.65*w(x*.5+z)
            elif effect=='northern': hue=.28+.38*w(x*2+z); value=.12+.88*w(y*2+z+w(x*3-z))**3
            elif effect=='storm': hue=.62; sat=.25+.65*w(x+z); value=.08+.92*n(z*9+i*.03)**5
            elif effect=='clouds': hue=.55+.09*w(x+y+z); sat=.25; value=.25+.75*w(x+z+w(y-z)*.5)
            elif effect=='spiral': hue=(a+r*2-z)%1; value=.9
            elif effect=='plasma': hue=(w(x*2+z)+w(y*2-z)+w(r*3+z))/3; value=.9
            elif effect=='liquid': hue=(x+z+w(y*2-z)*.4)%1; value=.35+.65*w(y+x+z)
            elif effect=='morph': hue=z%1; value=.9
            elif effect=='flow': hue=(.82+.25*w(x-z))%1; value=.9
            elif effect=='vortex': hue=(a-z)%1; value=.1+.9*w(a*3+r*4-z*2)**3
            elif effect=='meteor': hue=.58; value=max(.02,1-((z*2-x-y*.2)%1)*7)**2
            elif effect=='particles': hue=(n(i*19+z)+z)%1; value=n(i*43+z*8)**3
            elif effect=='scanner': hue=.01; value=max(.025,1-abs(x-w(z))*8)
            elif effect=='snake': hue=.31; value=max(.02,1-((z*2-i/77)%1)*8)
            elif effect=='matrix': hue=.32; value=max(.02,1-((z*3+n(round(x*15)*31)-y)%1)*5)**2
            elif effect=='glitch': hue=(.5+.45*n(i*31+z*12))%1; value=.1+.9*n(i*8+z*15)**3
            elif effect=='fire': value=.15+.85*n(i*17+z*9)*(.5+.5*(1-y)); hue=.02+.12*value
            elif effect=='lava': value=.15+.85*w(x*2+z+w(y-z)*.7); hue=.015+.095*value
            elif effect in REACTIVE:
                value=0; hue=.28
                for j, when in (hits or {}).items():
                    if not 0<=j<len(mapping): continue
                    age=max(0,(t-when)*speed); k2=mapping[j]; dist=math.hypot(x-k2['px']/224,(y-k2['py']/72)*.6)
                    if effect=='ripple': v=max(0,1-abs(dist-age*.6)*12)*max(0,1-age/1.6)
                    elif effect=='reactive_wave': v=max(0,1-abs(abs(x-k2['px']/224)-age*.6)*8)*max(0,1-age/2)
                    elif effect=='keyfade': v=max(0,1-age/2) if i==j else 0
                    elif effect=='explosion': v=max(0,1-dist*5-age)*w(dist*8-age*4)
                    elif effect=='reactive_gradient': v=max(0,1-dist*3-age); hue=(x+age*.3)%1
                    elif effect=='electric': v=max(0,1-age*2-dist*3)*w(i*.37-age*12); hue=.58
                    elif effect=='reactive_particles': v=max(0,1-age-dist*2)*n(i*31+age*8); hue=.8
                    else: v=max(0,1-age/5) if i==j else 0; hue=.03
                    value=max(value,v)
            elif effect in AUDIO:
                bands=level if isinstance(level,(tuple,list)) else [level]*3; low,mid,high=bands
                if effect=='bass': hue=.96; value=min(1,low*3)*w(r*2-z)
                elif effect=='beat': hue=(z+x)%1; value=min(1,low*4)*w(x-z*3)
                elif effect=='spectrum': hue=x*.7; value=min(1,bands[min(2,int(x*3))]*4)*max(0,1-y)
                elif effect=='audio_gradient': hue=(.55+x*.3+mid*.4)%1; value=min(1,(low+mid+high)*1.5)
                elif effect=='bars': hue=.3+x*.4; value=max(0,min(1,(bands[min(2,int(x*3))]*4-y)*5))
                else: hue=(i/77+z)%1; value=min(1,high*5)*n(i*21+z*8)**2
        rgb = colorsys.hsv_to_rgb(hue, sat, max(0,min(1,value * intensity)))
        result.append([max(0, min(255, round(v * 255))) for v in rgb])
    return result
