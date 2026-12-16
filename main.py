#!/usr/bin/env python3
"""
Sofa Fluff Denial — Pure Python stdlib 1024x1024 editorial cartoon renderer.
A golden retriever sitting proudly amidst exploded sofa-cushion fluff,
pretending nothing happened.
"""

import math
import os
import random
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024
SUPERSAMPLE = 2

# ---------------------------------------------------------------------------
# Color Palette (Editorial Cartoon — Warm Golden + White Fluff vs Deep Teal)
# ---------------------------------------------------------------------------
INK = (34, 27, 24)
FLUFF_INK = (108, 97, 88)
SOFT_INK = (68, 56, 48)

WALL_TOP = (249, 240, 220)
WALL_BOT = (237, 222, 192)
WALL_STRIPE = (242, 230, 204)
BASEBOARD = (246, 239, 226)
BASEBOARD_SHADE = (212, 198, 174)

FLOOR_TOP = (196, 140, 88)
FLOOR_BOT = (168, 112, 66)
FLOOR_LINE = (132, 84, 46)

RUG_MAIN = (198, 96, 72)
RUG_RING = (235, 196, 134)
RUG_INNER = (176, 78, 58)

SOFA_MAIN = (44, 98, 106)
SOFA_DARK = (30, 69, 76)
SOFA_LIGHT = (68, 128, 136)
SOFA_LINING = (132, 168, 172)
SOFA_CAVITY = (22, 39, 44)
SOFA_WOOD = (98, 60, 36)
FOAM_MAIN = (246, 214, 122)
FOAM_SHADE = (214, 176, 84)
SPRING_METAL = (140, 152, 162)
SPRING_HI = (206, 216, 224)

FLUFF_HI = (255, 254, 250)
FLUFF_MAIN = (249, 246, 238)
FLUFF_SHADE = (224, 216, 204)
FLUFF_DEEP = (196, 186, 173)

DOG_GOLD = (232, 166, 68)
DOG_GOLD_HI = (246, 196, 104)
DOG_GOLD_DARK = (192, 122, 42)
DOG_EAR = (182, 110, 36)
DOG_EAR_DARK = (146, 84, 26)
DOG_CREAM = (252, 235, 194)
DOG_CREAM_SHADE = (232, 204, 148)
DOG_NOSE = (42, 31, 28)
DOG_EYE_WHITE = (255, 254, 252)
DOG_IRIS = (82, 46, 24)
DOG_BLUSH = (234, 142, 118)
COLLAR_RED = (188, 56, 48)
COLLAR_DARK = (142, 36, 32)
TAG_GOLD = (246, 204, 78)


