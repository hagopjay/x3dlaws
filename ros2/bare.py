"""python bare.py IN.urdf OUT.urdf   gives every link without <inertial> a mass of a microgram.
In URDF such a link has no mass, and PyBullet and DART take 1 kg for it. With this they read it right. The mass is not 0, since Gazebo refuses
a file where one link of mass 0 is fixed to another."""
import sys, xml.etree.ElementTree as E
def bare(text):
    r = E.fromstring(text, E.XMLParser(target=E.TreeBuilder(insert_comments=True))); n = 0
    for l in r.findall('link'):
        if l.find('inertial') is None: n += 1; l.insert(0, E.fromstring('<inertial><origin xyz="0 0 0" rpy="0 0 0"/><mass value="1e-9"/><inertia ixx="1e-12" ixy="0" ixz="0" iyy="1e-12" iyz="0" izz="1e-12"/></inertial>'))
    return E.tostring(r, encoding='unicode'), n
if __name__ == '__main__': t, n = bare(open(sys.argv[1]).read()); open(sys.argv[2], 'w').write(t); print(n, 'links written out')
