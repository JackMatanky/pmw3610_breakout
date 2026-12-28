"""Round the corners of a closed polyline: rounded(pts, r) -> pts.

Points are (x, y) tuples in one unit; r uses the same unit. Convex corners
get a centre inside the material; reflex (notch) corners get a centre in the
void, so both cut material instead of adding it. Corners that cannot fit r
use a smaller effective radius. Skip indices stay sharp.
"""

import math


def _signed_area(pts):
    return 0.5 * sum(
        pts[i][0] * pts[(i + 1) % len(pts)][1]
        - pts[(i + 1) % len(pts)][0] * pts[i][1]
        for i in range(len(pts))
    )


def rounded(pts, r, skip=()):
    ccw = _signed_area(pts) > 0

    def inward(u):
        return (-u[1], u[0]) if ccw else (u[1], -u[0])

    n = len(pts)
    out = []
    for i in range(n):
        p0 = pts[(i - 1) % n]
        pi = pts[i]
        p1 = pts[(i + 1) % n]
        if i in skip or pi == p0 or pi == p1:
            out.append(pi)
            continue
        v1 = (pi[0] - p0[0], pi[1] - p0[1])
        v2 = (p1[0] - pi[0], p1[1] - pi[1])
        l1 = math.hypot(*v1)
        l2 = math.hypot(*v2)
        if l1 == 0 or l2 == 0:
            out.append(pi)
            continue
        u1 = (v1[0] / l1, v1[1] / l1)
        u2 = (v2[0] / l2, v2[1] / l2)
        n1, n2 = inward(u1), inward(u2)
        cross = u1[0] * u2[1] - u1[1] * u2[0]
        convex = (cross > 0) == ccw
        sign = (
            1.0 if convex else -1.0
        )  # centre side: material for convex, void for reflex
        # offset lines: P1 + s*u1 == P2 + w*u2, P_i = pi + n_i*sign*r
        det = u1[0] * (-u2[1]) - (-u2[0]) * u1[1]
        if abs(det) < 1e-9:
            out.append(pi)
            continue
        reff = r
        c = pi
        for _ in range(8):
            d = ((n2[0] - n1[0]) * sign * reff, (n2[1] - n1[1]) * sign * reff)
            s = (d[0] * (-u2[1]) - (-u2[0]) * d[1]) / det
            c = (
                pi[0] + n1[0] * sign * reff + u1[0] * s,
                pi[1] + n1[1] * sign * reff + u1[1] * s,
            )
            A = (c[0] - n1[0] * sign * reff, c[1] - n1[1] * sign * reff)
            B = (c[0] - n2[0] * sign * reff, c[1] - n2[1] * sign * reff)
            on1 = -l1 <= (A[0] - pi[0]) * u1[0] + (A[1] - pi[1]) * u1[1] <= 0
            on2 = 0 <= (B[0] - pi[0]) * u2[0] + (B[1] - pi[1]) * u2[1] <= l2
            if (on1 and on2) or reff < 0.05 * r:
                break
            reff *= 0.7
        if reff < 0.05 * r or not (on1 and on2):
            out.append(pi)
            continue
        a0 = math.atan2(A[1] - c[1], A[0] - c[0])
        a1 = math.atan2(B[1] - c[1], B[0] - c[0])
        d = (a1 - a0) % (2 * math.pi)
        if d > math.pi:
            d -= 2 * math.pi
        for k in range(7):
            a = a0 + d * k / 6
            out.append((c[0] + reff * math.cos(a), c[1] + reff * math.sin(a)))
    return out