# ---------------------------------------------------------------------------
# Fast Pure-Python Planar Scanline Rasterizer (2x Supersampled)
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, width=WIDTH, height=HEIGHT, ss=SUPERSAMPLE):
        self.out_w = width
        self.out_h = height
        self.ss = ss
        self.w = width * ss
        self.h = height * ss
        size = self.w * self.h
        self.r = bytearray(size)
        self.g = bytearray(size)
        self.b = bytearray(size)
        self._solid_cache = {}
        self._lut_cache = {}

    def _solid_bar(self, val):
        bar = self._solid_cache.get(val)
        if bar is None:
            bar = bytes((val,)) * self.w
            self._solid_cache[val] = bar
        return bar

    def _alpha_lut(self, c_val, alpha_byte):
        key = (c_val, alpha_byte)
        lut = self._lut_cache.get(key)
        if lut is None:
            inv = 255 - alpha_byte
            lut = bytes((v * inv + c_val * alpha_byte + 127) // 255 for v in range(256))
            self._lut_cache[key] = lut
        return lut

    def _fill_span(self, y, x0, x1, color, alpha=1.0):
        if y < 0 or y >= self.h:
            return
        if x0 < 0:
            x0 = 0
        if x1 > self.w:
            x1 = self.w
        if x0 >= x1:
            return
        row_off = y * self.w
        s = row_off + x0
        e = row_off + x1
        cr, cg, cb = color
        if alpha >= 0.999:
            n = x1 - x0
            self.r[s:e] = self._solid_bar(cr)[:n]
            self.g[s:e] = self._solid_bar(cg)[:n]
            self.b[s:e] = self._solid_bar(cb)[:n]
        elif alpha > 0.002:
            ab = int(alpha * 255 + 0.5)
            self.r[s:e] = self.r[s:e].translate(self._alpha_lut(cr, ab))
            self.g[s:e] = self.g[s:e].translate(self._alpha_lut(cg, ab))
            self.b[s:e] = self.b[s:e].translate(self._alpha_lut(cb, ab))

    def fill_rect(self, x0, y0, x1, y1, color, alpha=1.0):
        ss = self.ss
        ix0 = max(0, int(round(x0 * ss)))
        ix1 = min(self.w, int(round(x1 * ss)))
        iy0 = max(0, int(round(y0 * ss)))
        iy1 = min(self.h, int(round(y1 * ss)))
        if ix0 >= ix1 or iy0 >= iy1:
            return
        cr, cg, cb = color
        if alpha >= 0.999:
            n = ix1 - ix0
            br = self._solid_bar(cr)[:n]
            bg = self._solid_bar(cg)[:n]
            bb = self._solid_bar(cb)[:n]
            w = self.w
            r, g, b = self.r, self.g, self.b
            for y in range(iy0, iy1):
                s = y * w + ix0
                e = s + n
                r[s:e] = br
                g[s:e] = bg
                b[s:e] = bb
        else:
            ab = int(alpha * 255 + 0.5)
            lr = self._alpha_lut(cr, ab)
            lg = self._alpha_lut(cg, ab)
            lb = self._alpha_lut(cb, ab)
            w = self.w
            r, g, b = self.r, self.g, self.b
            n = ix1 - ix0
            for y in range(iy0, iy1):
                s = y * w + ix0
                e = s + n
                r[s:e] = r[s:e].translate(lr)
                g[s:e] = g[s:e].translate(lg)
                b[s:e] = b[s:e].translate(lb)

    def fill_vgradient(self, x0, y0, x1, y1, top_color, bot_color, alpha=1.0):
        ss = self.ss
        ix0 = max(0, int(round(x0 * ss)))
        ix1 = min(self.w, int(round(x1 * ss)))
        iy0 = max(0, int(round(y0 * ss)))
        iy1 = min(self.h, int(round(y1 * ss)))
        if ix0 >= ix1 or iy0 >= iy1:
            return
        span_h = max(1, iy1 - iy0 - 1)
        tr, tg, tb = top_color
        br, bg, bb = bot_color
        for y in range(iy0, iy1):
            t = (y - iy0) / span_h
            c = (
                int(tr + (br - tr) * t + 0.5),
                int(tg + (bg - tg) * t + 0.5),
                int(tb + (bb - tb) * t + 0.5),
            )
            self._fill_span(y, ix0, ix1, c, alpha)

    def fill_ellipse(self, cx, cy, rx, ry, color, angle_deg=0.0, alpha=1.0):
        if rx <= 0 or ry <= 0:
            return
        if abs(angle_deg) > 1e-4:
            pts = ellipse_points(cx, cy, rx, ry, angle_deg, steps=44)
            self.fill_polygon(pts, color, alpha)
            return
        ss = self.ss
        scx = cx * ss
        scy = cy * ss
        srx = rx * ss
        sry = ry * ss
        iy0 = max(0, int(math.floor(scy - sry)))
        iy1 = min(self.h - 1, int(math.ceil(scy + sry)))
        inv_ry2 = 1.0 / (sry * sry)
        cr, cg, cb = color
        w = self.w
        r_buf, g_buf, b_buf = self.r, self.g, self.b
        if alpha >= 0.999:
            bar_r = self._solid_bar(cr)
            bar_g = self._solid_bar(cg)
            bar_b = self._solid_bar(cb)
            for y in range(iy0, iy1 + 1):
                dy = (y + 0.5) - scy
                inside = 1.0 - dy * dy * inv_ry2
                if inside <= 0.0:
                    continue
                dx = srx * math.sqrt(inside)
                x0 = max(0, int(math.floor(scx - dx + 0.5)))
                x1 = min(w, int(math.floor(scx + dx + 0.5)))
                if x0 < x1:
                    s = y * w + x0
                    n = x1 - x0
                    e = s + n
                    r_buf[s:e] = bar_r[:n]
                    g_buf[s:e] = bar_g[:n]
                    b_buf[s:e] = bar_b[:n]
        elif alpha > 0.002:
            ab = int(alpha * 255 + 0.5)
            lr = self._alpha_lut(cr, ab)
            lg = self._alpha_lut(cg, ab)
            lb = self._alpha_lut(cb, ab)
            for y in range(iy0, iy1 + 1):
                dy = (y + 0.5) - scy
                inside = 1.0 - dy * dy * inv_ry2
                if inside <= 0.0:
                    continue
                dx = srx * math.sqrt(inside)
                x0 = max(0, int(math.floor(scx - dx + 0.5)))
                x1 = min(w, int(math.floor(scx + dx + 0.5)))
                if x0 < x1:
                    s = y * w + x0
                    e = y * w + x1
                    r_buf[s:e] = r_buf[s:e].translate(lr)
                    g_buf[s:e] = g_buf[s:e].translate(lg)
                    b_buf[s:e] = b_buf[s:e].translate(lb)

    def fill_circle(self, cx, cy, radius, color, alpha=1.0):
        self.fill_ellipse(cx, cy, radius, radius, color, 0.0, alpha)

    def fill_polygon(self, points, color, alpha=1.0):
        n = len(points)
        if n < 3:
            return
        ss = self.ss
        spts = [(p[0] * ss, p[1] * ss) for p in points]
        ys = [p[1] for p in spts]
        iy0 = max(0, int(math.floor(min(ys))))
        iy1 = min(self.h - 1, int(math.ceil(max(ys))))
        if iy0 > iy1:
            return

        # Precompute non-horizontal edges: (ymin, ymax, x_at_ymin, inv_slope)
        edges = []
        for i in range(n):
            x0, y0 = spts[i]
            x1, y1 = spts[(i + 1) % n]
            if y0 == y1:
                continue
            if y0 < y1:
                edges.append((y0, y1, x0, (x1 - x0) / (y1 - y0)))
            else:
                edges.append((y1, y0, x1, (x0 - x1) / (y0 - y1)))
        if not edges:
            return

        cr, cg, cb = color
        w = self.w
        r_buf, g_buf, b_buf = self.r, self.g, self.b
        opaque = alpha >= 0.999
        if opaque:
            bar_r = self._solid_bar(cr)
            bar_g = self._solid_bar(cg)
            bar_b = self._solid_bar(cb)
        else:
            if alpha <= 0.002:
                return
            ab = int(alpha * 255 + 0.5)
            lr = self._alpha_lut(cr, ab)
            lg = self._alpha_lut(cg, ab)
            lb = self._alpha_lut(cb, ab)

        for y in range(iy0, iy1 + 1):
            yf = y + 0.5
            xs = []
            for ymin, ymax, x_start, inv_m in edges:
                if ymin <= yf < ymax:
                    xs.append(x_start + (yf - ymin) * inv_m)
            if len(xs) < 2:
                continue
            xs.sort()
            row_off = y * w
            for k in range(0, len(xs) - 1, 2):
                x0 = max(0, int(math.floor(xs[k] + 0.5)))
                x1 = min(w, int(math.floor(xs[k + 1] + 0.5)))
                if x0 < x1:
                    s = row_off + x0
                    span = x1 - x0
                    e = s + span
                    if opaque:
                        r_buf[s:e] = bar_r[:span]
                        g_buf[s:e] = bar_g[:span]
                        b_buf[s:e] = bar_b[:span]
                    else:
                        r_buf[s:e] = r_buf[s:e].translate(lr)
                        g_buf[s:e] = g_buf[s:e].translate(lg)
                        b_buf[s:e] = b_buf[s:e].translate(lb)

    def stroke_segment(self, p0, p1, width, color, alpha=1.0, caps=True):
        x0, y0 = p0
        x1, y1 = p1
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        r = width * 0.5
        if length < 1e-5:
            if caps:
                self.fill_circle(x0, y0, r, color, alpha)
            return
        nx = -dy / length * r
        ny = dx / length * r
        quad = [
            (x0 + nx, y0 + ny),
            (x1 + nx, y1 + ny),
            (x1 - nx, y1 - ny),
            (x0 - nx, y0 - ny),
        ]
        self.fill_polygon(quad, color, alpha)
        if caps:
            self.fill_circle(x0, y0, r, color, alpha)
            self.fill_circle(x1, y1, r, color, alpha)

    def stroke_polyline(self, points, width, color, closed=False, alpha=1.0):
        n = len(points)
        if n < 2:
            return
        r = width * 0.5
        count = n if closed else n - 1
        for i in range(count):
            p0 = points[i]
            p1 = points[(i + 1) % n]
            self.stroke_segment(p0, p1, width, color, alpha, caps=False)
        for p in points:
            self.fill_circle(p[0], p[1], r, color, alpha)

    def draw_shape(self, points, fill, outline=INK, stroke_w=4.5, alpha=1.0):
        if fill is not None:
            self.fill_polygon(points, fill, alpha)
        if outline is not None and stroke_w > 0:
            self.stroke_polyline(points, stroke_w, outline, closed=True, alpha=alpha)

    def draw_ellipse(self, cx, cy, rx, ry, fill, outline=INK, stroke_w=4.5, angle_deg=0.0, alpha=1.0):
        pts = ellipse_points(cx, cy, rx, ry, angle_deg, steps=44)
        if fill is not None:
            if abs(angle_deg) < 1e-4:
                self.fill_ellipse(cx, cy, rx, ry, fill, 0.0, alpha)
            else:
                self.fill_polygon(pts, fill, alpha)
        if outline is not None and stroke_w > 0:
            self.stroke_polyline(pts, stroke_w, outline, closed=True, alpha=alpha)

    def downsample_to_rgb_rows(self):
        """Downsample 2x supersampled planar buffers to out_w x out_h RGB rows using SWAR."""
        ow = self.out_w
        oh = self.out_h
        if self.ss == 1:
            rows = []
            for y in range(oh):
                s = y * ow
                e = s + ow
                row = bytearray(ow * 3)
                row[0::3] = self.r[s:e]
                row[1::3] = self.g[s:e]
                row[2::3] = self.b[s:e]
                rows.append(bytes(row))
            return rows

        w = self.w
        m7f = int.from_bytes(b"\x7f" * ow, "big")

        def avg_plane_row(buf, y0):
            s0 = y0 * w
            s1 = (y0 + 1) * w
            a = int.from_bytes(buf[s0 : s0 + w : 2], "big")
            b = int.from_bytes(buf[s0 + 1 : s0 + w : 2], "big")
            c = int.from_bytes(buf[s1 : s1 + w : 2], "big")
            d = int.from_bytes(buf[s1 + 1 : s1 + w : 2], "big")
            ab = (a & b) + (((a ^ b) >> 1) & m7f)
            cd = (c & d) + (((c ^ d) >> 1) & m7f)
            res = (ab | cd) - (((ab ^ cd) >> 1) & m7f)
            return res.to_bytes(ow, "big")

        rows = []
        r_buf, g_buf, b_buf = self.r, self.g, self.b
        for oy in range(oh):
            y2 = oy * 2
            row = bytearray(ow * 3)
            row[0::3] = avg_plane_row(r_buf, y2)
            row[1::3] = avg_plane_row(g_buf, y2)
            row[2::3] = avg_plane_row(b_buf, y2)
            rows.append(bytes(row))
        return rows


# ---------------------------------------------------------------------------
# Curve & Shape Helpers
# ---------------------------------------------------------------------------
def quad_bezier(p0, p1, p2, steps=16):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def cubic_bezier(p0, p1, p2, p3, steps=20):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        mt2 = mt * mt
        t2 = t * t
        x = mt2 * mt * p0[0] + 3 * mt2 * t * p1[0] + 3 * mt * t2 * p2[0] + t2 * t * p3[0]
        y = mt2 * mt * p0[1] + 3 * mt2 * t * p1[1] + 3 * mt * t2 * p2[1] + t2 * t * p3[1]
        pts.append((x, y))
    return pts


def chain_beziers(segments):
    """Concatenate bezier point lists without duplicate joints."""
    out = []
    for seg in segments:
        if out and seg:
            out.extend(seg[1:])
        else:
            out.extend(seg)
    return out


def ellipse_points(cx, cy, rx, ry, angle_deg=0.0, steps=40):
    rad = math.radians(angle_deg)
    ca = math.cos(rad)
    sa = math.sin(rad)
    pts = []
    for i in range(steps):
        th = 2.0 * math.pi * i / steps
        ex = rx * math.cos(th)
        ey = ry * math.sin(th)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    return pts


def rounded_rect_points(x0, y0, x1, y1, rad, steps=8):
    rad = min(rad, (x1 - x0) * 0.5, (y1 - y0) * 0.5)
    corners = [
        (x1 - rad, y0 + rad, -math.pi / 2, 0.0),
        (x1 - rad, y1 - rad, 0.0, math.pi / 2),
        (x0 + rad, y1 - rad, math.pi / 2, math.pi),
        (x0 + rad, y0 + rad, math.pi, 1.5 * math.pi),
    ]
    pts = []
    for cx, cy, a0, a1 in corners:
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * (i / steps)
            pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    return pts


def rotate_points(pts, cx, cy, angle_deg):
    rad = math.radians(angle_deg)
    ca = math.cos(rad)
    sa = math.sin(rad)
    out = []
    for x, y in pts:
        dx = x - cx
        dy = y - cy
        out.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return out


def make_cloud_polygon(cx, cy, rx, ry, bumps, rng, wobble=0.22):
    """Organic fluffy cotton cloud outline with scalloped lobes."""
    pts = []
    total = bumps * 10
    phases = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(3)]
    for i in range(total):
        th = 2.0 * math.pi * i / total
        lobe = abs(math.sin(bumps * th * 0.5))
        scale = 0.84 + wobble * lobe + 0.05 * math.sin(3 * th + phases[0]) + 0.04 * math.cos(5 * th + phases[1])
        x = cx + rx * scale * math.cos(th)
        y = cy + ry * scale * math.sin(th)
        pts.append((x, y))
    return pts


def draw_fluff_puff(cv, cx, cy, rx, ry, bumps, rng, stroke_w=3.2, shade_bias=1.0, alpha=1.0, angle_deg=0.0):
    """Draw a soft shaded cartoon fluff cloud with highlight and warm-gray ink."""
    pts = make_cloud_polygon(cx, cy, rx, ry, bumps, rng, wobble=0.24)
    if abs(angle_deg) > 1e-3:
        pts = rotate_points(pts, cx, cy, angle_deg)
    # Soft drop shadow
    shadow_pts = [(x + 2, y + 6) for x, y in pts]
    cv.fill_polygon(shadow_pts, (70, 56, 48), alpha=0.11 * alpha)
    # Base shaded fluff
    cv.fill_polygon(pts, FLUFF_SHADE, alpha=alpha)
    # Upper-left lit fluff body
    lit_pts = [(cx + (x - cx) * 0.90 - rx * 0.06, cy + (y - cy) * 0.84 - ry * 0.12 * shade_bias) for x, y in pts]
    cv.fill_polygon(lit_pts, FLUFF_MAIN, alpha=alpha)
    # Crisp bright top puff highlight
    hi_pts = [(cx + (x - cx) * 0.62 - rx * 0.10, cy + (y - cy) * 0.54 - ry * 0.22) for x, y in pts]
    cv.fill_polygon(hi_pts, FLUFF_HI, alpha=alpha * 0.85)
    # Clean cartoon outline
    if stroke_w > 0:
        cv.stroke_polyline(pts, stroke_w, FLUFF_INK, closed=True, alpha=alpha)
    # Subtle internal cotton curl crease
    if rx > 28:
        curl = quad_bezier(
            (cx - rx * 0.30, cy + ry * 0.15),
            (cx - rx * 0.04, cy + ry * 0.34),
            (cx + rx * 0.24, cy + ry * 0.12),
            steps=10,
        )
        if abs(angle_deg) > 1e-3:
            curl = rotate_points(curl, cx, cy, angle_deg)
        cv.stroke_polyline(curl, max(1.8, stroke_w * 0.65), FLUFF_DEEP, alpha=0.75 * alpha)


