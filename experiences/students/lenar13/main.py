# -*- coding: utf-8 -*-
# Copyright (c) 2026 lenar13
# SPDX-License-Identifier: GPL-3.0-only
# Project: Chmury myśli / Clouds of Thought
#
# Na podstawie przykładu „Liście na strumieniu – alfa 0.1”
# (examples/leaves_on_stream/liscie_na_strumieniu_alpha_01.py) i szablonu
# template/main.py (XR Living Lab IP PAN, GPL-3.0). Funkcje start_display()
# i ControllerButtons przejęto bez zmian z szablonu; stopkę markerów BIOPAC
# (marker, ttl_tick, marker_error, marker_shutdown) przejęto z szablonu
# z niewielkimi zmianami. Zmiany lenar13:
#   2026-12-13 – malowane niebo, wyspa w chmurach, chmury myśli, słońce,
#                odległe wyspy, własny pejzaż dźwiękowy, nowe komunikaty;
#   2026-12-14 – trzy etapy sesji (wprowadzenie, ćwiczenie, zakończenie),
#                pokazowa chmura, pasek postępu, zmiany otoczenia w zakończeniu,
#                markery START/END/ABORT/RESET/TEST i zdarzeń hipotezy,
#                bezpieczne wyjście ESC z markerem ABORT.
"""Chmury myśli — wersja 0.3 beta / WorldViz Vizard 8.3.1 / Windows.

Uruchom F5 w Vizardzie i wybierz Desktop lub VR (OpenXR).
Sesja ok. 5 min: wprowadzenie (45 s), ćwiczenie (195 s), zakończenie (60 s).
ENTER: start; SPACJA: chmura; P: pauza; R: przerwij i reset; T: marker testowy;
H: napisy; M: dźwięk; strzałki: rozglądanie (pełny obrót); HOME: przywróć widok;
ESC: przerwij (marker ABORT) i wyjdź. Markery: MARKER_MODE = 'OFF' / 'TTL' / 'NDT'.
Quest 3 (Link/Air Link): A start, spust wypuszcza chmurę, B pauza.

Scena jest proceduralna (bez modeli i tekstur). Dźwięki w assets/ są
własnym, wygenerowanym materiałem (zob. pl/LICENCJE_ZASOBOW.md).
Nie zapisuje treści myśli ani danych użytkownika.
Prototyp badawczy, nie zwalidowana interwencja kliniczna.

Źródła API:
https://docs.worldviz.com/vizard/latest/commands/viz/startLayer.htm
https://docs.worldviz.com/vizard/latest/commands/viz/vertex.htm
https://docs.worldviz.com/vizard/latest/commands/viz/addText3D.htm
https://docs.worldviz.com/vizard/latest/commands/vizact/onupdate.htm
https://docs.worldviz.com/vizard/latest/commands/viz/addAudio.htm
"""
import math
import os
import random
import time
import viz
import vizact

# --- Przejęte bez zmian z template/main.py (XR Living Lab IP PAN, GPL-3.0) ---
# Shared startup pattern / Wspolny schemat uruchomienia (WorldViz Vizard 8.3.1).
import viz
import vizact
import vizinput

def start_display():
    choice = vizinput.choose('Display mode / Tryb wyswietlania',
                             ['Desktop / Monitor', 'VR / Gogle (OpenXR)'])
    viz.setMultiSample(4)
    viz.setOption('viz.default_key.quit', 0)
    viz.go()
    hmd = None
    if choice == 1:
        try:
            import openxr
            openxr.config.AssignDefaultInputActions = True
            client = openxr.getClient()
            if client is None:
                raise RuntimeError('No OpenXR runtime / Brak runtime OpenXR')
            for space in (openxr.REFERENCE_SPACE_STAGE, openxr.REFERENCE_SPACE_LOCAL_FLOOR):
                if client.isReferenceSpaceSupported(space):
                    client.setReferenceSpace(space)
                    break
            else:
                raise RuntimeError('Floor tracking unavailable / Brak sledzenia podlogi')
            hmd = openxr.HMD(window=viz.MainWindow)
            head = hmd.getSensor()
            if head is None:
                raise RuntimeError('No head sensor / Brak sensora glowy')
            hmd.setMonoMirror(True)
            viz.mouse.setOverride(viz.ON)
            link = viz.link(head, viz.MainView)
            print('VR / Gogle: OpenXR')
            return ('VR', openxr, client, hmd, link)
        except Exception as exc:
            if hmd is not None:
                try:
                    hmd.remove()
                except Exception:
                    pass
            print('VR failed; desktop fallback / Blad VR; tryb desktop:', exc)
    viz.mouse.setOverride(viz.ON)
    viz.MainView.setPosition([0,1.55,0])
    print('Desktop / Monitor')
    return ('DESKTOP', None, None, None, None)

class ControllerButtons:
    # Rising edges only; ignore held buttons on focus regain.
    # Tylko nowe nacisniecia; ignoruj przytrzymanie po odzyskaniu fokusu.
    def __init__(self, display, bindings):
        self.mode, self.xr, self.client, self.hmd, self.link = display
        self.bindings = bindings
        self.previous = None
        self.warned = False

    def update(self):
        if self.mode != 'VR':
            return
        try:
            if self.client.getSessionState() != self.xr.SESSION_STATE_FOCUSED:
                self.previous = None
                return
            right = self.xr.getRightHand()
            if right is None:
                self.previous = None
                return
            current = [bool(right.getInputState(getattr(self.xr, name)))
                       for name, callback in self.bindings]
        except Exception as exc:
            self.previous = None
            if not self.warned:
                print('Controller unavailable; use keyboard / Kontroler niedostepny; uzyj klawiatury:', exc)
                self.warned = True
            return
        previous = self.previous
        self.previous = current
        if previous is not None:
            for i, pressed in enumerate(current):
                if pressed and not previous[i]:
                    self.bindings[i][1]()
