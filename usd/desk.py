"""python desk.py OUT: one desk with a lamp and a clock, in 48 writings that must look the same, times four contents.
Writes the files, asks every library, and stores what each one says about the lamp and the clock."""
import sys, os, json, itertools
from engines import *
WAYS = {'place': ['on the desk', 'on its own'], 'way': ['straight', 'through a file'], 'arc': ['references', 'payload'],
        'clock': ['written here', 'class next door', 'other file'], 'dress': ['plain', 'in a variant']}
CONTENT = {'shot': ['shot has a say', 'asset only'], 'finish': ['brass', 'enamel']}
AT = {'on the desk': '/Desk/Tray/Lamp', 'on its own': '/Lamp'}
LOOK = '''class "Look"
{{
    over "Shade"
    {{
        color3f[] primvars:displayColor = [{0}]
    }}
}}
'''
def files(c):
    H = '#usda 1.0\n'; F = {}
    lamp = H + '''(
    defaultPrim = "Lamp"
)
def Xform "Lamp" (
    specializes = </Look>
    variants = {
        string finish = "brass"
    }
    prepend variantSets = "finish"
)
{
    def Cylinder "Stem"
    {
        double height = 40
        double radius = 0.8
    }
    def Cone "Shade"
    {
        double height = 14
        double radius = 11
    }
    variantSet "finish" = {
        "brass" {
            over "Stem"
            {
                color3f[] primvars:displayColor = [(0.83, 0.62, 0.27)]
            }
        }
        "enamel" {
            over "Stem"
            {
                color3f[] primvars:displayColor = [(0.93, 0.94, 0.95)]
            }
        }
    }
}
''' + LOOK.format('(0.05, 0.26, 0.24)')
    F['lamp.usda'] = lamp; to = '@lamp.usda@</Lamp>'
    if c['way'] == 'through a file':
        F['pass.usda'] = H + 'def "Pass" (\n    %s = @lamp.usda@</Lamp>\n)\n{\n}\n' % c['arc']; to = '@pass.usda@</Pass>'
    arc = '    prepend %s = %s\n' % (c['arc'], to) + '    variants = {\n        string finish = "%s"\n    }\n' % c['finish']
    names = AT[c['place']][1:].split('/'); body = ''
    for i, n in enumerate(names):
        t = '    ' * i; last = i == len(names) - 1
        body += t + ('def Xform "%s"' % n if not last else 'def "%s" (\n%s%s)' % (n, ''.join(t + l + '\n' for l in arc.splitlines()), t)) + '\n' + t + '{\n'
    for i in reversed(range(len(names))): body += '    ' * i + '}\n'
    shot = H + '(\n    endTimeCode = 72\n    startTimeCode = 0\n    subLayers = [\n        @motion.usda@ (offset = 24)\n    ]\n)\n' + body
    if c['shot'] == 'shot has a say': shot += LOOK.format('(0.62, 0.035, 0.022)')
    F['shot.usda'] = shot
    hand = lambda t: t + 'double xformOp:rotateZ.timeSamples = {\n' + t + '    0: 0,\n' + t + '    48: -360,\n' + t + '}\n' + t + 'uniform token[] xformOpOrder = ["xformOp:rotateZ"]\n'
    def dressed(t):
        if c['dress'] == 'plain': return '', hand(t)
        return ('    prepend variantSets = "pace"\n    variants = {\n        string pace = "even"\n    }\n', t + 'variantSet "pace" = {\n' + t + '    "even" {\n' + hand(t + '        ') + t + '    }\n' + t + '}\n')
    m, b = dressed('    '); meta = '(\n' + m + ')\n' if m else '\n'
    if c['clock'] == 'written here': F['motion.usda'] = H + 'def Xform "Clock"%s{\n%s}\n' % (' ' + meta if m else '\n', b)
    elif c['clock'] == 'class next door': F['motion.usda'] = H + 'def Xform "Clock" (\n    prepend references = </Pace>\n)\n{\n}\ndef Xform "Pace"%s{\n%s}\n' % (' ' + meta if m else '\n', b)
    else:
        F['motion.usda'] = H + 'def Xform "Clock" (\n    prepend references = @pace.usda@</Pace>\n)\n{\n}\n'; F['pace.usda'] = H + 'def Xform "Pace"%s{\n%s}\n' % (' ' + meta if m else '\n', b)
    return F
def cases():
    keys = list(WAYS) + list(CONTENT)
    for v in itertools.product(*WAYS.values(), *CONTENT.values()): yield dict(zip(keys, v))
if __name__ == '__main__':
    out = sys.argv[1]; C = list(cases()); P = []
    for i, c in enumerate(C):
        d = os.path.join(out, str(i)); os.makedirs(d, exist_ok=True)
        for f, t in files(c).items(): open(os.path.join(d, f), 'w').write(t)
        P.append(os.path.join(d, 'shot.usda'))
    R = {}
    for e in ('pixar', 'rust', 'rustfix', 'lightusd'):
        R[e] = []
        for c, a in zip(C, ask(e, P)):
            if 'fail' in a: R[e].append(a['fail']); continue
            q = a['prims']; at = AT[c['place']]; g = lambda p, k: (q.get(p, {}).get('attr', {}).get(k) or {})
            dc = 'primvars:displayColor'; h = g('/Clock', 'xformOp:rotateZ')
            R[e].append({'shade': g(at + '/Shade', dc).get('default'), 'stem': g(at + '/Stem', dc).get('default'), 'hand': h.get('times'), 'order': g('/Clock', 'xformOpOrder').get('default')})
    json.dump({'cases': C, 'says': R}, open(os.path.join(out, 'desk.json'), 'w'))
    import collections
    for e in R: print(e, collections.Counter(json.dumps(x) for x in R[e]).most_common(12))