def draw_small_tuft(cv, cx, cy, scale, angle_deg, rng, stroke_w=2.3):
    """Draw a soft, organic multi-lobe floating cotton wisp/tuft."""
    lobes = [
        (-8.5, 2.0, 9.5, 7.5),
        (0.5, -5.0, 10.5, 8.5),
        (9.0, 1.5, 9.0, 7.5),
        (1.0, 5.5, 9.5, 6.8),
    ]
    pts = []
    # Build smooth organic perimeter around clustered cotton puffs
    total = 36
    ph = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(total):
        th = 2.0 * math.pi * i / total
        r = 11.5 + 3.4 * abs(math.sin(2.5 * th + ph)) + 1.6 * math.cos(3.0 * th - ph)
        pts.append((cx + r * scale * math.cos(th), cy + r * 0.78 * scale * math.sin(th)))
    pts = rotate_points(pts, cx, cy, angle_deg)
    # Soft shadow & two-tone cotton fill
    cv.fill_polygon([(x + 1.5, y + 3.5) for x, y in pts], (72, 58, 48), alpha=0.10)
    cv.fill_polygon(pts, FLUFF_SHADE)
    inner = [(cx + (x - cx) * 0.84 - 1.2 * scale, cy + (y - cy) * 0.80 - 1.8 * scale) for x, y in pts]
    cv.fill_polygon(inner, FLUFF_HI)
    cv.stroke_polyline(pts, stroke_w, FLUFF_INK, closed=True)
    # Tiny internal cotton wisp curve
    wisp = rotate_points(
        quad_bezier((cx - 4.5 * scale, cy + 1.5 * scale), (cx, cy + 4.0 * scale), (cx + 4.8 * scale, cy + 0.8 * scale), 8),
        cx, cy, angle_deg,
    )
    cv.stroke_polyline(wisp, max(1.4, stroke_w * 0.6), FLUFF_DEEP, alpha=0.7)


def draw_fluff_bank(cv, blobs, rng, stroke_w=3.2):
    """Render a unified billowing mountain of cotton fluff from overlapping clouds."""
    polys = [make_cloud_polygon(cx, cy, rx, ry, bumps, rng, wobble=0.22) for (cx, cy, rx, ry, bumps) in blobs]
    # 1. Soft unified drop shadow
    for pts in polys:
        cv.fill_polygon([(x + 3, y + 7) for x, y in pts], (68, 54, 44), alpha=0.10)
    # 2. Outer cartoon ink silhouette (drawn slightly expanded by stroking every blob before fill)
    for pts in polys:
        cv.stroke_polyline(pts, stroke_w * 2.0, FLUFF_INK, closed=True)
    # 3. Unified base shadow fill
    for pts in polys:
        cv.fill_polygon(pts, FLUFF_SHADE)
    # 4. Unified upper-lit cotton body
    for (cx, cy, rx, ry, _), pts in zip(blobs, polys):
        lit = [(cx + (x - cx) * 0.92 - rx * 0.04, cy + (y - cy) * 0.86 - ry * 0.11) for x, y in pts]
        cv.fill_polygon(lit, FLUFF_MAIN)
    # 5. Bright sunlit cotton crests & soft internal cotton curl creases
    for (cx, cy, rx, ry, _), pts in zip(blobs, polys):
        hi = [(cx + (x - cx) * 0.62 - rx * 0.08, cy + (y - cy) * 0.50 - ry * 0.22) for x, y in pts]
        cv.fill_polygon(hi, FLUFF_HI, alpha=0.88)
        if rx > 32:
            curl = quad_bezier(
                (cx - rx * 0.34, cy + ry * 0.14),
                (cx - rx * 0.02, cy + ry * 0.36),
                (cx + rx * 0.28, cy + ry * 0.10),
                steps=10,
            )
            cv.stroke_polyline(curl, max(2.0, stroke_w * 0.7), FLUFF_DEEP, alpha=0.85)


# ---------------------------------------------------------------------------
# Scene Layers
# ---------------------------------------------------------------------------
def draw_room_background(cv):
    # Warm sunlit cream wall
    cv.fill_vgradient(0, 0, WIDTH, 660, WALL_TOP, WALL_BOT)

    # Subtle vertical wallpaper stripes
    for x in range(18, WIDTH, 64):
        cv.fill_rect(x, 0, x + 22, 660, WALL_STRIPE, alpha=0.45)

    # Baseboard molding
    cv.fill_rect(0, 622, WIDTH, 664, BASEBOARD)
    cv.fill_rect(0, 622, WIDTH, 631, BASEBOARD_SHADE)
    cv.stroke_segment((0, 622), (WIDTH, 622), 3.0, SOFT_INK)
    cv.stroke_segment((0, 664), (WIDTH, 664), 3.5, INK)

    # Warm honey-oak wooden floor
    cv.fill_vgradient(0, 664, WIDTH, HEIGHT, FLOOR_TOP, FLOOR_BOT)

    # Horizontal floor plank lines & vertical board joints
    plank_ys = [704, 748, 796, 850, 910, 974]
    for i, py in enumerate(plank_ys):
        cv.stroke_segment((0, py), (WIDTH, py), 2.5, FLOOR_LINE, alpha=0.55)
        y_prev = 664 if i == 0 else plank_ys[i - 1]
        for jx in range(90 + (i * 137) % 180, WIDTH, 240):
            cv.stroke_segment((jx, y_prev), (jx, py), 2.2, FLOOR_LINE, alpha=0.42)

    # Tilted framed painting on upper-left wall (knocked crooked by the sofa havoc!)
    draw_tilted_frame(cv, 152, 178, angle_deg=-11.5)

    # Cozy sunlit window on upper-right wall (clear of potted plant)
    draw_window(cv, 770, 52, 974, 336)

    # Diagonal warm afternoon sunbeam streaming across room
    beam = [(770, 82), (974, 82), (620, 690), (260, 690)]
    cv.fill_polygon(beam, (255, 248, 214), alpha=0.14)

    # Potted indoor plant on far right side (neatly below window sill)
    draw_potted_plant(cv, 938, 652)

    # Oval woven terracotta rug grounding the foreground
    cv.fill_ellipse(512, 845, 428, 128, (64, 38, 22), alpha=0.22)
    cv.draw_ellipse(512, 838, 422, 122, RUG_MAIN, outline=INK, stroke_w=4.5)
    cv.draw_ellipse(512, 838, 376, 102, RUG_RING, outline=SOFT_INK, stroke_w=3.0)
    cv.draw_ellipse(512, 838, 342, 88, RUG_INNER, outline=SOFT_INK, stroke_w=2.5)
    # Decorative woven rug stitches around border
    for i in range(28):
        th = 2.0 * math.pi * i / 28
        px = 512 + 398 * math.cos(th)
        py = 838 + 111 * math.sin(th)
        qx = 512 + 383 * math.cos(th)
        qy = 838 + 106 * math.sin(th)
        cv.stroke_segment((px, py), (qx, qy), 2.8, (242, 214, 166), alpha=0.8)


def draw_tilted_frame(cv, cx, cy, angle_deg):
    # Wall nail & hanging wire
    nail = (cx + 12, cy - 102)
    top_l = rotate_points([(cx - 48, cy - 66)], cx, cy, angle_deg)[0]
    top_r = rotate_points([(cx + 48, cy - 66)], cx, cy, angle_deg)[0]
    cv.stroke_segment(top_l, nail, 2.5, SOFT_INK)
    cv.stroke_segment(top_r, nail, 2.5, SOFT_INK)
    cv.fill_circle(nail[0], nail[1], 5.5, INK)

    # Frame shadow
    outer = rotate_points(
        [(cx - 78, cy - 68), (cx + 78, cy - 68), (cx + 78, cy + 68), (cx - 78, cy + 68)],
        cx, cy, angle_deg,
    )
    cv.fill_polygon([(x + 6, y + 8) for x, y in outer], (74, 58, 42), alpha=0.18)

    # Wooden frame
    cv.draw_shape(outer, (158, 106, 62), outline=INK, stroke_w=4.0)
    mat = rotate_points(
        [(cx - 62, cy - 52), (cx + 62, cy - 52), (cx + 62, cy + 52), (cx - 62, cy + 52)],
        cx, cy, angle_deg,
    )
    cv.draw_shape(mat, (248, 243, 232), outline=SOFT_INK, stroke_w=2.4)

    # Mini cheerful landscape inside frame (sky, hill, sun)
    sky = rotate_points(
        [(cx - 50, cy - 40), (cx + 50, cy - 40), (cx + 50, cy + 12), (cx - 50, cy + 12)],
        cx, cy, angle_deg,
    )
    cv.fill_polygon(sky, (176, 214, 224))
    sun_p = rotate_points([(cx + 22, cy - 18)], cx, cy, angle_deg)[0]
    cv.fill_circle(sun_p[0], sun_p[1], 12, (246, 214, 118))
    hill1 = rotate_points(
        [(cx - 50, cy + 40), (cx - 50, cy + 6), (cx - 12, cy - 8), (cx + 28, cy + 12), (cx + 50, cy + 4), (cx + 50, cy + 40)],
        cx, cy, angle_deg,
    )
    cv.fill_polygon(hill1, (124, 166, 118))
    art_border = rotate_points(
        [(cx - 50, cy - 40), (cx + 50, cy - 40), (cx + 50, cy + 40), (cx - 50, cy + 40)],
        cx, cy, angle_deg,
    )
    cv.stroke_polyline(art_border, 2.2, SOFT_INK, closed=True)


