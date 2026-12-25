"""Original orthographic CAD plates. Regenerate from model solids, no photographs."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from common import load
import tie
import tray

INK, BLUE, SEA = "#142f47", "#487698", "#207e81"
ICE, GLOW, BG = "#a1b9c8", "#fb7128", "#f1f6f8"


def rgb(color):
    return np.array(list(bytes.fromhex(color[1:])))


def norm(d):
    return np.array(d) / np.linalg.norm(d)


def render(items, look):
    """Z-buffer the orthographic projection by signed barycentric depth."""
    w, h = 1480, 740
    toward = norm(look)
    u = norm(np.cross((0, 0, 1), toward))
    basis = np.stack([u, np.cross(u, toward), toward]).T
    patches = []
    for q, color, offset in items:
        vs, ts = q.tessellate(.18, .22)
        points = np.array([v.toTuple() for v in vs])
        patches.append(((points + offset) @ basis, np.array(ts), rgb(color)))
    pts = np.vstack([r[0] for r in patches])
    scale = min((w-74)/np.ptp(pts[:, 0]), (h-56)/np.ptp(pts[:, 1]))
    move = np.array([w/2, h/2, 0]) - scale*(pts.min(0)+pts.max(0))/2
    z = np.full((h, w), -1.e5)
    image = np.ones((h, w, 3))*rgb(BG)
    for pts, triangles, colour in patches:
        xy = (scale*pts + move)[triangles]
        normal = np.cross(xy[:, 1]-xy[:, 0], xy[:, 2]-xy[:, 0])
        for (a,b,c), n in zip(xy, normal, strict=True):
            if n[2] >= -1.e-7:
                continue
            x0, y0 = np.ceil(np.minimum(np.minimum(a,b), c)[:2]).astype(int)
            x1, y1 = np.floor(np.maximum(np.maximum(a,b), c)[:2]).astype(int) + 1
            if x0 >= x1 or y0 >= y1:
                continue
            y = np.arange(y0,y1)[:, None]-a[1]
            x = np.arange(x0,x1)-a[0]
            e, f = b-a, c-a
            m = (x*f[1]-y*f[0])/n[2]
            p = (y*e[0]-x*e[1])/n[2]
            depth = a[2]+m*e[2]+p*f[2]
            prior = z[y0:y1,x0:x1]
            hit = (m>=-1.e-7)&(p>=-1.e-7)&(m+p<=1.0000001)&(depth>prior)
            prior[hit] = depth[hit]
            # Y points down in image space, so the transform reverses handedness.
            light = max(0., norm(-n) @ norm([-.4,-.45,.68]))
            image[y0:y1,x0:x1][hit] = np.minimum(255,colour*(.60+.49*light)+3)
    occupied = z > -9.e4
    shade = np.zeros_like(z)
    for v in (3, 10, 25):
        for axis in (0,1):
            for s in (-1, 1):
                ahead = np.roll(z, v*s, axis) - z
                shade += (ahead>1.8*v) & (ahead<250)
    shade[~occupied] = 0
    image *= 1 - np.minimum(.28, gaussian_filter(shade, 2)*.055)[:, :, None]
    return Image.fromarray(image.astype('uint8')).resize((740,370), Image.Resampling.LANCZOS)


def plates(p):
    root = tie.build(p)
    sleeves = tray.blanks(p)
    groups = []
    for k,q in root.items():
        if k.startswith("G28_R_web"):
            groups.append((q, SEA, (0,0,0)))
        elif k == "G23_tie":
            groups.append((q, ICE, (0,48,0)))
        elif k.startswith("A32_ring"):
            groups.append((q, BLUE, (0,70,0)))
        else:
            groups.append((q, GLOW, (0,94,0)))
    yield "01", "Shoulder tie", "Four M5 stations join two widened webs to the tie.", groups, (.94,1,.48)
    groups = []
    for k,q in p.items():
        if k.startswith("G28_W_case"):
            groups.append((q, GLOW, (0,0,0)))
        if k == "G28_W_gauge":
            groups.append((q, ICE, (0,0,0)))
        if k == "G28_P_output":
            groups.append((q, SEA, (0,-50,0)))
        if k.startswith("G28_W_out"):
            groups.append((q, BLUE, (0,-82,0)))
    yield "02", "Wrist output", "The green plate traps all eight orange case screws.", groups, (.82,-1,.47)
    groups = []
    for k,q in p.items():
        if k == "T29_frame":
            groups.append((q, ICE, (-60,0,0)))
        elif k.startswith("T28_beam"):
            groups.append((sleeves[k], GLOW, (0,0,0)))
        elif k == "T29_yoke":
            groups.append((q, SEA, (65,0,0)))
        elif k.startswith("T28_M6"):
            groups.append((q, BLUE, (175,0,0)))
        elif k.startswith("T28_keeper"):
            groups.append((q, INK, (210,0,0)))
    yield "03", "Tray support", "Four orange sleeves span the frame and green yoke.", groups, (1,-1.26,.62)
    groups = []
    for k,q in p.items():
        if k in ("G25_R_cap","G25_R_tire","G25_R_face","G25_R_rear"):
            groups.append((q, INK if k.endswith("tire") else ICE, (0,-50,0)))
        elif k == "G25_R_pilot":
            groups.append((q, GLOW, (0,-50,0)))
        elif k.startswith("G30_R_") and k.endswith("_carrier"):
            groups.append((q, SEA, (22 if "fore" in k else -22,0,0)))
        elif k.startswith("G25_R_") and "_M8_" in k:
            groups.append((q, BLUE, (22 if "fore" in k else -22,75,0)))
    yield "04", "Wheel pilot", "The split carrier can foul the orange pilot within key play.", groups, (1.3,1,.62)


def draw(dest):
    out = Image.new("RGB", (1600, 1120), "#ffffff")
    ink = ImageDraw.Draw(out)
    face = lambda n, bold=False: ImageFont.truetype("DejaVuSans"+("-Bold" if bold else "")+".ttf",n)
    ink.text((48,18), "SPARK-1   /   MECHANICAL REVIEW", fill=INK, font=face(32,True))
    ink.text((1552,26), "G32     •     DIGITAL STUDY",fill=SEA,font=face(20,True),anchor="ra")
    for i,(index,title,note,parts,eye) in enumerate(plates(load())):
        x,y = 44+772*(i%2), 88+483*(i//2)
        out.paste(render(parts,eye),(x,y))
        ink.text((x,y+380), index, fill="#bb4808", font=face(27,True))
        ink.text((x+60,y+380), title, fill=INK, font=face(27,True))
        ink.text((x,y+422), note, fill=INK, font=face(21))
    ink.text((46,1061), "Selected solids, separated for clarity. Views have independent scales. No assembly or service release.",
             fill=BLUE,font=face(22))
    out.save(dest)


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