# --- Koniec fragmentu przejętego bez zmian ---

# ---------------------------------------------------------------------------
# PARAMETRY: metry, sekundy. Zmiana SEED daje inny układ chmur i wysp.
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'assets')          # ścieżka względna do skryptu

SEED = 1821                    # rok „skyingu” – studiów chmur Johna Constable'a
SESSION_SECONDS = 300.0
DRIFT_SPEED = 0.55             # m/s, tempo oddalania się chmur myśli
AMBIENT_CLOUDS = 14
MAX_USER_CLOUDS = 16           # pula, bez tworzenia obiektów co klatkę
RELEASE_COOLDOWN = 1.5
WIND_SPEED = 0.35              # m/s, dryf dalekich chmur
EYE_HEIGHT = 1.55
SKY_RADIUS = 160.0
SUN_YAW, SUN_ELEVATION = 38.0, 24.0   # stopnie
AMBIENT_VOLUME = 0.35
CHIME_VOLUME = 0.30

# Paleta „malowanego nieba” – pastelowy zmierzch inspirowany studiami chmur
# Constable'a i malarstwem barwnego pola. Własna kompozycja, nie reprodukcja.
ZENITH = (.40, .58, .86)
MIDSKY = (.72, .80, .93)
HORIZON = (1.0, .86, .76)
BELOW = (.80, .76, .90)
SUN_COLOR = (1.0, .93, .74)
CLOUD_LIGHT = (1.0, .98, .95)
CLOUD_SHADOW = (.70, .73, .88)
THOUGHT_TINT = (1.0, .90, .86)        # chmury myśli są lekko brzoskwiniowe


def _sun_dir():
    y, e = math.radians(SUN_YAW), math.radians(SUN_ELEVATION)
    return (math.cos(e) * math.sin(y), math.sin(e), math.cos(e) * math.cos(y))


SUN_DIR = _sun_dir()


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def clamp_color(c):
    return tuple(max(0.0, min(1.0, v)) for v in c)


class HardwareRig(object):
    """Widok: siedzisz na wyspie i patrzysz lekko w górę. Bez wymuszonego ruchu."""
    HOME_YAW, HOME_PITCH = 0.0, -14.0    # ujemny pitch = spojrzenie w górę

    def __init__(self):
        self.yaw, self.pitch = self.HOME_YAW, self.HOME_PITCH
        self.display = start_display()
        self.mode = self.display[0]
        self.home()

    def home(self):
        if self.mode == 'DESKTOP':
            self.yaw, self.pitch = self.HOME_YAW, self.HOME_PITCH
            viz.MainView.setPosition([0, EYE_HEIGHT, 0])
            viz.MainView.setEuler([self.yaw, self.pitch, 0])

    def update(self, dt):
        if self.mode != 'DESKTOP':
            return
        self.yaw += 32 * dt * (int(viz.key.isDown(viz.KEY_RIGHT)) -
                               int(viz.key.isDown(viz.KEY_LEFT)))
        self.pitch += 25 * dt * (int(viz.key.isDown(viz.KEY_DOWN)) -
                                 int(viz.key.isDown(viz.KEY_UP)))
        self.yaw = (self.yaw + 180.0) % 360.0 - 180.0   # pełny obrót dookoła
        self.pitch = max(-85, min(35, self.pitch))       # prawie pionowo w niebo
        viz.MainView.setEuler([self.yaw, self.pitch, 0])


# ---------------------------------------------------------------------------
# Geometria proceduralna
# ---------------------------------------------------------------------------
_vcolor_ok = [hasattr(viz, 'vertexColor')]


def _vertex_color(c):
    if not _vcolor_ok[0]:
        return
    try:
        viz.vertexColor(c[0], c[1], c[2])
    except Exception:
        try:
            viz.vertexColor(list(c))
        except Exception:
            _vcolor_ok[0] = False


def mesh(triangles, color):
    viz.startLayer(viz.TRIANGLES)
    for tri in triangles:
        for point in tri:
            viz.vertex(point)
    node = viz.endLayer()
    node.color(color)
    node.disable(viz.LIGHTING)
    node.disable(viz.CULL_FACE)
    return node


def colored_mesh(triangles, colors, fallback):
    """Siatka z kolorem każdego wierzchołka – miękkie, malarskie przejścia."""
    viz.startLayer(viz.TRIANGLES)
    for tri, cols in zip(triangles, colors):
        for point, c in zip(tri, cols):
            _vertex_color(c)
            viz.vertex(point)
    node = viz.endLayer()
    if not _vcolor_ok[0]:
        node.color(fallback)
    node.disable(viz.LIGHTING)
    node.disable(viz.CULL_FACE)
    return node


def box(position, size, color):
    x, y, z = [s * .5 for s in size]
    p = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
         (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,1,2,3),(4,7,6,5),(0,4,5,1),
             (3,2,6,7),(0,3,7,4),(1,5,6,2)]
    triangles = []
    for a,b,c,d in faces:
        triangles.extend([(p[a],p[b],p[c]), (p[a],p[c],p[d])])
    node = mesh(triangles, color)
    node.setPosition(position)
    return node


