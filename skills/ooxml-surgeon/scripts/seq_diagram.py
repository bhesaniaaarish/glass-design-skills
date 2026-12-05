#!/usr/bin/env python3
"""seq_diagram.py: render a sequence diagram from a JSON flow spec with the
uniform house style (the diagram rules in this file), so styling is
structural and the gap-free rule is machine-enforced, not eyeballed.

Flow spec (JSON):
{
  "title": "Order Checkout",        // optional
  "actors": ["Customer", "Mobile App", "Gateway", ...],  // left-to-right order
  "steps": [
    {"n": 1, "from": "Customer", "to": "Mobile App",
     "label": "Initiate redemption", "kind": "request", "pair": 4},
    {"n": 4, "from": "Mobile App", "to": "Customer",
     "label": "Redemption confirmed", "kind": "response"},
    {"n": 9, "from": "Gateway", "to": "Gateway", "label": "LIMIT CHECK", "kind": "self"},
    {"from": "Gateway", "to": "Provider", "label": "12 min session TTL",
     "kind": "note"}
  ]
}

kind: request (solid line, filled arrowhead), response (dashed line, open
arrowhead), self (loop on one lifeline), note (grey box spanning from..to).

Diagram content rule (no exceptions): labels and notes carry only actor and
message content (API name, Type/subType, plain description). Never place a
source-document citation (SOP version, section or figure number, TSD clause)
inside a label or note; citations belong in the surrounding document prose.
A diagram must stand on its own if the page around it is removed.

Validation, hard fail before rendering:
  - every request carries "pair" pointing at a response step whose endpoints
    are the exact reverse, unless "async": true (rendered with an
    "async, fire and forget" suffix);
  - step numbers contiguous from 1 across request/response/self steps;
  - every actor referenced by a step exists in the actors list.

Layout, two pass (structural, not eyeballed):
  Pass 1 measures each step's wrapped label against the actual physical
  width it will render into (arrow span, note span, or self-loop lane) and
  records the line count.
  Pass 2 turns that line count into a row height (base height plus one
  line-height per extra wrapped line) and stacks rows from those heights,
  so a three-line label gets three lines of room instead of bleeding into
  the row below it. This is the fix for the recurring "label bled into the
  next step" defect; never revert to a fixed row height per step.
  Step badges: a true-circle accent badge with a thin white ring sits on the
  message line itself, near the arrow's origin (beside the lifeline for a
  self step). Never a separate gutter column; that layout was rejected and the
  on-line badge is the house standard.

Usage:
  seq_diagram.py flow.json out.png [--width 12.5] [--dpi 300]
                 [--accent 1F3864] [--font "DejaVu Sans"] [--check-only]
                 [--drawio out.drawio]

--drawio writes an editable diagrams.net source from the same geometry and
style (free editor, every actor, arrow, label and badge a separate cell). The
PNG stays the document figure; the .drawio is the editable companion.

One generator, one styling function, whole document set rendered from it.
"""
import argparse
import json
import sys
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Ellipse, Rectangle

BASE_ROW_H = 0.50   # single-line row height, inches-equivalent
LINE_H = 0.22        # added height per extra wrapped line
ROW_GAP = 0.08        # breathing room between rows
CHAR_IN = 0.052       # approx inch width of one character at 8.2pt DejaVu Sans
BADGE_R = 0.145        # step-number badge radius, inches-equivalent
BADGE_OFFSET_IN = 0.26  # how far the badge sits from the arrow's origin, on the line
LINE_PITCH = 0.14      # inch height of one wrapped label line at 8.2pt
LABEL_GAP = 0.17       # label baseline sits this far above the line, clear of the badge
BELOW_LINE = 0.18      # room under the line for the badge's lower half
TOP_PAD = 0.06         # room above the first label line