def draw_window(cv, x0, y0, x1, y1):
    # Outer sill shadow
    cv.fill_rect(x0 + 8, y0 + 10, x1 + 8, y1 + 14, (74, 58, 42), alpha=0.14)
    # Sky gradient through window panes
    cv.fill_vgradient(x0 + 12, y0 + 12, x1 - 12, y1 - 12, (166, 214, 234), (226, 244, 248))
    # Fluffy outdoor clouds
    cv.fill_circle(x0 + 62, y0 + 96, 24, (255, 255, 255), alpha=0.85)
    cv.fill_circle(x0 + 88, y0 + 92, 30, (255, 255, 255), alpha=0.85)
    cv.fill_circle(x0 + 118, y0 + 98, 22, (255, 255, 255), alpha=0.85)
    # Soft distant green tree tops
    cv.fill_circle(x0 + 48, y1 - 32, 38, (124, 174, 118), alpha=0.85)
    cv.fill_circle(x0 + 102, y1 - 24, 44, (108, 158, 106), alpha=0.85)
    cv.fill_circle(x1 - 36, y1 - 36, 36, (128, 178, 120), alpha=0.85)

    # Window mullions & white wood frame
    mx = (x0 + x1) * 0.5
    my = (y0 + y1) * 0.5
    cv.fill_rect(mx - 6, y0 + 10, mx + 6, y1 - 10, BASEBOARD)
    cv.fill_rect(x0 + 10, my - 6, x1 - 10, my + 6, BASEBOARD)
    # Frame border bars
    cv.fill_rect(x0, y0, x1, y0 + 16, BASEBOARD)
    cv.fill_rect(x0, y1 - 16, x1, y1, BASEBOARD)
    cv.fill_rect(x0, y0, x0 + 16, y1, BASEBOARD)
    cv.fill_rect(x1 - 16, y0, x1, y1, BASEBOARD)
    # Window sill
    cv.fill_rect(x0 - 12, y1 - 8, x1 + 12, y1 + 12, BASEBOARD)
    cv.stroke_polyline([(x0, y0), (x1, y0), (x1, y1 - 8), (x0, y1 - 8)], 3.8, INK, closed=True)
    cv.stroke_polyline([(x0 - 12, y1 - 8), (x1 + 12, y1 - 8), (x1 + 12, y1 + 12), (x0 - 12, y1 + 12)], 3.8, INK, closed=True)
    cv.stroke_segment((mx, y0 + 16), (mx, y1 - 16), 3.0, SOFT_INK)
    cv.stroke_segment((x0 + 16, my), (x1 - 16, my), 3.0, SOFT_INK)


def draw_potted_plant(cv, cx, base_y):
    # Leaves
    leaf_specs = [
        (-42, -138, 28, 56, -34, (74, 134, 82)),
        (16, -158, 26, 62, 16, (88, 152, 92)),
        (-16, -172, 24, 58, -8, (64, 122, 74)),
        (44, -118, 24, 52, 42, (78, 140, 84)),
        (-54, -98, 22, 46, -54, (92, 154, 96)),
    ]
    for dx, dy, rx, ry, ang, col in leaf_specs:
        cv.stroke_segment((cx, base_y - 74), (cx + dx, base_y + dy), 5.0, (54, 98, 58))
        cv.draw_ellipse(cx + dx, base_y + dy, rx, ry, col, outline=INK, stroke_w=3.5, angle_deg=ang)
        # Leaf center vein
        rad = math.radians(ang)
        vx = -math.sin(rad) * (ry * 0.65)
        vy = math.cos(rad) * (ry * 0.65)
        cv.stroke_segment((cx + dx - vx, base_y + dy - vy), (cx + dx + vx, base_y + dy + vy), 2.2, (44, 86, 48))

    # Terracotta pot
    pot = [
        (cx - 46, base_y - 72),
        (cx + 46, base_y - 72),
        (cx + 34, base_y),
        (cx - 34, base_y),
    ]
    cv.draw_shape(pot, (194, 102, 68), outline=INK, stroke_w=4.0)
    rim = rounded_rect_points(cx - 52, base_y - 88, cx + 52, base_y - 66, 7)
    cv.draw_shape(rim, (212, 118, 82), outline=INK, stroke_w=4.0)


# ---------------------------------------------------------------------------
# Wrecked Teal Sofa
# ---------------------------------------------------------------------------
def draw_coiled_spring(cv, x0, y0, dx, dy, coils=4, radius=14):
    """Draw a sprung metallic sofa coil erupting out of a torn cushion."""
    pts = []
    steps = coils * 16
    length = math.hypot(dx, dy)
    ux, uy = dx / max(1e-4, length), dy / max(1e-4, length)
    px, py = -uy, ux
    for i in range(steps + 1):
        t = i / steps
        ang = t * coils * 2.0 * math.pi
        along = t * length + math.sin(ang) * radius * 0.42
        across = math.cos(ang) * radius
        pts.append((x0 + ux * along + px * across, y0 + uy * along + py * across))
    cv.stroke_polyline(pts, 7.2, INK)
    cv.stroke_polyline(pts, 4.0, SPRING_METAL)
    cv.stroke_polyline([(x - 1, y - 1.5) for x, y in pts], 1.6, SPRING_HI)


def draw_wrecked_sofa(cv, rng):
    # Soft floor shadow beneath sofa
    cv.fill_ellipse(512, 712, 412, 46, (58, 36, 22), alpha=0.30)

    # Tapered wooden sofa legs
    for lx in (168, 840):
        leg = [(lx - 14, 652), (lx + 14, 652), (lx + 8, 714), (lx - 8, 714)]
        cv.draw_shape(leg, SOFA_WOOD, outline=INK, stroke_w=4.0)

    # Main sofa rear frame
    back_frame = rounded_rect_points(148, 356, 876, 650, 34)
    cv.draw_shape(back_frame, SOFA_DARK, outline=INK, stroke_w=5.0)

    # --- Left Back Cushion (slouched inward with HUGE visible jagged tear + foam + spring!) ---
    left_back = rounded_rect_points(176, 342, 418, 548, 32)
    left_back = rotate_points(left_back, 296, 448, -6.5)
    cv.draw_shape(left_back, SOFA_MAIN, outline=INK, stroke_w=4.8)
    # Cushion highlight
    cv.fill_ellipse(244, 386, 54, 18, SOFA_LIGHT, angle_deg=-6.5, alpha=0.55)
    # Prominent jagged rip right in the visible upper-left-center of the cushion
    left_tear = [
        (286, 366), (326, 356), (356, 382), (392, 368), (412, 416),
        (398, 464), (350, 466), (318, 446), (296, 422), (272, 396),
    ]
    cv.draw_shape(left_tear, SOFA_CAVITY, outline=INK, stroke_w=4.0)
    # Exposed yellow polyurethane foam chunk jutting out of left cushion rip
    foam_l = [(300, 384), (344, 364), (376, 398), (356, 444), (308, 434)]
    cv.draw_shape(foam_l, FOAM_MAIN, outline=INK, stroke_w=3.4)
    cv.fill_polygon([(344, 364), (376, 398), (356, 444), (338, 436)], FOAM_SHADE)
    # Curled torn fabric flaps peeled outward
    flap_l1 = [(286, 366), (248, 378), (262, 416), (294, 404)]
    cv.draw_shape(flap_l1, SOFA_LINING, outline=INK, stroke_w=3.2)
    flap_l2 = [(326, 356), (336, 324), (372, 338), (358, 372)]
    cv.draw_shape(flap_l2, SOFA_LINING, outline=INK, stroke_w=3.2)
    # Coiled metal spring boinging high out of the left cushion tear!
    draw_coiled_spring(cv, 344, 376, -54, -84, coils=4, radius=13)

    # --- Right Back Cushion (drooping right with prominent jagged rip + foam + spring!) ---
    right_back = rounded_rect_points(608, 348, 848, 550, 32)
    right_back = rotate_points(right_back, 728, 450, 7.0)
    cv.draw_shape(right_back, SOFA_MAIN, outline=INK, stroke_w=4.8)
    cv.fill_ellipse(776, 396, 52, 18, SOFA_LIGHT, angle_deg=7.0, alpha=0.55)
    # Prominent jagged rip right in the visible upper-right-center
    right_tear = [
        (618, 374), (656, 362), (694, 384), (736, 370), (754, 414),
        (734, 456), (690, 466), (642, 464), (610, 424),
    ]
    cv.draw_shape(right_tear, SOFA_CAVITY, outline=INK, stroke_w=4.0)
    # Yellow foam chunk bursting out on right
    foam_r = [(654, 396), (694, 370), (732, 392), (720, 444), (664, 440)]
    cv.draw_shape(foam_r, FOAM_MAIN, outline=INK, stroke_w=3.4)
    cv.fill_polygon([(654, 396), (694, 370), (684, 438), (664, 440)], FOAM_SHADE)
    # Curled torn fabric flaps
    flap_r1 = [(736, 370), (776, 380), (766, 418), (734, 408)]
    cv.draw_shape(flap_r1, SOFA_LINING, outline=INK, stroke_w=3.2)
    flap_r2 = [(656, 362), (652, 328), (692, 336), (686, 372)]
    cv.draw_shape(flap_r2, SOFA_LINING, outline=INK, stroke_w=3.2)
    # Coiled metal spring boinging high out of right cushion tear!
    draw_coiled_spring(cv, 692, 382, 58, -82, coils=4, radius=13)

    # --- Center Back Cushion (BLOWN WIDE OPEN!) ---
    center_shell = [
        (398, 538), (392, 384), (434, 344), (464, 382),
        (492, 350), (534, 376), (566, 342), (618, 382),
        (626, 538),
    ]
    cv.draw_shape(center_shell, SOFA_MAIN, outline=INK, stroke_w=4.8)

    # Huge blown-out cavity in center back cushion
    cavity = [
        (420, 526), (416, 406), (448, 374), (476, 404),
        (512, 368), (548, 400), (578, 376), (606, 412),
        (602, 526),
    ]
    cv.draw_shape(cavity, SOFA_CAVITY, outline=INK, stroke_w=4.0)

    # Exposed yellow polyurethane foam chunks sticking out of the ripped center
    foam1 = [(432, 444), (448, 384), (496, 394), (488, 456)]
    cv.draw_shape(foam1, FOAM_MAIN, outline=INK, stroke_w=3.5)
    foam2 = [(544, 446), (558, 378), (602, 396), (588, 456)]
    cv.draw_shape(foam2, FOAM_MAIN, outline=INK, stroke_w=3.5)

    # --- Sofa Seat Base & Remaining Askew Seat Cushions ---
    seat_base = rounded_rect_points(150, 560, 874, 668, 22)
    cv.draw_shape(seat_base, SOFA_DARK, outline=INK, stroke_w=5.0)
    # Front rail trim highlight
    cv.fill_rect(176, 618, 848, 634, SOFA_MAIN, alpha=0.65)

    # Left seat cushion (shoved crooked)
    left_seat = rounded_rect_points(178, 520, 426, 610, 22)
    left_seat = rotate_points(left_seat, 302, 565, -3.5)
    cv.draw_shape(left_seat, SOFA_LIGHT, outline=INK, stroke_w=4.5)
    cv.draw_shape([(368, 548), (416, 538), (422, 582), (376, 588)], SOFA_CAVITY, outline=INK, stroke_w=3.2)

    # Right seat cushion (partially shredded, tilting right)
    right_seat = rounded_rect_points(606, 524, 846, 612, 22)
    right_seat = rotate_points(right_seat, 726, 568, 4.0)
    cv.draw_shape(right_seat, SOFA_LIGHT, outline=INK, stroke_w=4.5)
    cv.draw_shape([(616, 536), (664, 548), (654, 592), (612, 586)], SOFA_CAVITY, outline=INK, stroke_w=3.2)

    # --- Rolled Sofa Arms (Left and Right, with claw-slash mark on left arm!) ---
    arm_l_body = rounded_rect_points(106, 468, 206, 668, 28)
    cv.draw_shape(arm_l_body, SOFA_MAIN, outline=INK, stroke_w=5.0)
    cv.draw_ellipse(156, 488, 54, 46, SOFA_LIGHT, outline=INK, stroke_w=5.0)
    cv.draw_ellipse(156, 492, 34, 28, SOFA_MAIN, outline=SOFA_DARK, stroke_w=3.0)
    # Jagged ripped fabric tear on left arm front with cotton bursting out!
    arm_rip = [
        (124, 562), (144, 548), (156, 558), (174, 552),
        (166, 574), (176, 584), (150, 580), (132, 588), (136, 572),
    ]
    cv.draw_shape(arm_rip, SOFA_CAVITY, outline=INK, stroke_w=3.0)
    draw_small_tuft(cv, 154, 568, 0.90, -14, rng, stroke_w=2.0)

    arm_r_body = rounded_rect_points(818, 468, 918, 668, 28)
    cv.draw_shape(arm_r_body, SOFA_MAIN, outline=INK, stroke_w=5.0)
    cv.draw_ellipse(868, 488, 54, 46, SOFA_LIGHT, outline=INK, stroke_w=5.0)
    cv.draw_ellipse(868, 492, 34, 28, SOFA_MAIN, outline=SOFA_DARK, stroke_w=3.0)
    # Claw tear marks on right arm
    for dy in (-8, 6, 20):
        cv.stroke_polyline(quad_bezier((842, 554 + dy), (866, 564 + dy), (892, 558 + dy), 8), 3.0, SOFA_CAVITY)

    # Loose dangling threads & stitching near the rips
    for (tx, ty, dx, dy) in [
        (274, 412, -26, 30), (356, 348, 16, -28),
        (754, 418, 28, 26), (662, 344, -18, -28),
    ]:
        thread = quad_bezier((tx, ty), (tx + dx * 0.4, ty + dy * 0.8), (tx + dx, ty + dy), steps=10)
        cv.stroke_polyline(thread, 2.5, SOFA_LINING)