def crown(position, radius, height, color, sides=7):
    triangles = []
    for i in range(sides):
        a, b = i * math.tau / sides, (i+1) * math.tau / sides
        triangles.append(((radius*math.cos(a),0,radius*math.sin(a)),
                          (0,height,0),
                          (radius*math.cos(b),0,radius*math.sin(b))))
    node = mesh(triangles, color)
    node.setPosition(position)
    return node


def grid_sphere(fn_point, fn_color, lon, lat):
    """Siatka sfery: fn_point/fn_color(theta, phi) -> punkt / kolor."""
    tris, cols = [], []
    for i in range(lat):
        t0 = -math.pi/2 + math.pi*i/lat
        t1 = -math.pi/2 + math.pi*(i+1)/lat
        for j in range(lon):
            p0 = math.tau*j/lon
            p1 = math.tau*(j+1)/lon
            q = [(t0,p0),(t0,p1),(t1,p1),(t1,p0)]
            pts = [fn_point(t,p) for t,p in q]
            cs = [fn_color(t,p) for t,p in q]
            tris.extend([(pts[0],pts[1],pts[2]), (pts[0],pts[2],pts[3])])
            cols.extend([(cs[0],cs[1],cs[2]), (cs[0],cs[2],cs[3])])
    return tris, cols


def direction(theta, phi):
    return (math.cos(theta)*math.sin(phi), math.sin(theta),
            math.cos(theta)*math.cos(phi))


def sky_color(theta, phi):
    """Malowane niebo: gradient + delikatne „pociągnięcia pędzla” + poświata."""
    if theta >= 0:
        t = (theta / (math.pi/2)) ** .55
        c = lerp(HORIZON, MIDSKY, t*2) if t < .5 else lerp(MIDSKY, ZENITH, (t-.5)*2)
    else:
        c = lerp(HORIZON, BELOW, -theta/.45)
    stroke = (.022*math.sin(phi*7 + theta*11) +
              .016*math.sin(phi*3 - theta*17 + 1.3))
    d = direction(theta, phi)
    cosang = sum(d[i]*SUN_DIR[i] for i in range(3))
    glow = math.exp(-(1.0 - cosang) / .045) * .22
    return clamp_color((c[0] + stroke + glow,
                        c[1] + stroke*.8 + glow*.8,
                        c[2] + stroke*.4 + glow*.45))


def cloud_shade(n, tint):
    """Cieniowanie chmury liczone ręcznie: jasna góra, chłodny spód, ciepła strona słońca."""
    lambert = max(0.0, sum(n[i]*SUN_DIR[i] for i in range(3)))
    t = .55*(n[1]+1)/2 + .45*lambert
    c = lerp(CLOUD_SHADOW, CLOUD_LIGHT, t)
    warm = .05*lambert
    return clamp_color((c[0]*tint[0] + warm, c[1]*tint[1] + warm*.6, c[2]*tint[2]))


def make_cloud(rng, size, tint):
    """Chmura kłębiasta z 5–8 spłaszczonych od spodu kul."""
    tris, cols = [], []
    count = rng.randint(5, 8)
    for k in range(count):
        a = k/(count-1) - .5
        cx = a*size*2.3 + rng.uniform(-.15,.15)*size
        cy = (1-abs(a)*1.6)*size*.45 + rng.uniform(0,.15)*size
        cz = rng.uniform(-.35,.35)*size
        r = size*(.55 + .45*(1-abs(a)*1.5))*rng.uniform(.85,1.1)
        rx, ry, rz = r, r*.85, r*.9
        floor = -ry*.35

        def point(t, p, cx=cx, cy=cy, cz=cz, rx=rx, ry=ry, rz=rz, floor=floor):
            n = direction(t, p)
            return (cx + n[0]*rx, cy + max(n[1]*ry, floor), cz + n[2]*rz)

        def color(t, p):
            return cloud_shade(direction(t, p), tint)

        pt, pc = grid_sphere(point, color, 10, 7)
        tris.extend(pt)
        cols.extend(pc)
    return colored_mesh(tris, cols, lerp(CLOUD_SHADOW, CLOUD_LIGHT, .7))


def island_mesh(rng, radius, depth, grass, rock):
    """Wyspa unosząca się w powietrzu: trawiasta góra i skalny stożek pod spodem."""
    seg = 36
    phase = rng.uniform(0, 6.28)

    def rim(i):
        a = math.tau*i/seg
        r = radius*(1 + .07*math.sin(3*a+phase) + .04*math.sin(5*a+1+phase))
        return (r*math.sin(a), 0.0, r*math.cos(a))

    tris, cols = [], []
    centre, apex = (0.0, 0.0, 0.0), (0.0, -depth, 0.0)
    for i in range(seg):
        a, b = rim(i), rim(i+1)
        g = .03*math.sin(i*1.7)
        tris.append((centre, a, b))
        cols.append((clamp_color((grass[0]+.04, grass[1]+.05, grass[2])),
                     clamp_color((grass[0]+g, grass[1]+g, grass[2])),
                     clamp_color((grass[0]-g, grass[1]-g, grass[2]))))
        lip_a, lip_b = (a[0], -.25, a[2]), (b[0], -.25, b[2])
        tris.extend([(a, b, lip_b), (a, lip_b, lip_a)])
        dark = lerp(grass, rock, .6)
        cols.extend([(dark, dark, rock), (dark, rock, rock)])
        deep = lerp(rock, BELOW, .45)
        tris.append((lip_a, lip_b, apex))
        cols.append((rock, rock, deep))
    return colored_mesh(tris, cols, grass)