def validate(spec):
    errors = []
    actors = spec.get("actors", [])
    if len(actors) < 2:
        errors.append("actors: at least two required")
    steps = spec.get("steps", [])
    numbered = [s for s in steps if s.get("kind", "request") != "note"]
    by_n = {}
    for s in steps:
        for side in ("from", "to"):
            if s.get(side) not in actors:
                errors.append(f"step {s.get('n', '?')}: unknown actor "
                              f"'{s.get(side)}'")
        if s.get("kind", "request") != "note":
            n = s.get("n")
            if not isinstance(n, int):
                errors.append(f"step with label '{s.get('label')}': "
                              "missing integer n")
            elif n in by_n:
                errors.append(f"step number {n} duplicated")
            else:
                by_n[n] = s
    if by_n:
        expected = list(range(1, len(numbered) + 1))
        if sorted(by_n) != expected:
            errors.append(f"step numbers not contiguous 1..{len(numbered)}: "
                          f"got {sorted(by_n)}")
    for s in steps:
        if s.get("kind", "request") == "request" and not s.get("async"):
            p = s.get("pair")
            if p is None:
                errors.append(f"step {s.get('n')}: request without pair and "
                              "not async (gap-free rule)")
                continue
            r = by_n.get(p)
            if r is None:
                errors.append(f"step {s.get('n')}: pair {p} does not exist")
            elif r.get("kind") != "response":
                errors.append(f"step {s.get('n')}: pair {p} is not a response")
            elif (r.get("from"), r.get("to")) != (s.get("to"), s.get("from")):
                errors.append(f"step {s.get('n')}: pair {p} endpoints are not "
                              "the exact reverse")
    return errors


