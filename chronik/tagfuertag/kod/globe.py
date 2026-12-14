# Globus-Renderer: Perspektivkamera, NASA-Textur, Flaggen 1939, Atmosphäre
import json, math, numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
class Globe:
    def __init__(self, wk, W=1920, H=1080, ss=1.5):
        self.W, self.H, self.ss = W, H, ss
        self.RW, self.RH = int(W*ss), int(H*ss)
        e = cv2.cvtColor(cv2.imread(f'{wk}/earth_g.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32)/255
        self.gmip = [e]
        for _ in range(4): self.gmip.append(cv2.pyrDown(self.gmip[-1]))
        self.eu = cv2.cvtColor(cv2.imread(f'{wk}/eu_g.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32)/255
        self.fl = cv2.cvtColor(cv2.imread(f'{wk}/eu_flags.png'), cv2.COLOR_BGR2RGB).astype(np.float32)/255
        self.ids = cv2.imread(f'{wk}/eu_ids.png', cv2.IMREAD_UNCHANGED)
        ed = cv2.imread(f'{wk}/eu_edges.png', cv2.IMREAD_UNCHANGED).astype(np.float32)/255
        self.edges = [ed]
        for _ in range(4): self.edges.append(cv2.pyrDown(self.edges[-1])*1.6)
        self.flmip = [self.fl]
        for _ in range(4): self.flmip.append(cv2.pyrDown(self.flmip[-1]))
        self.eumip = [self.eu]
        for _ in range(4): self.eumip.append(cv2.pyrDown(self.eumip[-1]))
        m = json.load(open(f'{wk}/eu_meta.json'))
        self.codes, self.meta, self.res, self.lon0, self.lat0 = m['codes'], m['meta'], m['res'], m['lon0'], m['lat0']
        rng = np.random.default_rng(7)
        st = np.zeros((self.RH, self.RW), np.float32)
        n = 2600
        xs, ys = rng.integers(0, self.RW, n), rng.integers(0, self.RH, n)
        st[ys, xs] = rng.power(6, n)*0.9
        self.stars = cv2.GaussianBlur(st, (0, 0), 0.8*ss)*2.2
        yy, xx = np.mgrid[0:self.RH, 0:self.RW].astype(np.float32)
        self.u = (xx - self.RW/2 + 0.5); self.v = (yy - self.RH/2 + 0.5)
    def render(self, lon0, lat0, D, fov=28, sun=(-5, 8), flat=0.0, flags=0.0, focus=None, dim=0.0, lift=0.0, bgimg=None):
        """focus: dict code->0..1 Hervorhebung; dim: wie stark Nicht-Fokus abgedunkelt wird"""
        f = (self.RH/2)/math.tan(math.radians(fov/2))
        dx, dy, dz = self.u/f, -self.v/f, -np.ones_like(self.u)
        n = np.sqrt(dx*dx+dy*dy+1); dx, dy, dz = dx/n, dy/n, dz/n
        b = D*dz; disc = b*b - (D*D-1)
        hit = disc > 0
        t = -b - np.sqrt(np.maximum(disc, 0))
        px, py, pz = t*dx, t*dy, D + t*dz
        L, P = math.radians(lon0), math.radians(lat0)
        E = np.array([-math.sin(L), math.cos(L), 0]); F = np.array([math.cos(P)*math.cos(L), math.cos(P)*math.sin(L), math.sin(P)])
        N = np.cross(F, E)
        wx = px*E[0]+py*N[0]+pz*F[0]; wy = px*E[1]+py*N[1]+pz*F[1]; wz = px*E[2]+py*N[2]+pz*F[2]
        lat = np.degrees(np.arcsin(np.clip(wz, -1, 1))); lon = np.degrees(np.arctan2(wy, wx))
        # Texturdichte: Grad pro Bildpunkt in der Mitte
        dpp = math.degrees((D-1)/f) if D > 1 else 1e-3
        def lvl(base): return int(np.clip(math.floor(math.log2(max(dpp/base, 1e-6))+0.3), 0, 4))
        gl = lvl(360/self.gmip[0].shape[1]); g = self.gmip[gl]
        mx = ((lon+180)/360*g.shape[1]).astype(np.float32); my = ((90-lat)/180*g.shape[0]).astype(np.float32)
        col = cv2.remap(g, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        # Europa hochaufgelöst
        el = lvl(self.res); sc = 2**el
        ex = ((lon-self.lon0)/self.res/sc).astype(np.float32); ey = ((self.lat0-lat)/self.res/sc).astype(np.float32)
        inside = hit & (lon > self.lon0+0.3) & (lon < 44.7) & (lat < self.lat0-0.3) & (lat > 31.8)
        if inside.any():
            eu = cv2.remap(self.eumip[el], ex, ey, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            col = np.where(inside[..., None], eu, col)
            if flags > 0:
                fc = cv2.remap(self.flmip[el], ex, ey, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                idm = cv2.remap(self.ids, ex*sc, ey*sc, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                ed = cv2.remap(self.edges[el], ex, ey, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
                lum = col.mean(axis=2, keepdims=True)
                relief = np.clip(0.80 + (lum - 0.22)*1.1, 0.6, 1.15)
                fcol = fc*relief
                inC = ((idm > 0) & inside).astype(np.float32)[..., None]
                if focus:
                    fw = np.zeros(idm.shape, np.float32)
                    for c, s in focus.items():
                        i = self.meta.get(c, {}).get('id')
                        if i: fw = np.maximum(fw, (idm == i)*s)
                    fw = fw[..., None]
                    grey = fcol.mean(axis=2, keepdims=True)
                    dimmed = (fcol*0.35 + grey*0.25)*0.55 + 0.03
                    fcol = fcol*(1-dim*(1-fw)) + dimmed*dim*(1-fw)
                    col = col*(1 - dim*0.55*(1-inC))  # Meer/Nichtfokus-Land dunkler
                    fcol = fcol*(1 + 0.12*fw*lift)
                col = col*(1-inC*flags) + fcol*inC*flags
                edw = np.clip(ed*1.4, 0, 1)[..., None]*flags
                col = col*(1-edw*0.75) + np.array([0.05, 0.05, 0.06])*edw*0.75
        # Licht
        S = np.array([math.radians(sun[0]), math.radians(sun[1])])
        sv = np.array([math.cos(S[1])*math.cos(S[0]), math.cos(S[1])*math.sin(S[0]), math.sin(S[1])])
        ndl = wx*sv[0]+wy*sv[1]+wz*sv[2]
        day = np.clip((ndl+0.12)/0.4, 0, 1); day = day*day*(3-2*day)
        light = 0.035 + 0.965*day*(0.55+0.45*np.clip(ndl, 0, 1))
        light = light*(1-flat) + flat
        col = col*light[..., None]
        # Rand-Dunst (Atmosphäre auf der Scheibe)
        mu = np.clip(-(px*dx+py*dy+(pz)*dz), 0, 1)
        haze = ((1-mu)**3)[..., None]*np.array([0.35, 0.55, 0.95])*(0.25+0.75*day[..., None])*0.85
        col = col + haze*(1-flat*0.7)
        # Hintergrund: Sterne + Atmosphärenring
        h = np.sqrt(np.maximum(D*D - b*b, 0))
        ring = np.exp(-np.maximum(h-1, 0)/0.018) * (~hit)
        # Ring hell auf der Sonnenseite
        cx = -(b*dx) ; cy = -(b*dy); cz = D - b*dz  # nächster Punkt
        rn = np.sqrt(cx*cx+cy*cy+cz*cz)+1e-6
        rwx = (cx*E[0]+cy*N[0]+cz*F[0])/rn; rwy = (cx*E[1]+cy*N[1]+cz*F[1])/rn; rwz = (cx*E[2]+cy*N[2]+cz*F[2])/rn
        rs = np.clip((rwx*sv[0]+rwy*sv[1]+rwz*sv[2]+0.25)/0.8, 0, 1)
        atm = (ring*rs)[..., None]*np.array([0.40, 0.62, 1.0])
        if bgimg is not None: bg = bgimg + atm*0.8      # Hintergrundbild (Render-Auflösung) statt Sterne
        else: bg = self.stars[..., None]*np.array([0.9, 0.93, 1.0]) + atm
        # weiche Kante
        edge = np.clip(np.sqrt(np.maximum(disc, 0))*f*0.6, 0, 1)[..., None]
        out = bg*(1-edge) + col*edge + atm*0.0
        out = np.clip(out, 0, 1)
        img = cv2.resize(out, (self.W, self.H), interpolation=cv2.INTER_AREA)
        return img
    def project(self, lon, lat, lon0, lat0, D, fov=28, force=False):
        """Weltpunkt -> Bildpunkt (Ausgabeauflösung); None wenn verdeckt"""
        f = (self.H/2)/math.tan(math.radians(fov/2))
        L, P = math.radians(lon0), math.radians(lat0)
        E = np.array([-math.sin(L), math.cos(L), 0]); F = np.array([math.cos(P)*math.cos(L), math.cos(P)*math.sin(L), math.sin(P)])
        N = np.cross(F, E)
        w = np.array([math.cos(math.radians(lat))*math.cos(math.radians(lon)), math.cos(math.radians(lat))*math.sin(math.radians(lon)), math.sin(math.radians(lat))])
        x, y, z = w@E, w@N, w@F
        if z < 1/D and not force: return None
        dz = D - z
        return (self.W/2 + x/dz*f, self.H/2 - y/dz*f)