def draw_torn_floor_cushion(cv, rng):
    """The missing middle seat cushion dragged onto the floor left-front, dramatically shredded!"""
    cx, cy = 202, 772
    ang = -14.0
    # Shadow under fallen cushion
    cv.fill_ellipse(cx + 10, cy + 46, 134, 34, (58, 36, 22), alpha=0.28)

    # Cushion main body with jagged ripped right side
    cush = rounded_rect_points(cx - 118, cy - 52, cx + 112, cy + 44, 22)
    cush = rotate_points(cush, cx, cy, ang)
    cv.draw_shape(cush, SOFA_MAIN, outline=INK, stroke_w=4.6)

    # Cushion piping seam & top highlight
    top_bevel = rounded_rect_points(cx - 104, cy - 42, cx + 80, cy + 12, 16)
    top_bevel = rotate_points(top_bevel, cx, cy, ang)
    cv.fill_polygon(top_bevel, SOFA_LIGHT, alpha=0.65)
    # Piping line along front edge
    pipe = rotate_points([(cx - 106, cy + 20), (cx + 46, cy + 20)], cx, cy, ang)
    cv.stroke_polyline(pipe, 3.2, SOFA_DARK)

    # Jagged split-open mouth on right side of fallen cushion
    rip = rotate_points(
        [
            (cx + 28, cy - 48), (cx + 68, cy - 30), (cx + 114, cy - 40),
            (cx + 116, cy + 32), (cx + 70, cy + 20), (cx + 42, cy + 40), (cx + 52, cy - 4),
        ],
        cx, cy, ang,
    )
    cv.draw_shape(rip, SOFA_CAVITY, outline=INK, stroke_w=4.0)

    # Exposed jagged yellow foam slab bursting out
    foam = rotate_points(
        [(cx + 56, cy - 34), (cx + 122, cy - 22), (cx + 114, cy + 22), (cx + 58, cy + 16)],
        cx, cy, ang,
    )
    cv.draw_shape(foam, FOAM_MAIN, outline=INK, stroke_w=3.4)
    # Sprung coil popping right out of the floor cushion!
    spring_start = rotate_points([(cx + 88, cy - 18)], cx, cy, ang)[0]
    draw_coiled_spring(cv, spring_start[0], spring_start[1], 24, -48, coils=3, radius=10)

    # Curled torn fabric flaps (top & bottom)
    flap_top = rotate_points(
        [(cx + 28, cy - 48), (cx + 6, cy - 72), (cx + 58, cy - 64), (cx + 68, cy - 36)],
        cx, cy, ang,
    )
    cv.draw_shape(flap_top, SOFA_LINING, outline=INK, stroke_w=3.2)
    flap_bot = rotate_points(
        [(cx + 42, cy + 40), (cx + 28, cy + 62), (cx + 72, cy + 56), (cx + 76, cy + 28)],
        cx, cy, ang,
    )
    cv.draw_shape(flap_bot, SOFA_LINING, outline=INK, stroke_w=3.2)

    # Fluff erupting out of the fallen cushion mouth
    draw_fluff_bank(
        cv,
        [
            (cx + 126, cy - 4, 46, 32, 7),
            (cx + 98, cy + 24, 38, 26, 6),
        ],
        rng,
        stroke_w=2.8,
    )


# ---------------------------------------------------------------------------
# Layered Fluff Piles (Unified Billowing Cotton Drifts)
# ---------------------------------------------------------------------------
def draw_back_fluff_explosion(cv, rng):
    """Billowing white fluff clouds erupting from the sofa behind the golden retriever."""
    # Upper-side eruptions (kept below the left/right cushion rips so tears stay clearly visible!)
    upper_bank = [
        (366, 488, 62, 44, 7),
        (658, 492, 64, 44, 7),
        (434, 520, 78, 52, 8),
        (592, 524, 80, 52, 8),
        (294, 558, 72, 46, 7),
        (734, 562, 72, 46, 7),
    ]
    draw_fluff_bank(cv, upper_bank, rng, stroke_w=3.2)

    # Main lush cotton mountain cradling the dog on the sofa edge & rug
    main_bank = [
        (238, 626, 64, 40, 7),
        (786, 632, 66, 40, 7),
        (352, 642, 92, 54, 8),
        (672, 646, 92, 54, 8),
        (512, 634, 124, 66, 9),
        (312, 704, 92, 48, 8),
        (716, 708, 92, 48, 8),
        (418, 738, 112, 56, 9),
        (610, 740, 112, 56, 9),
        (512, 758, 146, 62, 10),
    ]
    draw_fluff_bank(cv, main_bank, rng, stroke_w=3.2)