def tint(hex_color, white_frac=0.88):
    """Blend a hex color toward white; used for panel-tinted actor boxes."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = int(r + (255 - r) * white_frac)
    g = int(g + (255 - g) * white_frac)
    b = int(b + (255 - b) * white_frac)
    return f"#{r:02x}{g:02x}{b:02x}"


def wrap_to_width(text, avail_in, min_chars=12):
    chars = max(min_chars, int(avail_in / CHAR_IN))
    return textwrap.wrap(text, chars) or [""]


def measure(spec, width, font):
    """Pass 1: wrap every label against its real span and return per-step
    line lists plus the row height each step needs."""
    actors = spec["actors"]
    in_per_x = width / len(actors)
    xs = {a: i + 0.5 for i, a in enumerate(actors)}
    laid_out = []
    for s in spec["steps"]:
        kind = s.get("kind", "request")
        x1, x2 = xs[s["from"]], xs[s["to"]]
        label = s.get("label", "")
        if kind == "request" and s.get("async"):
            label += " (async, fire and forget)"
        if kind == "note":
            lo, hi = min(x1, x2), max(x1, x2)
            avail_in = max(1.2, (hi - lo + 0.7) * in_per_x - 0.3)
            lines = wrap_to_width(label, avail_in, min_chars=14)
        elif kind == "self":
            avail_in = 2.0
            lines = wrap_to_width(label, avail_in, min_chars=16)
        else:
            avail_in = max(1.0, abs(x2 - x1) * in_per_x - 0.5)
            lines = wrap_to_width(label, avail_in, min_chars=12)
        if kind in ("note", "self"):
            row_h = BASE_ROW_H + max(0, len(lines) - 1) * LINE_H
        else:
            # Arrow rows: every label line sits above the line and clear of
            # the badge, so the row grows upward with the label, never into
            # the row or header above it.
            row_h = TOP_PAD + len(lines) * LINE_PITCH + LABEL_GAP + BELOW_LINE
        laid_out.append({"step": s, "lines": lines, "row_h": row_h,
                          "x1": x1, "x2": x2})
    return laid_out


def draw_badge(ax, bx, y, n, accent, font, in_per_x):
    """A step-number badge sitting directly on the message line, not in a
    separate gutter column. True circle, corrected for the x/y inch
    mismatch; thin white ring so it reads cleanly against the line under it."""
    badge_w = 2 * BADGE_R / in_per_x
    ax.add_patch(Ellipse((bx, y), badge_w, 2 * BADGE_R, facecolor=accent,
                          edgecolor="white", linewidth=1.1, zorder=6))
    ax.text(bx, y, str(n), ha="center", va="center", fontsize=7.6,
            fontfamily=font, color="white", fontweight="bold", zorder=7)


def geometry(spec, width, font):
    """Shared layout for every output (PNG and draw.io): header sizes from the
    longest wrapped actor name, rows from the pass-1 measurement. x is in actor
    slots (0..len(actors)), y in inches."""
    actors = spec["actors"]
    laid_out = measure(spec, width, font)
    in_per_x = width / len(actors)
    box_w = min(0.86, max(0.55, 1.6 / in_per_x))
    actor_avail_in = box_w * in_per_x - 0.16
    actor_char_in = 0.072  # bold 9.5pt is wider per char than the 8.2pt labels
    actor_lines = {
        a: textwrap.wrap(a, max(8, int(actor_avail_in / actor_char_in))) or [a]
        for a in actors
    }
    max_actor_lines = max(len(v) for v in actor_lines.values())
    box_h = 0.52 if max_actor_lines <= 2 else 0.52 + (max_actor_lines - 2) * 0.20

    title_lines = textwrap.wrap(spec["title"], 60) if spec.get("title") else []
    title_band = 0.0
    if title_lines:
        title_band = 0.34 + (len(title_lines) - 1) * 0.22

    box_top = title_band + 0.18
    top = box_top + box_h + 0.35
    body_h = sum(r["row_h"] + ROW_GAP for r in laid_out)
    height = top + body_h + 0.55
    y = top
    for item in laid_out:
        kind = item["step"].get("kind", "request")
        if kind in ("note", "self"):
            item["y_center"] = y + item["row_h"] / 2
        else:
            item["y_center"] = y + TOP_PAD + len(item["lines"]) * LINE_PITCH + LABEL_GAP
        y += item["row_h"] + ROW_GAP
    return dict(actors=actors, laid_out=laid_out, in_per_x=in_per_x,
                box_w=box_w, actor_lines=actor_lines, box_h=box_h,
                title_lines=title_lines, title_band=title_band,
                box_top=box_top, top=top, height=height)


def render(spec, out, width=12.5, dpi=300, accent="1F3864",
           font="DejaVu Sans"):
    accent = "#" + accent.lstrip("#")
    grey = "#595959"
    panel = tint(accent, 0.90)
    g = geometry(spec, width, font)
    actors, laid_out, in_per_x = g["actors"], g["laid_out"], g["in_per_x"]
    box_w, actor_lines, box_h = g["box_w"], g["actor_lines"], g["box_h"]
    title_lines, title_band = g["title_lines"], g["title_band"]
    box_top, top, height = g["box_top"], g["top"], g["height"]

    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, len(actors))
    ax.set_ylim(0, height)
    ax.invert_yaxis()
    ax.axis("off")
    xs = {a: i + 0.5 for i, a in enumerate(actors)}

    # Title banner.
    if title_lines:
        ax.add_patch(Rectangle((0.0, 0.0), len(actors),
                                title_band, facecolor=accent,
                                edgecolor="none", zorder=3))
        ax.text(len(actors) / 2, title_band / 2, "\n".join(title_lines),
                ha="center", va="center", fontsize=11.5, fontfamily=font,
                color="white", fontweight="bold", zorder=4)

    # Actor boxes (panel-tinted) and dotted lifelines. One row height for
    # the whole header, sized to the actor name that wraps the most, so no
    # name is ever clipped by a neighbor's fixed-height box.
    for a, x in xs.items():
        ax.add_patch(FancyBboxPatch(
            (x - box_w / 2, box_top), box_w, box_h,
            boxstyle="round,pad=0.02,rounding_size=0.05",
            linewidth=1.2, edgecolor=accent, facecolor=panel, zorder=3))
        ax.text(x, box_top + box_h / 2, "\n".join(actor_lines[a]),
                ha="center", va="center", fontsize=9.5, fontfamily=font,
                color=accent, fontweight="bold", zorder=4)
        ax.plot([x, x], [box_top + box_h, height - 0.35], color=grey,
                linewidth=0.9, linestyle=(0, (1, 2.2)), zorder=1)

    # Steps, row height driven by pass-1 measurement (two-pass layout).
    for item in laid_out:
        s, lines = item["step"], item["lines"]
        x1, x2 = item["x1"], item["x2"]
        kind = s.get("kind", "request")
        y_center = item["y_center"]
        wrapped = "\n".join(lines)

        if kind == "note":
            lo, hi = min(x1, x2), max(x1, x2)
            box_h = 0.34 + (len(lines) - 1) * LINE_H
            ax.add_patch(FancyBboxPatch(
                (lo - 0.35, y_center - box_h / 2), (hi - lo) + 0.7, box_h,
                boxstyle="round,pad=0.01,rounding_size=0.03",
                linewidth=0.8, edgecolor=grey, facecolor="#F2F2F2", zorder=2))
            ax.text((lo + hi) / 2, y_center, wrapped, ha="center",
                    va="center", fontsize=8, fontfamily=font, color="black",
                    style="italic", zorder=3)
        elif kind == "self":
            ax.plot([x1, x1 + 0.28, x1 + 0.28, x1],
                    [y_center - 0.10, y_center - 0.10,
                     y_center + 0.10, y_center + 0.10],
                    color=accent, linewidth=1.2, zorder=2)
            ax.annotate("", xy=(x1 + 0.02, y_center + 0.10),
                        xytext=(x1 + 0.12, y_center + 0.10),
                        arrowprops=dict(arrowstyle="-|>", color=accent,
                                        linewidth=1.2))
            ax.text(x1 + 0.34, y_center, wrapped, ha="left", va="center",
                    fontsize=8.2, fontfamily=font, color="black", zorder=3)
            if isinstance(s.get("n"), int):
                draw_badge(ax, x1 - BADGE_OFFSET_IN / in_per_x, y_center,
                           s["n"], accent, font, in_per_x)
        else:
            solid = kind == "request"
            arrow = FancyArrowPatch(
                (x1, y_center), (x2, y_center),
                arrowstyle="-|>" if solid else "->",
                mutation_scale=13,
                linewidth=1.2,
                linestyle="-" if solid else (0, (5, 3)),
                color=accent if solid else grey,
                shrinkA=2, shrinkB=2, zorder=2)
            ax.add_patch(arrow)
            ax.text((x1 + x2) / 2, y_center - LABEL_GAP,
                    wrapped, ha="center", va="bottom", fontsize=8.2,
                    fontfamily=font, color="black", zorder=3)
            if isinstance(s.get("n"), int):
                dx = 1 if x2 >= x1 else -1
                offset_x = min(abs(x2 - x1) * 0.32, BADGE_OFFSET_IN / in_per_x)
                draw_badge(ax, x1 + dx * offset_x, y_center, s["n"],
                           accent, font, in_per_x)

    fig.savefig(out, dpi=dpi, bbox_inches="tight", pad_inches=0.15,
                facecolor="white")
    plt.close(fig)


PX = 100  # draw.io units per inch-equivalent


def render_drawio(spec, out, width=12.5, accent="1F3864", font="DejaVu Sans"):
    """Editable diagrams.net source from the same geometry as render(): actor
    boxes, dotted lifelines, solid requests, dashed responses, self loops, notes
    and on-line step badges, each a separate cell the author can move or retext in the
    free diagrams.net editor. Labels are text cells placed exactly as in the PNG."""
    from xml.sax.saxutils import escape, quoteattr
    accent = "#" + accent.lstrip("#")
    grey, panel = "#595959", tint(accent, 0.90)
    g = geometry(spec, width, font)
    ipx = g["in_per_x"]
    X = lambda slot: round(slot * ipx * PX, 1)
    Y = lambda inch: round(inch * PX, 1)
    fs = lambda pt: round(pt * PX / 72, 1)
    cells, nid = [], [1]

    def new_id(prefix):
        nid[0] += 1
        return f"{prefix}{nid[0]}"

    def html(lines):
        return "<br>".join(escape(t) for t in lines)

    def vertex(prefix, value, style, x, y, w, h):
        cells.append(f'<mxCell id="{new_id(prefix)}" value={quoteattr(value)} '
                     f'style="{style}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def edge(prefix, style, p0, p1, via=()):
        pts = "".join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in via)
        arr = f'<Array as="points">{pts}</Array>' if via else ""
        cells.append(f'<mxCell id="{new_id(prefix)}" value="" style="{style}" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{p0[0]}" y="{p0[1]}" as="sourcePoint"/>'
                     f'<mxPoint x="{p1[0]}" y="{p1[1]}" as="targetPoint"/>{arr}'
                     f'</mxGeometry></mxCell>')

    text = (f"text;html=1;whiteSpace=wrap;fontFamily={font};fontColor=#000000;"
            "strokeColor=none;fillColor=none;")
    total_w = X(len(g["actors"]))
    if g["title_lines"]:
        vertex("title", html(g["title_lines"]),
               f"rounded=0;whiteSpace=wrap;html=1;fillColor={accent};strokeColor=none;"
               f"fontColor=#FFFFFF;fontStyle=1;fontSize={fs(11.5)};fontFamily={font};",
               0, 0, total_w, Y(g["title_band"]))
    xs = {a: i + 0.5 for i, a in enumerate(g["actors"])}
    for a, x in xs.items():
        vertex("actor", html(g["actor_lines"][a]),
               f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor={panel};"
               f"strokeColor={accent};strokeWidth=1.2;fontColor={accent};fontStyle=1;"
               f"fontSize={fs(9.5)};fontFamily={font};",
               X(x - g["box_w"] / 2), Y(g["box_top"]), X(g["box_w"]), Y(g["box_h"]))
        edge("life", f"endArrow=none;html=1;dashed=1;dashPattern=1 3;strokeColor={grey};",
             (X(x), Y(g["box_top"] + g["box_h"])), (X(x), Y(g["height"] - 0.35)))
    br = BADGE_R * 2 * PX

    def badge(cx, cy, n):
        vertex("badge", str(n),
               f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor={accent};strokeColor=#FFFFFF;"
               f"strokeWidth=1.1;fontColor=#FFFFFF;fontStyle=1;fontSize={fs(7.6)};fontFamily={font};",
               round(cx - br / 2, 1), round(cy - br / 2, 1), round(br, 1), round(br, 1))

    for item in g["laid_out"]:
        st, lines = item["step"], item["lines"]
        x1, x2, yc = item["x1"], item["x2"], item["y_center"]
        kind = st.get("kind", "request")
        if kind == "note":
            lo, hi = min(x1, x2), max(x1, x2)
            nh = 0.34 + (len(lines) - 1) * LINE_H
            vertex("note", html(lines),
                   f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor=#F2F2F2;strokeColor={grey};"
                   f"fontStyle=2;fontSize={fs(8)};fontFamily={font};",
                   X(lo - 0.35), Y(yc - nh / 2), X(hi - lo + 0.7), Y(nh))
        elif kind == "self":
            edge("msg", f"html=1;endArrow=block;endFill=1;rounded=0;strokeColor={accent};strokeWidth=1.2;",
                 (X(x1), Y(yc - 0.10)), (X(x1), Y(yc + 0.10)),
                 via=((X(x1 + 0.28), Y(yc - 0.10)), (X(x1 + 0.28), Y(yc + 0.10))))
            vertex("label", html(lines), text + f"align=left;verticalAlign=middle;fontSize={fs(8.2)};",
                   X(x1 + 0.34), Y(yc - 0.5 * len(lines) * LINE_PITCH - 0.05), X(1.6),
                   Y(len(lines) * LINE_PITCH + 0.1))
            if isinstance(st.get("n"), int):
                badge(X(x1 - BADGE_OFFSET_IN / ipx), Y(yc), st["n"])
        else:
            solid = kind == "request"
            style = (f"html=1;rounded=0;strokeWidth=1.2;strokeColor={accent if solid else grey};"
                     + ("endArrow=block;endFill=1;" if solid else "endArrow=open;endFill=0;dashed=1;dashPattern=5 3;"))
            edge("msg", style, (X(x1), Y(yc)), (X(x2), Y(yc)))
            lh = len(lines) * LINE_PITCH + 0.06
            lo, hi = min(x1, x2), max(x1, x2)
            vertex("label", html(lines), text + f"align=center;verticalAlign=bottom;fontSize={fs(8.2)};",
                   X(lo), Y(yc - LABEL_GAP - lh), X(max(hi - lo, 0.6)), Y(lh))
            if isinstance(st.get("n"), int):
                dx = 1 if x2 >= x1 else -1
                off = min(abs(x2 - x1) * 0.32, BADGE_OFFSET_IN / ipx)
                badge(X(x1 + dx * off), Y(yc), st["n"])

    name = escape(spec.get("title") or "Sequence")
    xml = ('<mxfile host="seq_diagram.py"><diagram id="seq" name=' + quoteattr(name) + '>'
           f'<mxGraphModel dx="{int(total_w)}" dy="{int(Y(g["height"]))}" grid="0" page="0" '
           'math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
           + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
    with open(out, "w", encoding="utf-8") as f:
        f.write(xml)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--width", type=float, default=12.5)
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--accent", default="1F3864")
    ap.add_argument("--font", default="DejaVu Sans")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--drawio", metavar="PATH",
                    help="also write an editable diagrams.net (.drawio) source")
    args = ap.parse_args()

    spec = json.load(open(args.spec, encoding="utf-8"))
    errors = validate(spec)
    if errors:
        for e in errors:
            print(f"SPEC ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"spec valid: {len(spec['actors'])} actors, "
          f"{len(spec['steps'])} steps, gap-free")
    if args.check_only:
        return
    if not args.out and not args.drawio:
        print("out path or --drawio required unless --check-only", file=sys.stderr)
        sys.exit(1)
    if args.out:
        render(spec, args.out, args.width, args.dpi, args.accent, args.font)
        print(f"rendered: {args.out}")
    if args.drawio:
        render_drawio(spec, args.drawio, args.width, args.accent, args.font)
        print(f"editable source: {args.drawio}")


if __name__ == "__main__":
    main()