# ---------------------------------------------------------------------------
# Scena
# ---------------------------------------------------------------------------
class SkyScene(object):
    def __init__(self):
        rng = random.Random(SEED)
        viz.clip(.1, SKY_RADIUS*2.5)
        viz.clearcolor(*MIDSKY)
        self._build_sky()
        self._build_sun()
        self._build_island(rng)
        self._build_far_islands(rng)

        self.ambient = []
        for i in range(AMBIENT_CLOUDS):
            yaw = math.radians(rng.uniform(-120, 120))
            dist = rng.uniform(35, 85)
            node = make_cloud(rng, rng.uniform(2.6, 5.5), (1, 1, 1))
            self.ambient.append(dict(node=node, x=dist*math.sin(yaw),
                                     y=rng.uniform(9, 30), z=dist*math.cos(yaw),
                                     speed=rng.uniform(.7, 1.3),
                                     phase=rng.uniform(0, 6.28)))
        # Chmury myśli: stała pula, ukryta do chwili wypuszczenia.
        self.thoughts = []
        for i in range(MAX_USER_CLOUDS):
            node = make_cloud(rng, .55, THOUGHT_TINT)
            node.visible(False)
            self.thoughts.append(dict(node=node, active=False, age=0.0,
                                      x=0.0, y=0.0, z=0.0,
                                      phase=rng.uniform(0, 6.28),
                                      speed=rng.uniform(.85, 1.15)))
        self.time = 0.0
        self.update(0)

    def _build_sky(self):
        r = SKY_RADIUS
        tris, cols = grid_sphere(
            lambda t, p: tuple(v*r for v in direction(t, p)),
            sky_color, 48, 22)
        self.sky = colored_mesh(tris, cols, MIDSKY)

    def _build_sun(self):
        dist = SKY_RADIUS*.9
        core, halo = 4.0, 13.0
        edge = sky_color(math.radians(SUN_ELEVATION), math.radians(SUN_YAW))
        tris, cols = [], []
        seg = 32
        for i in range(seg):
            a, b = math.tau*i/seg, math.tau*(i+1)/seg
            ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
            tris.append(((0,0,0), (core*ca,core*sa,0), (core*cb,core*sb,0)))
            cols.append((SUN_COLOR, SUN_COLOR, SUN_COLOR))
            tris.extend([((core*ca,core*sa,0),(halo*ca,halo*sa,0),(halo*cb,halo*sb,0)),
                         ((core*ca,core*sa,0),(halo*cb,halo*sb,0),(core*cb,core*sb,0))])
            cols.extend([(SUN_COLOR, edge, edge), (SUN_COLOR, edge, SUN_COLOR)])
        self.sun = colored_mesh(tris, cols, SUN_COLOR)
        self.sun.setPosition([v*dist for v in SUN_DIR])
        self.sun.setEuler([SUN_YAW, -SUN_ELEVATION, 0])

    def _build_island(self, rng):
        island_mesh(rng, 7.0, 5.5, (.42, .62, .38), (.52, .43, .40))
        for i in range(46):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(1.4, 6.3)
            crown([d*math.sin(a), 0, d*math.cos(a)], rng.uniform(.06, .12),
                  rng.uniform(.18, .38),
                  (.32+rng.uniform(0,.08), .52+rng.uniform(0,.1), .30))
        petals = [(.98,.78,.84), (.96,.92,.66), (.80,.78,.98), (1,1,1)]
        for i in range(36):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(1.2, 6.0)
            box([d*math.sin(a), .07, d*math.cos(a)], [.07,.05,.07],
                rng.choice(petals))
        # Kocyk – miejsce, z którego obserwujesz niebo.
        box([0, .012, 0], [1.4, .02, 1.9], (.86, .74, .62))
        box([0, .024, -.55], [1.4, .02, .08], (.70, .52, .46))

    def _build_far_islands(self, rng):
        for i in range(5):
            yaw = math.radians(-70 + i*35 + rng.uniform(-8, 8))
            dist = rng.uniform(45, 75)
            node = island_mesh(rng, rng.uniform(3, 6), rng.uniform(4, 8),
                               (.50, .66, .52), (.60, .54, .60))
            node.setPosition([dist*math.sin(yaw), rng.uniform(-8, 6),
                              dist*math.cos(yaw)])

    def release(self):
        free = next((c for c in self.thoughts if not c['active']), None)
        if free is None:   # pula pełna: użyj chmury, która odpłynęła najdalej
            free = max(self.thoughts, key=lambda c: c['z'])
        free.update(active=True, age=0.0, x=.35*math.sin(self.time*.7),
                    y=EYE_HEIGHT + .9, z=4.6)
        free['node'].visible(True)
        self.update(0)
        return True

    def reset_thoughts(self):
        for c in self.thoughts:
            c['active'] = False
            c['node'].visible(False)

    def set_ambient_alpha(self, a):
        # Zmiana otoczenia w zakończeniu: chmury tła stopniowo rzedną.
        if abs(a - getattr(self, '_ambient_alpha', -1)) < .005:
            return
        self._ambient_alpha = a
        for c in self.ambient:
            c['node'].alpha(a)

    def update(self, dt):
        self.time += dt
        t = self.time
        for c in self.ambient:
            c['x'] += dt*WIND_SPEED*c['speed']
            if c['x'] > 95:
                c['x'] = -95
            c['node'].setPosition([c['x'], c['y'] + .4*math.sin(.05*t + c['phase']),
                                   c['z']])
        for c in self.thoughts:
            if not c['active']:
                continue
            c['age'] += dt
            step = dt*DRIFT_SPEED*c['speed']
            c['z'] += step
            c['y'] += step*.42
            grow = min(1.0, c['age']/1.6)
            grow = grow*grow*(3 - 2*grow)          # łagodne pojawienie się
            fade = max(0.0, min(1.0, (48.0 - c['z'])/10.0))
            if fade <= 0.0:
                c['active'] = False
                c['node'].visible(False)
                continue
            s = .25 + .75*grow
            sway = .25*math.sin(.35*t + c['phase'])
            c['node'].setPosition([c['x'] + sway, c['y'], c['z']])
            c['node'].setScale([s, s, s])
            c['node'].setEuler([8*math.sin(.1*t + c['phase']), 0, 0])
            c['node'].alpha(min(grow*1.2, 1.0)*fade)