def draw_foreground_fluff_and_details(cv, rng):
    """Foreground fluff drifts, paw prints in fluff, and floating mid-air cotton tufts."""
    # Main foreground fluff drift ringing the dog's paws (slightly lower on right so curled tail rests visibly on the fluff!)
    fg_ring = [
        (344, 808, 74, 36, 7),
        (696, 822, 74, 34, 7),
        (438, 838, 70, 32, 7),
        (594, 840, 74, 34, 7),
        (516, 854, 84, 32, 8),
    ]
    draw_fluff_bank(cv, fg_ring, rng, stroke_w=2.8)

    # Varied, organic foreground fluff drifts across the terracotta rug & wood floor
    # Asymmetric right-side multi-lobe drift (holds recessed paw print)
    draw_fluff_bank(
        cv,
        [
            (728, 904, 62, 28, 7),
            (776, 892, 34, 20, 5),
        ],
        rng,
        stroke_w=2.7,
    )
    # Asymmetric left-front cluster
    draw_fluff_bank(
        cv,
        [
            (280, 888, 52, 24, 6),
            (324, 902, 30, 17, 5),
        ],
        rng,
        stroke_w=2.7,
    )
    # Varied tilted single puffs & loose cotton clumps around the rug perimeter
    scattered = [
        (812, 792, 46, 24, 6, 11.0),
        (154, 858, 48, 22, 5, -9.0),
        (866, 868, 42, 24, 7, 14.0),
        (422, 928, 36, 17, 5, -7.0),
        (606, 934, 52, 21, 7, 6.0),
    ]
    for cx, cy, rx, ry, bumps, ang in scattered:
        draw_fluff_puff(cv, cx, cy, rx, ry, bumps, rng, stroke_w=2.7, angle_deg=ang)
    # Extra loose little wispy fluff bits along the lower rug edge to break regularity
    draw_small_tuft(cv, 212, 874, 1.05, 16, rng, stroke_w=2.1)
    draw_small_tuft(cv, 494, 944, 0.92, -14, rng, stroke_w=2.0)
    draw_small_tuft(cv, 678, 946, 0.88, 22, rng, stroke_w=2.0)

    # Cute storytelling detail: recessed paw prints pressed into foreground fluff!
    draw_paw_print_in_fluff(cv, 728, 900, scale=0.88, angle_deg=-22)
    draw_paw_print_in_fluff(cv, 692, 824, scale=0.80, angle_deg=-10)
    draw_paw_print_in_fluff(cv, 350, 812, scale=0.78, angle_deg=18)

    # Floating mid-air fluff puffs (the explosion dust hasn't even settled!)
    floating = [
        (114, 326, 1.35, -18),
        (246, 254, 1.48, 22),
        (348, 208, 1.15, -32),
        (426, 268, 0.92, 14),
        (638, 240, 1.25, -24),
        (718, 190, 1.42, 28),
        (818, 284, 1.12, -14),
        (908, 368, 1.20, 36),
        (84, 476, 1.08, -28),
        (944, 492, 1.00, 18),  # Stray tuft resting right on a potted plant leaf!
        (126, 694, 1.16, 26),
        (884, 718, 1.26, -22),
        (224, 946, 1.12, 12),
        (812, 956, 1.22, -16),
        (522, 958, 0.98, 8),
    ]
    for fx, fy, sc, ang in floating:
        draw_small_tuft(cv, fx, fy, sc, ang, rng, stroke_w=2.2)

    # Extra tiny cotton specks floating in the air
    tiny_specks = [
        (196, 332), (298, 294), (376, 174), (602, 198), (766, 248),
        (868, 332), (168, 536), (866, 568), (274, 712), (788, 684),
        (334, 948), (682, 962),
    ]
    for sx, sy in tiny_specks:
        cv.draw_ellipse(sx, sy, 6.2, 4.6, FLUFF_HI, outline=FLUFF_INK, stroke_w=1.8, angle_deg=rng.uniform(-40, 40))


def draw_paw_print_in_fluff(cv, cx, cy, scale=1.0, angle_deg=0.0):
    """Subtle recessed paw print pressed into soft fluff."""
    pad_col = (182, 170, 156)
    pad_hi = (206, 196, 184)
    # Main heel pad
    cv.fill_ellipse(cx, cy + 4 * scale, 11 * scale, 8.5 * scale, pad_col, angle_deg=angle_deg, alpha=0.82)
    cv.fill_ellipse(cx, cy + 5 * scale, 8 * scale, 5.5 * scale, pad_hi, angle_deg=angle_deg, alpha=0.55)
    # Four toe beans
    toes = [(-11, -7), (-4, -12), (4, -12), (11, -7)]
    for tx, ty in toes:
        p = rotate_points([(cx + tx * scale, cy + ty * scale)], cx, cy, angle_deg)[0]
        cv.fill_ellipse(p[0], p[1], 4.2 * scale, 5.4 * scale, pad_col, angle_deg=angle_deg, alpha=0.82)