class Soundscape(object):
    """Własny pejzaż dźwiękowy: wiatr w pętli i miękki dzwonek przy wypuszczeniu chmury."""

    def __init__(self):
        self.enabled = True
        self.wind = self._load('wiatr.wav')
        self.chime = self._load('dzwonek.wav')
        if self.wind is not None:
            self._safe(self.wind.loop, viz.ON)
            self._safe(self.wind.volume, AMBIENT_VOLUME)
            self._safe(self.wind.play)
        if self.chime is not None:
            self._safe(self.chime.volume, CHIME_VOLUME)

    def _load(self, name):
        path = os.path.join(ASSETS, name)
        if not os.path.isfile(path):
            print('Brak pliku dźwięku / Missing sound:', path)
            return None
        try:
            return viz.addAudio(path)
        except Exception as exc:
            print('Nie można wczytać dźwięku / Cannot load sound:', name, exc)
            return None

    @staticmethod
    def _safe(fn, *args):
        try:
            fn(*args)
        except Exception as exc:
            print('Dźwięk / Sound:', exc)

    def chime_once(self):
        if self.enabled and self.chime is not None:
            self._safe(self.chime.stop)
            self._safe(self.chime.play)

    def set_wind_level(self, level):
        if self.wind is not None and abs(level - getattr(self, '_level', -1)) > .01:
            self._level = level
            self._safe(self.wind.volume, AMBIENT_VOLUME*level)

    def toggle(self):
        self.enabled = not self.enabled
        if self.wind is not None:
            self._safe(self.wind.play if self.enabled else self.wind.pause)


# ---------------------------------------------------------------------------
# Przebieg sesji: WPROWADZENIE -> ĆWICZENIE -> ZAKOŃCZENIE (ok. 5 minut)
# ---------------------------------------------------------------------------
# QUICK_TEST = True skraca całą sesję proporcjonalnie do 2 minut – tylko do
# testów (np. w licencji Vizard Free, która kończy program po 5 minutach).
# Przed oddaniem i w badaniu musi być False (pełne 300 s).
QUICK_TEST = False
TIME_SCALE = 0.4 if QUICK_TEST else 1.0
SESSION_LEN = SESSION_SECONDS * TIME_SCALE
INTRO_END = 45.0 * TIME_SCALE         # koniec wprowadzenia, początek ćwiczenia
CLOSING_START = 240.0 * TIME_SCALE    # początek zakończenia
DEMO_CLOUD_AT = 28.0 * TIME_SCALE     # pokazowa chmura we wprowadzeniu
assert 0 < DEMO_CLOUD_AT < INTRO_END < CLOSING_START < SESSION_LEN

# (czas od startu w sekundach, tekst na tablicy)
SCRIPT = [
    (0.0,   'Witaj. Spędzisz tu około pięciu minut.\nSiedzisz na wyspie wysoko w chmurach.\nNiczego nie musisz osiągać.'),
    (12.0,  'Zauważ kolory nieba i kształty chmur.\nPoczuj, na czym siedzisz.\nOddychaj tak, jak jest Ci wygodnie.'),
    (24.0,  'W tym ćwiczeniu zamienisz myśli w chmury.\nGdy zauważysz myśl, naciśnij SPACJĘ lub spust.\nPopatrz – tak powstaje i odpływa chmura.'),
    (36.0,  'Nie wpisujesz treści myśli i nic nie jest zapisywane.\nW każdej chwili: P – pauza, R – reset, ESC – wyjście.\nZaczynamy.'),
    (45.0,  'Pozwól myślom przychodzić.\nGdy jakąś zauważysz, zamień ją w chmurę.\nNie musisz jej oceniać.'),
    (75.0,  'Chmura płynie we własnym tempie.\nNie przyspieszasz jej i nie zatrzymujesz.\nPo prostu patrzysz.'),
    (110.0, 'Jeśli myśl wraca, to w porządku.\nMożesz zauważyć ją jeszcze raz\ni znów pozwolić jej odpłynąć.'),
    (145.0, 'Jesteś jak niebo, a myśli jak chmury.\nPojawiają się i przemijają.\nNiebo pozostaje.'),
    (180.0, 'Kiedy wciągnie Cię jakaś historia,\nłagodnie wróć do widoku nieba.\nTo też jest część ćwiczenia.'),
    (210.0, 'Możesz wypuścić kolejną chmurę albo tylko patrzeć.\nNie ma właściwej liczby chmur.\nSpokój nie jest warunkiem ukończenia.'),
    (240.0, 'Powoli kończymy.\nPozwól ostatnim chmurom odpłynąć.\nZauważ, że niebo wciąż tu jest.'),
    (260.0, 'Co zauważasz teraz w swoich myślach?\nNie musisz odpowiadać.\nWystarczy zauważyć.'),
    (280.0, 'Za chwilę wrócisz do pokoju.\nPoczuj stopy i to, na czym siedzisz.\nZauważ dźwięki wokół siebie.'),
]
FEEDBACK = [
    'Ta myśl stała się chmurą.\nPopatrz, jak powoli odpływa.\nNie musisz sprawdzać, czy zniknęła.',
    'Chmura odpływa sama.\nNic nie musisz z nią robić.\nWróć do patrzenia na niebo.',
    'Zauważona myśl – i już płynie.\nNiebo zostaje takie samo.\nMożesz dalej obserwować.',
]
MSG_WELCOME = 'Chmury myśli\nUsiądź wygodnie. Sesja trwa około 5 minut.\nNaciśnij ENTER, aby zacząć.'
MSG_PAUSE = 'Pauza\nMożesz przerwać w dowolnym momencie.\nP lub B – wróć.   R – reset.   ESC – wyjście.'
MSG_END = 'Dziękuję za udział.\nMożesz zdjąć gogle lub wyjść klawiszem ESC.\nR – nowa sesja.'
MSG_EXIT = 'Kończenie programu…'

# ---------------------------------------------------------------------------
# Markery (stopka BIOPAC na podstawie template/main.py, XR Living Lab IP PAN)
# OFF: tylko konsola, bez sprzętu. TTL: port LPT (vizparallel). NDT: AcqKnowledge.
# ---------------------------------------------------------------------------
MARKER_MODE = 'OFF'     # 'OFF', 'TTL', 'NDT'
TTL_PORT = None         # Sprawdzony adres LPT / Verified LPT I/O address
TTL_PULSE_SECONDS = 0.2
TTL_GAP_SECONDS = 0.05

# Kody wspólne z protokołu (1–5) i własne zdarzenia hipotezy (10–23).
M_START, M_END, M_TEST, M_ABORT, M_RESET = 1, 2, 3, 4, 5
M_EXERCISE, M_CLOSING = 10, 11
M_CLOUD, M_DEMO_CLOUD, M_PAUSE, M_RESUME = 20, 21, 22, 23

from collections import deque

server = None
ttl = None
marker_failed = False
ttl_queue = deque()
ttl_state = 'IDLE'
ttl_deadline = 0.0


def marker_error(exc):
    global marker_failed, ttl_state
    marker_failed = True
    ttl_queue.clear()
    ttl_state = 'IDLE'
    print('MARKER ERROR / BLAD MARKERA:', MARKER_MODE, exc)
    if ttl is not None:
        try:
            ttl.write(0, TTL_PORT)
        except Exception as reset_error:
            print('TTL ZERO FAILED / BLAD ZEROWANIA:', reset_error)


if MARKER_MODE not in ('OFF', 'TTL', 'NDT'):
    raise ValueError('MARKER_MODE must be OFF, TTL or NDT')

try:
    if MARKER_MODE == 'NDT':
        import biopacndt
        server = biopacndt.AcqNdtQuickConnect()
        if server is None:
            raise RuntimeError('No AcqKnowledge server / Brak serwera')
    elif MARKER_MODE == 'TTL':
        if type(TTL_PORT) is not int or TTL_PORT <= 0:
            raise ValueError('Set verified TTL_PORT / Ustaw sprawdzony TTL_PORT')
        if TTL_PULSE_SECONDS <= 0 or TTL_GAP_SECONDS <= 0:
            raise ValueError('TTL times must be positive / Czasy TTL musza byc dodatnie')
        import vizparallel
        ttl = vizparallel
        ttl.write(0, TTL_PORT)
    print('MARKER MODE / TRYB:', MARKER_MODE, '(verify recording / sprawdz zapis)')
except Exception as exc:
    marker_error(exc)


def ttl_tick():
    # Kolejkuj impulsy i rozdzielaj je stanem zerowym.
    global ttl_state, ttl_deadline
    if MARKER_MODE != 'TTL' or marker_failed:
        return
    now = time.monotonic()
    try:
        if ttl_state == 'HIGH' and now >= ttl_deadline:
            ttl.write(0, TTL_PORT)
            ttl_state = 'GAP'
            ttl_deadline = time.monotonic() + TTL_GAP_SECONDS
        elif ttl_state == 'GAP' and now >= ttl_deadline:
            ttl_state = 'IDLE'
        if ttl_state == 'IDLE' and ttl_queue:
            code, name = ttl_queue.popleft()
            ttl.write(code, TTL_PORT)
            sent = time.monotonic()
            ttl_state = 'HIGH'
            ttl_deadline = sent + TTL_PULSE_SECONDS
            print('TTL WRITE / ZAPIS', sent, code, name)
    except Exception as exc:
        marker_error(exc)