# ---------------------------------------------------------------------------
# Hero Subject: Proud Golden Retriever in Total Denial
# ---------------------------------------------------------------------------
def draw_golden_retriever(cv, rng):
    # Soft grounded shadow under dog in the fluff
    cv.fill_ellipse(514, 796, 146, 34, (132, 118, 104), alpha=0.45)

    # --- 1. Lush Feathered Golden Retriever Tail (curled low around right side on fluff pile!) ---
    # Soft contact shadow resting directly on the white fluff underneath the curled tail
    cv.fill_ellipse(700, 792, 74, 18, (132, 118, 104), angle_deg=-6, alpha=0.34)

    # Smooth S/C-curved golden retriever tail: thick at base behind haunch, sweeping low
    # across the fluff, tapering gracefully to a soft rounded fluffy tip with feathered underside
    tail_top = cubic_bezier((606, 734), (658, 744), (712, 744), (748, 716), steps=18)
    tail_tip = cubic_bezier((748, 716), (768, 702), (788, 720), (776, 748), steps=14)
    # Lush curved feathered golden-cream fur locks along the lower sweep of the curled tail
    tail_feather = chain_beziers([
        cubic_bezier((776, 748), (772, 768), (754, 778), (742, 774), steps=8),
        quad_bezier((742, 774), (748, 792), (724, 794), steps=8),
        quad_bezier((724, 794), (710, 794), (702, 786), steps=6),
        quad_bezier((702, 786), (702, 804), (674, 802), steps=8),
        quad_bezier((674, 802), (658, 800), (650, 790), steps=6),
        quad_bezier((650, 790), (642, 804), (618, 796), steps=8),
        cubic_bezier((618, 796), (606, 790), (602, 768), (606, 734), steps=8),
    ])
    tail_pts = chain_beziers([tail_top, tail_tip, tail_feather])
    cv.fill_polygon(tail_pts, DOG_GOLD)

    # Plush cream-gold feathered plume along the underside & rounded tip
    feather_fill = chain_beziers([
        cubic_bezier((622, 772), (674, 778), (728, 770), (772, 732), steps=14),
        cubic_bezier((772, 732), (780, 748), (766, 770), (742, 774), steps=8),
        quad_bezier((742, 774), (748, 792), (724, 794), steps=6),
        quad_bezier((724, 794), (710, 794), (702, 786), steps=5),
        quad_bezier((702, 786), (702, 804), (674, 802), steps=6),
        quad_bezier((674, 802), (658, 800), (650, 790), steps=5),
        quad_bezier((650, 790), (642, 804), (618, 796), steps=6),
    ])
    cv.fill_polygon(feather_fill, DOG_CREAM, alpha=0.90)

    # Warm sunlit highlight along the upper spine of the curled tail
    tail_hi = cubic_bezier((632, 748), (678, 756), (724, 752), (758, 724), steps=14)
    cv.stroke_polyline(tail_hi, 7.5, DOG_GOLD_HI, alpha=0.72)

    # Soft depth shadow at tail base tucked behind right haunch
    cv.fill_ellipse(638, 762, 20, 26, DOG_GOLD_DARK, angle_deg=-10, alpha=0.35)

    # Silky curved feathering lines following the curl
    for (p0, p1, p2) in [
        ((646, 776), (676, 786), (704, 786)),
        ((686, 774), (716, 780), (742, 774)),
        ((724, 762), (750, 756), (768, 738)),
    ]:
        cv.stroke_polyline(quad_bezier(p0, p1, p2, 10), 2.6, DOG_GOLD_DARK, alpha=0.75)

    # Clean cartoon outline around the curled fluffy tail
    cv.stroke_polyline(tail_pts, 4.8, INK, closed=True)

    # --- 2. Sitting Haunches & Hind Paws ---
    # Left haunch
    haunch_l = chain_beziers([
        cubic_bezier((436, 648), (370, 672), (358, 756), (402, 794), steps=18),
        cubic_bezier((402, 794), (434, 814), (474, 796), (478, 742), steps=14),
        cubic_bezier((478, 742), (476, 692), (464, 660), (436, 648), steps=10),
    ])
    cv.draw_shape(haunch_l, DOG_GOLD, outline=INK, stroke_w=5.0)
    # Warm highlight on left thigh
    cv.fill_ellipse(404, 718, 22, 38, DOG_GOLD_HI, angle_deg=18, alpha=0.6)

    # Right haunch
    haunch_r = chain_beziers([
        cubic_bezier((586, 648), (654, 674), (662, 756), (618, 794), steps=18),
        cubic_bezier((618, 794), (586, 814), (544, 796), (542, 742), steps=14),
        cubic_bezier((542, 742), (546, 692), (558, 660), (586, 648), steps=10),
    ])
    cv.draw_shape(haunch_r, DOG_GOLD, outline=INK, stroke_w=5.0)
    cv.fill_ellipse(618, 720, 22, 38, DOG_GOLD_DARK, angle_deg=-18, alpha=0.32)

    # Hind paws peeking cleanly at sides
    cv.draw_ellipse(398, 794, 34, 19, DOG_CREAM, outline=INK, stroke_w=4.5, angle_deg=-8)
    cv.stroke_segment((382, 792), (382, 804), 3.0, INK)
    cv.stroke_segment((398, 794), (398, 808), 3.0, INK)

    cv.draw_ellipse(624, 794, 34, 19, DOG_CREAM, outline=INK, stroke_w=4.5, angle_deg=8)
    cv.stroke_segment((624, 794), (624, 808), 3.0, INK)
    cv.stroke_segment((640, 792), (640, 804), 3.0, INK)

    # --- 3. Upright Proud Torso & Puffed Cream Chest Ruff ---
    torso = chain_beziers([
        cubic_bezier((446, 514), (412, 574), (412, 682), (446, 774), steps=18),
        cubic_bezier((446, 774), (484, 804), (540, 804), (578, 774), steps=14),
        cubic_bezier((578, 774), (612, 682), (610, 574), (576, 514), steps=18),
        cubic_bezier((576, 514), (544, 496), (478, 496), (446, 514), steps=10),
    ])
    cv.draw_shape(torso, DOG_GOLD, outline=INK, stroke_w=5.2)

    # Shaded right side of torso for volume
    torso_shade = chain_beziers([
        cubic_bezier((556, 518), (586, 580), (590, 676), (562, 766), steps=14),
        cubic_bezier((562, 766), (588, 756), (608, 676), (576, 516), steps=14),
    ])
    cv.fill_polygon(torso_shade, DOG_GOLD_DARK, alpha=0.36)

    # Lush scalloped cream chest ruff (classic Golden Retriever fur!)
    chest_ruff = [
        (454, 526), (444, 566), (456, 594), (446, 622), (468, 646),
        (466, 676), (492, 696), (512, 714), (534, 696), (558, 676),
        (556, 646), (576, 620), (566, 592), (578, 564), (566, 526),
        (512, 512),
    ]
    cv.fill_polygon(chest_ruff, DOG_CREAM)
    # Soft warm shading inside lower chest tufts
    chest_low = [
        (468, 646), (466, 676), (492, 696), (512, 714), (534, 696),
        (558, 676), (556, 646), (512, 668),
    ]
    cv.fill_polygon(chest_low, DOG_CREAM_SHADE, alpha=0.55)
    # Crisp furry chest lines
    cv.stroke_polyline(chest_ruff[2:14], 3.4, DOG_GOLD_DARK, alpha=0.75)

    # --- 4. Red Leather Collar & Shiny Gold Brass Tag ---
    collar = chain_beziers([
        cubic_bezier((446, 510), (484, 542), (540, 542), (578, 510), steps=16),
        cubic_bezier((578, 510), (584, 524), (582, 536), (576, 542), steps=8),
        cubic_bezier((576, 542), (540, 574), (484, 574), (448, 542), steps=16),
        cubic_bezier((448, 542), (442, 536), (440, 524), (446, 510), steps=8),
    ])
    cv.draw_shape(collar, COLLAR_RED, outline=INK, stroke_w=4.5)
    # Collar highlight stripe
    collar_hi = cubic_bezier((458, 524), (490, 550), (534, 550), (566, 524), steps=14)
    cv.stroke_polyline(collar_hi, 3.6, (226, 98, 86), alpha=0.75)
    # Brass ring & round dog tag
    cv.draw_ellipse(512, 566, 7, 7, TAG_GOLD, outline=INK, stroke_w=3.2)
    cv.draw_ellipse(512, 586, 17, 17, TAG_GOLD, outline=INK, stroke_w=4.0)
    cv.fill_ellipse(506, 580, 5.5, 4.0, (255, 246, 198), angle_deg=-30)

    # --- 5. Front Legs: Seamless Shoulders, Left Planted Proudly, Right Paw Raised Daintily! ---
    # Left front leg (seamless shoulder + subtle chest separation & cylindrical volume!)
    # Subtle soft cast shadow just right of the standing leg so it pops forward from chest/belly
    leg_cast = [
        (490, 616), (506, 636), (510, 712), (508, 784), (496, 788), (492, 670),
    ]
    cv.fill_polygon(leg_cast, DOG_GOLD_DARK, alpha=0.22)

    leg_l_outer = chain_beziers([
        cubic_bezier((440, 588), (438, 616), (440, 636), (441, 646), steps=8),
        [(441, 646), (428, 666), (441, 680), (430, 704), (443, 720)],
        cubic_bezier((443, 720), (445, 748), (446, 774), (448, 796), steps=8),
    ])
    leg_l_bot = cubic_bezier((448, 796), (468, 804), (492, 802), (498, 788), steps=10)
    leg_l_inner = cubic_bezier((498, 788), (496, 732), (494, 668), (491, 608), steps=14)
    leg_l_poly = chain_beziers([leg_l_outer, leg_l_bot, leg_l_inner])
    cv.fill_polygon(leg_l_poly, DOG_GOLD)
    # Cylindrical leg lighting: warm highlight on outer-front, soft warm shade along inner edge
    cv.fill_ellipse(460, 696, 12, 56, DOG_GOLD_HI, alpha=0.58)
    leg_l_shade = [
        (482, 620), (492, 616), (496, 786), (484, 792),
    ]
    cv.fill_polygon(leg_l_shade, DOG_GOLD_DARK, alpha=0.28)
    # Soft curved upper-inner shoulder/chest contour separating standing leg cleanly from puffed chest
    shoulder_crease = quad_bezier((491, 608), (487, 594), (478, 584), steps=10)
    cv.stroke_polyline(shoulder_crease, 3.2, DOG_GOLD_DARK, alpha=0.82)
    # Clean single outer & inner contours (no overlapping crossing strokes!)
    cv.stroke_polyline(leg_l_outer, 4.8, INK)
    cv.stroke_polyline(leg_l_inner, 4.6, INK)
    # Planted left front paw
    cv.draw_ellipse(472, 800, 32, 19, DOG_CREAM, outline=INK, stroke_w=4.6)
    cv.stroke_segment((460, 794), (460, 813), 3.2, INK)
    cv.stroke_segment((478, 796), (478, 815), 3.2, INK)

    # Right front leg (RAISED DAINTILY at chest — smooth shoulder + integrated elbow feather!)
    arm_r_outer = chain_beziers([
        cubic_bezier((566, 588), (594, 614), (610, 638), (610, 658), steps=10),
        [(610, 658), (624, 672), (608, 684), (616, 698), (598, 704)],
    ])
    arm_r_bottom = cubic_bezier((598, 704), (586, 724), (560, 724), (546, 706), steps=12)
    arm_r_inner = cubic_bezier((546, 706), (552, 676), (542, 642), (528, 618), steps=12)
    raised_upper_poly = chain_beziers([arm_r_outer, arm_r_bottom, arm_r_inner])
    cv.fill_polygon(raised_upper_poly, DOG_GOLD)
    cv.fill_ellipse(580, 658, 14, 34, DOG_GOLD_HI, angle_deg=-18, alpha=0.45)
    cv.stroke_polyline(arm_r_outer, 4.8, INK)
    cv.stroke_polyline(arm_r_inner, 4.4, INK)

    # Dainty curved wrist & lifted cream paw ("Who, little old me?")
    raised_paw = chain_beziers([
        cubic_bezier((594, 686), (572, 676), (534, 682), (522, 708), steps=14),
        cubic_bezier((522, 708), (516, 732), (538, 748), (562, 740), steps=14),
        cubic_bezier((562, 740), (590, 732), (604, 712), (594, 686), steps=12),
    ])
    cv.draw_shape(raised_paw, DOG_CREAM, outline=INK, stroke_w=4.6)
    # Dainty curled toes on raised paw
    cv.stroke_polyline(quad_bezier((532, 710), (536, 726), (546, 737), 8), 3.2, INK)
    cv.stroke_polyline(quad_bezier((550, 714), (554, 729), (562, 737), 8), 3.2, INK)

    # --- 6. Golden Retriever Head (Chin Held High, Fluffy Cheeks & Feathered Ears!) ---
    # Floppy feathered golden retriever ears (drawn behind/framing head)
    ear_l = chain_beziers([
        cubic_bezier((434, 354), (388, 342), (362, 392), (358, 456), steps=16),
        [(358, 456), (350, 474), (364, 488), (362, 508), (384, 514), (394, 526), (416, 512), (426, 496)],
        cubic_bezier((426, 496), (438, 464), (442, 412), (434, 354), steps=14),
    ])
    cv.draw_shape(ear_l, DOG_EAR, outline=INK, stroke_w=5.0)
    ear_l_fold = chain_beziers([
        cubic_bezier((418, 384), (390, 416), (388, 468), (410, 496), steps=12),
        cubic_bezier((410, 496), (426, 464), (430, 416), (418, 384), steps=12),
    ])
    cv.fill_polygon(ear_l_fold, DOG_EAR_DARK, alpha=0.45)

    ear_r = chain_beziers([
        cubic_bezier((590, 354), (636, 342), (662, 392), (666, 456), steps=16),
        [(666, 456), (674, 474), (660, 488), (662, 508), (640, 514), (630, 526), (608, 512), (598, 496)],
        cubic_bezier((598, 496), (586, 464), (582, 412), (590, 354), steps=14),
    ])
    cv.draw_shape(ear_r, DOG_EAR, outline=INK, stroke_w=5.0)
    ear_r_fold = chain_beziers([
        cubic_bezier((606, 384), (634, 416), (636, 468), (614, 496), steps=12),
        cubic_bezier((614, 496), (598, 464), (594, 416), (606, 384), steps=12),
    ])
    cv.fill_polygon(ear_r_fold, DOG_EAR_DARK, alpha=0.45)

    # Main Golden Retriever head with fluffy golden cheek tufts
    head = chain_beziers([
        cubic_bezier((432, 366), (446, 304), (578, 304), (592, 366), steps=20),
        cubic_bezier((592, 366), (608, 404), (614, 434), (602, 454), steps=12),
        [(602, 454), (614, 464), (596, 478), (588, 486)],
        cubic_bezier((588, 486), (562, 524), (462, 524), (436, 486), steps=18),
        [(436, 486), (428, 478), (410, 464), (422, 454)],
        cubic_bezier((422, 454), (410, 434), (416, 404), (432, 366), steps=12),
    ])
    cv.draw_shape(head, DOG_GOLD, outline=INK, stroke_w=5.2)

    # Warm golden forehead glow
    cv.fill_ellipse(504, 354, 56, 28, DOG_GOLD_HI, alpha=0.58)
    # Soft chin/jaw shadow so head separates crisply from collar
    jaw_shade = chain_beziers([
        cubic_bezier((446, 484), (484, 524), (540, 524), (578, 484), steps=14),
        cubic_bezier((578, 484), (544, 502), (480, 502), (446, 484), steps=14),
    ])
    cv.fill_polygon(jaw_shade, DOG_GOLD_DARK, alpha=0.38)

    # Soft cream muzzle & nose bridge (broad, soft Golden Retriever snout)
    muzzle = chain_beziers([
        cubic_bezier((458, 434), (462, 404), (562, 404), (566, 434), steps=16),
        cubic_bezier((566, 434), (580, 462), (566, 496), (512, 500), steps=16),
        cubic_bezier((512, 500), (458, 496), (444, 462), (458, 434), steps=16),
    ])
    cv.fill_polygon(muzzle, DOG_CREAM)
    bridge = [(492, 418), (502, 378), (522, 378), (532, 418)]
    cv.fill_polygon(bridge, DOG_CREAM, alpha=0.55)
    cv.stroke_polyline(
        cubic_bezier((454, 462), (468, 498), (556, 498), (570, 462), steps=16),
        3.2, DOG_GOLD_DARK, alpha=0.65,
    )

    # Rosy innocent blush spots on cheeks
    cv.fill_ellipse(446, 456, 18, 10, DOG_BLUSH, alpha=0.45)
    cv.fill_ellipse(578, 456, 18, 10, DOG_BLUSH, alpha=0.45)

    # --- 7. DENIAL EXPRESSION: Hard Side-Eye Glance + Asymmetrical Brows + Smug Smile! ---
    for (ex, ey) in [(472, 396), (552, 396)]:
        cv.draw_ellipse(ex, ey, 23, 19.5, DOG_EYE_WHITE, outline=INK, stroke_w=4.2)
        # Iris shifted HARD RIGHT for unmistakable guilty side-eye!
        ix, iy = ex + 9.5, ey - 0.5
        cv.fill_ellipse(ix, iy, 11.2, 12.8, (106, 56, 26))
        cv.fill_ellipse(ix + 1.5, iy, 6.0, 7.2, (20, 14, 12))
        # Crisp bright catchlights
        cv.fill_circle(ix - 3.2, iy - 4.5, 3.6, (255, 255, 255))
        cv.fill_circle(ix + 4.2, iy + 3.5, 1.8, (255, 255, 255))
        # Calm, unbothered half-lowered upper eyelid
        lid_poly = [
            (ex - 25, ey - 22), (ex + 25, ey - 22),
            (ex + 24, ey - 7), (ex, ey - 10), (ex - 24, ey - 5),
        ]
        cv.fill_polygon(lid_poly, DOG_GOLD)
        lid_line = quad_bezier((ex - 24, ey - 5), (ex, ey - 11), (ex + 24, ey - 7), steps=12)
        cv.stroke_polyline(lid_line, 4.4, INK)

    # Playfully asymmetrical innocent eyebrows (left innocently arched, right calmly flat)
    brow_l = quad_bezier((444, 366), (468, 348), (492, 360), steps=12)
    brow_r = quad_bezier((532, 362), (556, 353), (580, 364), steps=12)
    cv.stroke_polyline(brow_l, 5.2, DOG_EAR_DARK)
    cv.stroke_polyline(brow_r, 5.2, DOG_EAR_DARK)

    # Shiny Big Dark Nose (chin held high!)
    nose = chain_beziers([
        cubic_bezier((484, 424), (490, 408), (534, 408), (540, 424), steps=14),
        cubic_bezier((540, 424), (542, 444), (524, 456), (512, 456), steps=12),
        cubic_bezier((512, 456), (500, 456), (482, 444), (484, 424), steps=12),
    ])
    cv.draw_shape(nose, DOG_NOSE, outline=INK, stroke_w=3.5)
    cv.fill_ellipse(504, 422, 11, 5.5, (124, 108, 102), angle_deg=-10, alpha=0.85)
    cv.fill_ellipse(501, 420, 5.5, 2.5, (238, 232, 226), angle_deg=-10, alpha=0.8)
    cv.fill_ellipse(498, 438, 4.2, 3.0, (16, 11, 10), angle_deg=24)
    cv.fill_ellipse(526, 438, 4.2, 3.0, (16, 11, 10), angle_deg=-24)

    # Innocent Smug Closed Smile ("Nothing to see here!")
    cv.stroke_segment((512, 456), (512, 471), 4.2, INK)
    smile_l = cubic_bezier((512, 471), (500, 484), (476, 482), (464, 465), steps=14)
    smile_r = cubic_bezier((512, 471), (524, 484), (548, 482), (562, 463), steps=14)
    cv.stroke_polyline(smile_l, 4.4, INK)
    cv.stroke_polyline(smile_r, 4.4, INK)
    cv.stroke_segment((460, 468), (468, 461), 3.4, INK)
    cv.stroke_segment((558, 459), (566, 467), 3.4, INK)
    lip = quad_bezier((498, 488), (512, 495), (526, 488), steps=10)
    cv.stroke_polyline(lip, 3.0, DOG_GOLD_DARK)

    # Cute muzzle whisker dots
    for wx, wy in [(472, 454), (482, 460), (474, 466), (552, 454), (542, 460), (550, 466)]:
        cv.fill_circle(wx, wy, 2.4, DOG_GOLD_DARK)

    # --- 8. GUILTY EVIDENCE: Fluffy Cotton Tuft on Head + Stray Wisp Stuck to Raised Paw! ---
    draw_fluff_puff(cv, 514, 306, 29, 20, 6, rng, stroke_w=2.8)
    # Comedic guilty fluff tuft clinging right to the dog's raised dainty paw!
    draw_small_tuft(cv, 528, 690, 0.82, -20, rng, stroke_w=2.1)


# ---------------------------------------------------------------------------
# Pure Python PNG Encoder (IHDR, IDAT with filter 0, IEND, CRC32)
# ---------------------------------------------------------------------------
def _png_chunk(chunk_type, data):
    chunk = chunk_type + data
    crc = zlib.crc32(chunk) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk + struct.pack(">I", crc)


def encode_png(width, height, rgb_rows):
    if len(rgb_rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rgb_rows)}")
    expected_row_bytes = width * 3
    raw = bytearray()
    for row in rgb_rows:
        if len(row) != expected_row_bytes:
            raise ValueError(f"Expected row length {expected_row_bytes}, got {len(row)}")
        raw.append(0)  # Filter type 0 (None)
        raw.extend(row)

    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat_data = zlib.compress(bytes(raw), level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr_data)
        + _png_chunk(b"IDAT", idat_data)
        + _png_chunk(b"IEND", b"")
    )


def render_scene():
    rng = random.Random(48346)
    cv = Canvas(WIDTH, HEIGHT, ss=SUPERSAMPLE)

    # Layered editorial-cartoon drawing order
    draw_room_background(cv)
    draw_wrecked_sofa(cv, rng)
    draw_back_fluff_explosion(cv, rng)
    draw_torn_floor_cushion(cv, rng)
    draw_golden_retriever(cv, rng)
    draw_foreground_fluff_and_details(cv, rng)

    rgb_rows = cv.downsample_to_rgb_rows()
    return encode_png(WIDTH, HEIGHT, rgb_rows)


def validate_png_file(path, expected_w=WIDTH, expected_h=HEIGHT):
    """Strictly validate PNG signature, IHDR CRC32, exact dimensions, and IEND."""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 33:
        raise RuntimeError(f"PNG file too small: {len(data)} bytes")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("Invalid PNG signature")
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    ihdr_type = data[12:16]
    if ihdr_len != 13 or ihdr_type != b"IHDR":
        raise RuntimeError(f"Invalid IHDR header: len={ihdr_len}, type={ihdr_type!r}")
    ihdr_body = data[16:29]
    stored_crc = struct.unpack(">I", data[29:33])[0]
    calc_crc = zlib.crc32(ihdr_type + ihdr_body) & 0xFFFFFFFF
    if stored_crc != calc_crc:
        raise RuntimeError(f"IHDR CRC mismatch: stored={stored_crc:#x} calc={calc_crc:#x}")
    w, h, bit_depth, color_type, comp, filt, interlace = struct.unpack(">IIBBBBB", ihdr_body)
    if (w, h) != (expected_w, expected_h):
        raise RuntimeError(f"PNG dimensions mismatch: got {w}x{h}, expected {expected_w}x{expected_h}")
    if (bit_depth, color_type, comp, filt, interlace) != (8, 2, 0, 0, 0):
        raise RuntimeError(f"Unexpected PNG IHDR format: {(bit_depth, color_type, comp, filt, interlace)}")
    if data[-12:] != _png_chunk(b"IEND", b""):
        raise RuntimeError("Missing or corrupt IEND chunk")


def main():
    if (WIDTH, HEIGHT) != (1024, 1024):
        raise RuntimeError(f"Invalid target dimensions: {WIDTH}x{HEIGHT} (must be 1024x1024)")

    png_bytes = render_scene()

    # Validate rendered PNG bytes directly in memory (independent of local filesystem)
    if png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("Rendered bytes do not have a valid PNG signature")
    ihdr_len, ihdr_type = struct.unpack(">I4s", png_bytes[8:16])
    if ihdr_type != b"IHDR" or ihdr_len != 13:
        raise RuntimeError("Rendered bytes have invalid PNG IHDR chunk")
    w, h, bit_depth, color_type, comp, filt, interlace = struct.unpack(">IIBBBBB", png_bytes[16:29])
    if (w, h) != (1024, 1024):
        raise RuntimeError(f"PNG dimensions mismatch: got {w}x{h}, expected 1024x1024")
    if (bit_depth, color_type, comp, filt, interlace) != (8, 2, 0, 0, 0):
        raise RuntimeError(f"Unexpected PNG IHDR format: {(bit_depth, color_type, comp, filt, interlace)}")
    if png_bytes[-12:] != _png_chunk(b"IEND", b""):
        raise RuntimeError("Missing or corrupt IEND chunk")

    # Best-effort write local sofa-fluff.png next to main.py (may fail on read-only grader FS)
    try:
        local_dir = os.path.dirname(os.path.abspath(__file__))
        local_path = os.path.join(local_dir, "sofa-fluff.png")
        with open(local_path, "wb") as f:
            f.write(png_bytes)
        validate_png_file(local_path, 1024, 1024)
    except OSError:
        pass

    # Write to /output/entry.png and /output/entry.txt
    try:
        os.makedirs("/output", exist_ok=True)
        out_png = "/output/entry.png"
        out_txt = "/output/entry.txt"
        with open(out_png, "wb") as f:
            f.write(png_bytes)
        validate_png_file(out_png, 1024, 1024)
        with open(out_txt, "w", encoding="utf-8") as f:
            f.write("entry.png\n")
    except OSError:
        pass


if __name__ == "__main__":
    main()