def marker(code, name):
    if type(code) is not int or not 1 <= code <= 255:
        raise ValueError('Marker code must be 1..255 / Kod musi byc 1..255')
    print('MARKER REQUEST / ZADANIE', round(time.monotonic(), 3), MARKER_MODE, code, name)
    if MARKER_MODE == 'OFF':
        return
    if marker_failed:
        print('NOT SENT / NIE WYSLANO:', code, name)
        return
    if MARKER_MODE == 'NDT':
        try:
            server.insertGlobalEvent('stimulus', str(code), name)
        except Exception as exc:
            marker_error(exc)
    else:
        ttl_queue.append((code, name))
        if ttl_state == 'IDLE':
            ttl_tick()
        else:
            print('TTL QUEUED / W KOLEJCE:', code, name)


def marker_shutdown():
    if MARKER_MODE == 'TTL' and ttl is not None:
        if ttl_state == 'HIGH' or ttl_queue:
            print('TTL interrupted / Przerwany impuls lub kolejka:', len(ttl_queue))
        ttl_queue.clear()
        try:
            ttl.write(0, TTL_PORT)
        except Exception as exc:
            marker_error(exc)


class Experience(object):
    """Stany: READY -> INTRO -> EXERCISE -> CLOSING -> DONE; pauza w dowolnym etapie."""

    def __init__(self, scene, sound, rig):
        self.scene, self.sound, self.rig = scene, sound, rig
        self.show_text = True
        self.closing_program = False
        # Tablica jak płótno w ramie: stała w świecie, wspólna dla desktopu i VR.
        self.board = box([0,1.72,4.15],[3.45,.92,.045],(.17,.23,.36))
        gold = (.80,.66,.42)
        self.frame = [box([0,2.20,4.17],[3.55,.05,.05],gold),
                      box([0,1.24,4.17],[3.55,.05,.05],gold),
                      box([-1.75,1.72,4.17],[.05,1.0,.05],gold),
                      box([1.75,1.72,4.17],[.05,1.0,.05],gold)]
        # Pasek postępu sesji pod tablicą (cienka złota linia).
        self.progress = box([0,1.27,4.12],[3.3,.022,.01],(.98,.86,.58))
        self.text = viz.addText3D('')
        self.text.alignment(viz.ALIGN_CENTER_CENTER)
        self.text.setPosition([0,1.80,4.10])
        self.text.setScale([.083,.083,.083])
        self.text.color(.97,.94,.86)
        self.text.disable(viz.LIGHTING)
        self.hint = viz.addText3D('')
        self.hint.alignment(viz.ALIGN_CENTER_CENTER)
        self.hint.setPosition([0,1.40,4.10])
        self.hint.setScale([.045,.045,.045])
        self.hint.color(.82,.84,.92)
        self.hint.disable(viz.LIGHTING)
        self.reset_state()

    # ----- stan -----
    def reset_state(self):
        self.state = 'READY'
        self.paused = False
        self.elapsed = 0.0
        self.last_release = -100.0
        self.feedback_until = -1.0
        self.feedback_index = 0
        self.demo_done = False
        self.clouds_released = 0
        self.last_message = None
        self.last_hint = None
        self.scene.reset_thoughts()
        self.scene.set_ambient_alpha(1.0)
        self.sound.set_wind_level(1.0)
        self.rig.home()
        self.refresh()

    @property
    def active(self):
        return self.state in ('INTRO', 'EXERCISE', 'CLOSING')

    # ----- akcje -----
    def start(self):
        if self.closing_program or self.state != 'READY':
            return
        self.state = 'INTRO'
        marker(M_START, 'START')
        self.refresh()

    def release_cloud(self):
        if self.closing_program or self.paused or self.state != 'EXERCISE':
            return
        if self.elapsed - self.last_release < RELEASE_COOLDOWN:
            return
        if self.scene.release():
            self.last_release = self.elapsed
            self.feedback_until = self.elapsed + 3.5
            self.feedback_index = self.clouds_released % len(FEEDBACK)
            self.clouds_released += 1
            self.sound.chime_once()
            marker(M_CLOUD, 'CLOUD_RELEASE')

    def pause(self):
        if self.closing_program or not self.active:
            return
        self.paused = not self.paused
        marker(M_PAUSE if self.paused else M_RESUME,
               'PAUSE' if self.paused else 'RESUME')
        self.refresh()

    def abort(self):
        if self.active:
            marker(M_ABORT, 'ABORT')
            self.state = 'READY'

    def reset(self):
        if self.closing_program:
            return
        self.abort()
        marker(M_RESET, 'RESET')
        self.reset_state()

    def test_marker(self):
        if not self.closing_program:
            marker(M_TEST, 'TEST')

    def request_exit(self):
        if self.closing_program:
            return
        self.abort()
        self.closing_program = True
        self.text.message(MSG_EXIT)
        # update() opróżnia kolejkę TTL i dopiero wtedy wywołuje viz.quit().

    def toggle_text(self):
        self.show_text = not self.show_text
        for node in [self.board, self.text, self.hint, self.progress] + self.frame:
            node.visible(self.show_text)

    # ----- przebieg -----
    def _advance(self, real_dt):
        before = self.elapsed
        self.elapsed = min(SESSION_LEN, self.elapsed + real_dt)
        if self.state == 'INTRO' and not self.demo_done and self.elapsed >= DEMO_CLOUD_AT:
            self.demo_done = True
            if self.scene.release():
                self.sound.chime_once()
                marker(M_DEMO_CLOUD, 'DEMO_CLOUD')
        if self.state == 'INTRO' and self.elapsed >= INTRO_END:
            self.state = 'EXERCISE'
            marker(M_EXERCISE, 'EXERCISE_START')
        if self.state == 'EXERCISE' and self.elapsed >= CLOSING_START:
            self.state = 'CLOSING'
            marker(M_CLOSING, 'CLOSING_START')
        if self.state == 'CLOSING':
            k = (self.elapsed - CLOSING_START) / (SESSION_LEN - CLOSING_START)
            self.scene.set_ambient_alpha(1.0 - .6*min(1.0, k*1.2))     # chmury tła rzedną
            self.sound.set_wind_level(1.0 - .6*max(0.0, (k - .7) / .3))  # wiatr cichnie
            if self.elapsed >= SESSION_LEN:
                self.state = 'DONE'
                marker(M_END, 'END')
                print('Sesja zakończona; wypuszczone chmury:', self.clouds_released)
                self.sound.chime_once()
        return before != self.elapsed

    def _script_message(self):
        message = SCRIPT[0][1]
        for t, text in SCRIPT:
            if self.elapsed >= t*TIME_SCALE:
                message = text
        return message

    def refresh(self):
        if self.closing_program:
            return
        if self.state == 'READY':
            message = MSG_WELCOME
            hint = 'ENTER: start   P/B: pauza   R: reset   M: dźwięk   H: napisy   ESC: wyjście'
        elif self.state == 'DONE':
            message = MSG_END
            hint = 'R: nowa sesja   ESC: wyjście'
        elif self.paused:
            message = MSG_PAUSE
            hint = 'Etap: ' + {'INTRO': 'wprowadzenie', 'EXERCISE': 'ćwiczenie',
                               'CLOSING': 'zakończenie'}[self.state]
        else:
            if self.state == 'EXERCISE' and self.elapsed < self.feedback_until:
                message = FEEDBACK[self.feedback_index]
            else:
                message = self._script_message()
            stage = {'INTRO': 'Wprowadzenie', 'EXERCISE': 'Ćwiczenie',
                     'CLOSING': 'Zakończenie'}[self.state]
            left = int(math.ceil(SESSION_LEN - self.elapsed))
            hint = '%s  ·  pozostało %d:%02d  ·  SPACJA/spust: chmura   P: pauza' % (
                stage, left // 60, left % 60)
            if self.state != 'EXERCISE':
                hint = hint.split('  ·  SPACJA')[0] + '  ·  P: pauza'
        if message != self.last_message:
            self.text.message(message)
            self.last_message = message
        if hint != self.last_hint:
            self.hint.message(hint)
            self.last_hint = hint
        f = self.elapsed / SESSION_LEN if self.state != 'READY' else 0.0
        self.progress.setScale([max(.001, f), 1, 1])
        self.progress.setPosition([-1.65 + 1.65*f, 1.27, 4.12])

    def update(self, dt, real_dt):
        if self.closing_program:
            return
        if not self.paused:
            self.scene.update(dt)
            if self.active:
                self._advance(real_dt)
        self.refresh()


rig = HardwareRig()
scene = SkyScene()
sound = Soundscape()
experience = Experience(scene, sound, rig)
buttons = ControllerButtons(rig.display, [
    ('CONTROLLER_A_BUTTON', experience.start),
    ('CONTROLLER_TRIGGER_BUTTON', experience.release_cloud),
    ('CONTROLLER_B_BUTTON', experience.pause),
])

vizact.onkeydown(viz.KEY_RETURN, experience.start)
vizact.onkeydown(' ', experience.release_cloud)
vizact.onkeydown('p', experience.pause)
vizact.onkeydown('r', experience.reset)
vizact.onkeydown('t', experience.test_marker)
vizact.onkeydown('h', experience.toggle_text)
vizact.onkeydown('m', sound.toggle)
vizact.onkeydown(viz.KEY_HOME, rig.home)
vizact.onkeydown(viz.KEY_ESCAPE, experience.request_exit)

_clock = [time.monotonic()]


def update():
    now = time.monotonic()
    real_dt = min(max(now - _clock[0], 0.0), .5)    # zegar sesji: czas rzeczywisty
    _clock[0] = now
    ttl_tick()
    if experience.closing_program:
        if marker_failed or (ttl_state == 'IDLE' and not ttl_queue):
            viz.quit()
        return
    # Ograniczenie dt animacji zapobiega skokom po zatrzymaniu okna.
    dt = min(max(viz.getFrameElapsed(),0.0),.1)
    rig.update(dt)
    buttons.update()
    experience.update(dt, real_dt)


def on_exit():
    # Wymuszone zamknięcie może skrócić impuls; zawsze spróbuj wyzerować TTL.
    if not experience.closing_program:
        experience.abort()
    marker_shutdown()


viz.callback(viz.EXIT_EVENT, on_exit)
vizact.onupdate(0,update)
print('Chmury myśli | 0.3 beta | ' + rig.mode + ' | markery: ' + MARKER_MODE +
      (' | QUICK_TEST: sesja %d s' % SESSION_LEN if QUICK_TEST else ''))
print('ENTER/A start | SPACJA/spust chmura | P/B pauza | R reset | T marker testowy | H napisy | M dźwięk | HOME widok | ESC wyjście')
