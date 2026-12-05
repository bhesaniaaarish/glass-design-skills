#!/usr/bin/env python3
"""spec_forge.py: one spec JSON generates every sample, Ack leg, field table and
the API catalogue of an API specification, with ids correlated by construction
and a mechanical gate that fails before anything reaches a document.

Governs: tech-doc-author references/spec-forge.md (authoring rules) and the
API spec review gate in tech-doc-author SKILL.md. Neutral: every
element, attribute, Ack shape and value comes from the spec JSON, which is
authored from the governing TSD or implementation reference. The script never
adds a field of its own.

Commands
  build SPEC.json --out DIR   render samples, Acks, field tables, catalogue;
                              run the gate; then doc_gate.py --api on forge.md
  check SPEC.json             gate only, no files written
  init PAYLOADS.md -o SPEC.json [--tables TSD.md]
                              bootstrap a spec from existing XML samples (and
                              six-column field tables), for the author to finish

Exit 0 only when the gate (and doc_gate when found) has no FAIL line.
"""
import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys

try:
    from lxml import etree
except ImportError:  # pragma: no cover
    sys.exit("lxml is required: pip install lxml --break-system-packages")

TOKEN = re.compile(r"\{([A-Za-z]+)(?::([^{}]*))?\}")
COLS = ["Name", "Type", "Length", "Format", "M/O/C", "Validation"]
META = ["type", "length", "format", "moc", "validation"]
DASH = re.compile("[‒-―]")
BANNED = re.compile(r"\b(certainly|delve|leverage|robust|seamless)\b|\[\s*unverified\s*\]", re.I)


class Gate:
    def __init__(self):
        self.fails, self.warns = [], []

    def fail(self, rule, msg):
        self.fails.append(f"FAIL {rule}: {msg}")

    def warn(self, rule, msg):
        self.warns.append(f"WARN {rule}: {msg}")

    def report(self):
        for line in self.warns + self.fails:
            print(line)
        print(f"spec_forge gate: {'PASS' if not self.fails else str(len(self.fails)) + ' FAIL'}"
              f" ({len(self.warns)} warn)")
        return not self.fails


def local(tag):
    return tag.split("}", 1)[-1].split(":")[-1] if isinstance(tag, str) else ""


# ---------------------------------------------------------------- templates

def load_template(spec_dir, msg_name, mdef, fmt):
    src = mdef.get("template")
    if src is None:
        raise ValueError(f"message {msg_name}: no template")
    if isinstance(src, str) and not src.lstrip().startswith(("<", "{")):
        with open(os.path.join(spec_dir, src), encoding="utf-8") as f:
            src = f.read()
    if fmt == "json":
        return json.loads(src) if isinstance(src, str) else src
    parser = etree.XMLParser(remove_blank_text=True, remove_comments=True)
    return etree.fromstring(src.encode("utf-8"), parser)


def xml_rows(root):
    """(path, display name, kind, element) in document order; attributes then text."""
    out = []

    def walk(el, trail):
        name = local(el.tag)
        here = trail + [name]
        rel = "/".join(here[1:])
        for a in el.attrib:
            if a == "_types":
                continue
            an = local(a)
            out.append((f"{rel}@{an}" if rel else f"@{an}", an, "attr", el))
        txt = (el.text or "").strip()
        if txt and len(el) == 0 and el is not root:
            out.append((rel, name, "text", el))
        for ch in el:
            if isinstance(ch.tag, str):
                walk(ch, here)
    walk(root, [])
    seen, rows = set(), []
    for r in out:
        if r[0] not in seen:
            seen.add(r[0])
            rows.append(r)
    return rows


def json_rows(obj, trail=()):
    rows = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "_types":
                continue
            if isinstance(v, (dict, list)):
                rows += json_rows(v, trail + (k,))
            else:
                rows.append(("/".join(trail + (k,)), k, "key", None))
    elif isinstance(obj, list) and obj:
        rows += json_rows(obj[0], trail)
    seen, out = set(), []
    for r in rows:
        if r[0] not in seen:
            seen.add(r[0])
            out.append(r)
    return out


def display_names(rows):
    counts = {}
    for _, n, _, _ in rows:
        counts[n] = counts.get(n, 0) + 1
    names = []
    for path, n, kind, _ in rows:
        if counts[n] > 1:
            parent = re.split(r"[@/]", path)
            parent = [p for p in parent if p]
            names.append(".".join(parent[-2:]) if len(parent) > 1 else n)
        else:
            names.append(n)
    return names


def field_def(fields, msg, path, name, qual):
    for key in (f"{msg}:{path}", path, qual, name):
        if key in fields:
            return fields[key]
    return None


# ---------------------------------------------------------------- rendering

class Ctx:
    def __init__(self, spec, flow_type, step, ts, msg_id, txn_id, rendered, acked=None):
        self.spec, self.type, self.step, self.ts = spec, flow_type, step, ts
        self.msg_id, self.txn_id, self.rendered, self.acked = msg_id, txn_id, rendered, acked


def find_value(doc, path, fmt):
    if fmt == "json":
        cur = doc
        for seg in path.split("/"):
            if isinstance(cur, list):
                cur = cur[0] if cur else None
            if not isinstance(cur, dict) or seg not in cur:
                return None
            cur = cur[seg]
        return cur if isinstance(cur, (str, int, float)) else None
    el_path, _, attr = path.partition("@")
    cur = doc
    for seg in [s for s in el_path.split("/") if s]:
        nxt = None
        for d in cur.iter():
            if isinstance(d.tag, str) and local(d.tag) == seg and d is not cur:
                nxt = d
                break
        if nxt is None:
            if local(cur.tag) == seg:
                continue
            return None
        cur = nxt
    if attr:
        for k, v in cur.attrib.items():
            if local(k) == attr:
                return v
        return None
    return (cur.text or "").strip()


def subst(value, ctx, fmt, gate, where):
    def rep(m):
        tok, arg = m.group(1), m.group(2)
        sp, roles = ctx.spec, ctx.spec["roles"]
        if tok == "ver":
            return sp.get("ver", "")
        if tok == "ts":
            return ctx.ts
        if tok == "type":
            return ctx.type
        if tok == "msgId":
            return ctx.msg_id
        if tok == "txnId":
            return ctx.txn_id
        if tok == "api":
            return local(ctx.acked["root"]) if ctx.acked else ctx.step["msg"]
        if tok in ("org", "senderOrg"):
            role = arg or ctx.step["from"]
            if role not in roles:
                gate.fail("role", f"{where}: unknown role {role}")
                return ""
            return roles[role]["orgId"]
        if tok == "receiverOrg":
            return roles.get(ctx.step["to"], {}).get("orgId", "")
        if tok == "echo":
            sid, _, path = (arg or "").partition(".")
            if sid not in ctx.rendered:
                gate.fail("echo", f"{where}: step {sid} not rendered before this step")
                return ""
            v = find_value(ctx.rendered[sid]["doc"], path, fmt)
            if v is None:
                gate.fail("echo", f"{where}: {sid}.{path} not found")
                return ""
            return str(v)
        if tok == "ack":
            if not ctx.acked:
                gate.fail("ack", f"{where}: ack token outside the Ack template")
                return ""
            v = find_value(ctx.acked["doc"], arg or "", fmt)
            if v is None:
                gate.fail("ack", f"{where}: acknowledged message has no {arg}")
                return ""
            return str(v)
        return m.group(0)
    return TOKEN.sub(rep, value)


def keep_for_type(spec_types, flow_type):
    return not spec_types or flow_type in [t.strip() for t in spec_types.split("|")]


def render_xml(tmpl, ctx, gate, where):
    doc = copy.deepcopy(tmpl)
    for el in list(doc.iter()):
        if not isinstance(el.tag, str):
            continue
        t = el.attrib.get("_types")
        if t is not None:
            if not keep_for_type(t, ctx.type) and el.getparent() is not None:
                el.getparent().remove(el)
                continue
            del el.attrib["_types"]
    for el in doc.iter():
        if not isinstance(el.tag, str):
            continue
        for k, v in list(el.attrib.items()):
            el.attrib[k] = subst(v, ctx, "xml", gate, where)
        if el.text and el.text.strip():
            el.text = subst(el.text, ctx, "xml", gate, where)
    return doc


def render_json(tmpl, ctx, gate, where):
    def walk(o):
        if isinstance(o, dict):
            if "_types" in o and not keep_for_type(o["_types"], ctx.type):
                return None
            out = {}
            for k, v in o.items():
                if k == "_types":
                    continue
                r = walk(v)
                if r is not None or not isinstance(v, dict):
                    out[k] = r
            return out
        if isinstance(o, list):
            return [x for x in (walk(i) for i in o) if x is not None]
        if isinstance(o, str):
            return subst(o, ctx, "json", gate, where)
        return o
    return walk(copy.deepcopy(tmpl))


def serialize(doc, fmt):
    if fmt == "json":
        return json.dumps(doc, indent=2, ensure_ascii=False)
    return etree.tostring(doc, pretty_print=True, encoding="unicode").rstrip()


def mint(prefix, seed, length, alphabet="0123456789ABCDEF"):
    h = hashlib.sha256(seed.encode()).hexdigest().upper()
    body = prefix + h
    if length:
        return body[:int(length)]
    return prefix + h[:20]


# ---------------------------------------------------------------- build

def build(spec_path, out_dir=None, run_doc_gate=True):
    gate = Gate()
    spec_dir = os.path.dirname(os.path.abspath(spec_path))
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    fmt = spec.get("format", "xml")
    fields = spec.get("fields", {})
    roles = spec.get("roles", {})
    ids = spec.get("ids", {})
    base = dt.datetime.fromisoformat(spec.get("baseTs", "2026-01-01T10:00:00+00:00"))
    step_s = int(spec.get("stepSeconds", 1))

    # roles: one orgId per role, no orgId shared by two roles
    seen_org = {}
    for r, d in roles.items():
        o = d.get("orgId")
        if not o:
            gate.fail("role", f"role {r} has no orgId")
        elif o in seen_org:
            gate.fail("orgid", f"orgId {o} used by roles {seen_org[o]} and {r}")
        else:
            seen_org[o] = r

    templates, rows_by_msg = {}, {}
    for name, mdef in spec.get("messages", {}).items():
        try:
            templates[name] = load_template(spec_dir, name, mdef, fmt)
        except Exception as e:  # noqa: BLE001
            gate.fail("template", f"{name}: {e}")
            continue
        root_local = local(templates[name].tag) if fmt == "xml" else name
        if fmt == "xml" and root_local != name:
            gate.warn("template", f"message key {name} has root element {root_local}")
        rows_by_msg[name] = xml_rows(templates[name]) if fmt == "xml" else json_rows(templates[name])
    ack_tmpl = None
    if spec.get("ack"):
        try:
            ack_tmpl = load_template(spec_dir, "Ack", spec["ack"], fmt)
        except Exception as e:  # noqa: BLE001
            gate.fail("template", f"Ack: {e}")

    # field metadata: every payload element has a definition or a named open item
    open_items = {}
    tables = {}
    for msg, rows in rows_by_msg.items():
        names = display_names(rows)
        trows = []
        for (path, name, kind, el), disp in zip(rows, names):
            fd = field_def(fields, msg, path, name, disp)
            cond = el is not None and fmt == "xml" and any(
                "_types" in a.attrib for a in [el] + list(el.iterancestors()))
            if fd is None:
                gate.fail("field", f"{msg}: no field definition for {disp} ({path}); define it or give it an openItem")
                trows.append([disp, "", "", "", "", ""])
                continue
            missing = [m for m in META if not str(fd.get(m, "")).strip()]
            if missing and not fd.get("openItem"):
                gate.fail("field", f"{msg}: {disp} lacks {', '.join(missing)} and names no openItem")
            if fd.get("openItem"):
                open_items.setdefault(fd["openItem"], set()).add(disp)
            moc = str(fd.get("moc", ""))
            if cond and moc and moc != "C":
                gate.fail("conditional", f"{msg}: {disp} is present only for some types but M/O/C is {moc}")
            val = str(fd.get("validation", ""))
            if fd.get("openItem") and fd["openItem"] not in val:
                val = (val + "; " if val else "") + f"values per {fd['openItem']}"
            for txt in [val, str(fd.get("format", ""))]:
                if DASH.search(txt) or BANNED.search(txt):
                    gate.fail("text", f"{msg}: {disp} metadata carries a dash, banned word or unverified tag")
            trows.append([disp, str(fd.get("type", "")), str(fd.get("length", "")),
                          str(fd.get("format", "")), moc, val])
        tables[msg] = trows

    # render flows
    samples, catalogue, rendered_all = [], [], {}
    flow_no = 0
    type_key = spec.get("typeAttr", "Txn@type")
    for api in spec.get("apis", []):
        api_types = api.get("types", [])
        for flow in api.get("flows", []):
            flow_no += 1
            ftype = flow.get("type", "")
            if api_types and ftype not in api_types:
                gate.fail("type", f"{api.get('api')}: flow type {ftype} not in {api_types}")
            txn = mint(ids.get("txnIdPrefix", ""), f"txn{flow_no}{ftype}", ids.get("txnIdLength"))
            rendered = {}
            t0 = base + dt.timedelta(minutes=flow_no - 1)
            for i, step in enumerate(flow.get("steps", [])):
                sid = step.get("id") or f"s{i + 1}"
                where = f"{api.get('api')}/{ftype}/{sid}"
                msg = step.get("msg")
                for k in ("from", "to"):
                    if step.get(k) not in roles:
                        gate.fail("role", f"{where}: {k} role {step.get(k)!r} not in roles")
                if msg not in templates:
                    gate.fail("template", f"{where}: message {msg} has no template")
                    continue
                if step.get("txnId") == "new":
                    txn = mint(ids.get("txnIdPrefix", ""), f"txn{flow_no}{ftype}{sid}", ids.get("txnIdLength"))
                sender = roles.get(step.get("from"), {})
                ts = (t0 + dt.timedelta(seconds=step_s * i)).isoformat()
                mid = mint(sender.get("msgIdPrefix", ""), f"{flow_no}{ftype}{sid}{msg}", ids.get("msgIdLength"))
                ctx = Ctx(spec, ftype, step, ts, mid, txn, rendered)
                rnd = render_xml if fmt == "xml" else render_json
                doc = rnd(templates[msg], ctx, gate, where)
                rendered[sid] = {"doc": doc, "msg": msg, "step": step,
                                 "root": doc.tag if fmt == "xml" else msg}
                samples.append({"api": api.get("api"), "type": ftype, "step": sid, "msg": msg,
                                "from": step["from"], "to": step["to"], "text": serialize(doc, fmt),
                                "doc": doc, "kind": "message"})
                if ftype and fmt == "xml":
                    tv = find_value(doc, type_key, fmt)
                    if tv is not None and tv != ftype:
                        gate.fail("type", f"{where}: {type_key} is {tv}, flow type is {ftype}")
                if ack_tmpl is not None and step.get("ack", spec.get("ackDefault", True)):
                    rcv = roles.get(step["to"], {})
                    actx = Ctx(spec, ftype, {"from": step["to"], "to": step["from"], "msg": "Ack"}, ts,
                               mint(rcv.get("msgIdPrefix", ""), f"ack{flow_no}{ftype}{sid}", ids.get("msgIdLength")),
                               txn, rendered, acked=rendered[sid])
                    adoc = rnd(ack_tmpl, actx, gate, where + "/Ack")
                    samples.append({"api": api.get("api"), "type": ftype, "step": sid + "-ack", "msg": "Ack",
                                    "from": step["to"], "to": step["from"], "text": serialize(adoc, fmt),
                                    "doc": adoc, "kind": "ack", "acks": sid})
                    rendered[sid + "-ack"] = {"doc": adoc, "msg": "Ack", "step": step, "root": "Ack"}
            # correlation rules
            for rule in spec.get("correlation", []):
                for sid, r in rendered.items():
                    step = r["step"]
                    if "ack" in rule and sid.endswith("-ack"):
                        base_sid = sid[:-4]
                        a = find_value(r["doc"], rule["ack"], fmt)
                        b = find_value(rendered[base_sid]["doc"], rule["equals"], fmt)
                        if a is None or a != b:
                            gate.fail("correlation", f"{api.get('api')}/{ftype}/{sid}: Ack {rule['ack']}={a!r} "
                                                     f"but acknowledged {rule['equals']}={b!r}")
                    if "reply" in rule and not sid.endswith("-ack") and step.get("replyTo"):
                        req = rendered.get(step["replyTo"])
                        if req is None:
                            gate.fail("correlation", f"{sid}: replyTo {step['replyTo']} not rendered earlier")
                            continue
                        a = find_value(r["doc"], rule["reply"], fmt)
                        b = find_value(req["doc"], rule["equals"], fmt)
                        if a is None or a != b:
                            gate.fail("correlation", f"{api.get('api')}/{ftype}/{sid}: {rule['reply']}={a!r} "
                                                     f"but request {rule['equals']}={b!r}")
            rendered_all[(api.get("api"), ftype)] = rendered
        msgs = []
        for fl in api.get("flows", []):
            for st in fl.get("steps", []):
                if st.get("msg") not in msgs:
                    msgs.append(st.get("msg"))
        catalogue.append({"api": api.get("api"), "section": api.get("section", ""),
                          "types": ", ".join(api_types), "interaction": api.get("interaction", ""),
                          "messages": ", ".join(m for m in msgs if m)})

    # uniqueness, orgIds, ver, lengths and enumerations on rendered values
    ver = spec.get("ver")
    org_attrs = spec.get("orgIdAttrs", ["orgId", "destinationOrgId"])
    msg_ids = {}
    for s in samples:
        doc = s["doc"]
        where = f"{s['api']}/{s['type']}/{s['step']}"
        if fmt == "xml":
            for el in doc.iter():
                if not isinstance(el.tag, str):
                    continue
                for k, v in el.attrib.items():
                    lk = local(k)
                    if lk == "msgId":
                        if v in msg_ids:
                            gate.fail("msgid", f"{where}: msgId {v} also used at {msg_ids[v]}")
                        msg_ids[v] = where
                    if lk in org_attrs and v and v not in seen_org:
                        gate.fail("orgid", f"{where}: {lk}={v} is not the orgId of any role")
                    if lk == "ver" and local(el.tag).lower() == "head" and ver and v != ver:
                        gate.fail("ver", f"{where}: Head ver={v}, spec ver={ver}")
                    if TOKEN.search(v):
                        gate.fail("token", f"{where}: unresolved token {v}")
        if fmt == "json":
            stack = [doc]
            while stack:
                o = stack.pop()
                if isinstance(o, dict):
                    for k, v in o.items():
                        if isinstance(v, (dict, list)):
                            stack.append(v)
                        elif k == "msgId":
                            if v in msg_ids:
                                gate.fail("msgid", f"{where}: msgId {v} also used at {msg_ids[v]}")
                            msg_ids[v] = where
                        elif k in org_attrs and v and v not in seen_org:
                            gate.fail("orgid", f"{where}: {k}={v} is not the orgId of any role")
                        elif isinstance(v, str) and TOKEN.search(v):
                            gate.fail("token", f"{where}: unresolved token {v}")
                elif isinstance(o, list):
                    stack.extend(o)
        try:
            if fmt == "xml":
                etree.fromstring(s["text"].encode("utf-8"))
            else:
                json.loads(s["text"])
        except Exception as e:  # noqa: BLE001
            gate.fail("parse", f"{where}: {e}")
    for msg, rows in rows_by_msg.items():
        for s in [x for x in samples if x["msg"] == msg]:
            for (path, name, kind, _), disp in zip(rows, display_names(rows)):
                fd = field_def(fields, msg, path, name, disp) or {}
                v = find_value(s["doc"], path, fmt)
                if v is None:
                    continue
                v = str(v)
                ln = str(fd.get("length", ""))
                if ln.isdigit() and len(v) > int(ln) and not TOKEN.search(v):
                    gate.fail("length", f"{msg} {s['type']}: {disp}={v!r} longer than {ln}")
                if fd.get("enum") and v not in fd["enum"]:
                    gate.fail("enum", f"{msg} {s['type']}: {disp}={v!r} not in {fd['enum']}")
                if fd.get("pattern") and not re.fullmatch(fd["pattern"], v):
                    gate.fail("pattern", f"{msg} {s['type']}: {disp}={v!r} fails {fd['pattern']}")
    # same API, same structure across types (outside elements marked _types)
    if fmt == "xml":
        for msg in rows_by_msg:
            sigs = {}
            for s in [x for x in samples if x["msg"] == msg]:
                sig = tuple(p for p, _, _, _ in xml_rows(s["doc"]))
                sigs.setdefault(sig, []).append(s["type"])
            base_rows = [p for p, _, _, el in rows_by_msg[msg]
                         if not any("_types" in a.attrib for a in [el] + list(el.iterancestors()))]
            for sig, types in sigs.items():
                lost = [p for p in base_rows if p not in sig]
                if lost:
                    gate.fail("structure", f"{msg} types {sorted(set(types))}: unconditional elements missing {lost}")

    # house comment lines: hop and purpose first, an optional author note second (doc_gate strips # lines)
    cmark = "//" if fmt == "json" else "#"
    for s in samples:
        if s["kind"] == "ack":
            head = f"{cmark} Ack: {s['from']} to {s['to']}, receipt of {next((x['msg'] for x in samples if x['step'] == s['acks'] and x['api'] == s['api'] and x['type'] == s['type']), 'the message')}"
        else:
            head = f"{cmark} {s['from']} to {s['to']}: {s['msg']}" + (f", type {s['type']}" if s["type"] else "")
        note = ""
        for api in spec.get("apis", []):
            for fl in api.get("flows", []):
                for st in fl.get("steps", []):
                    if api.get("api") == s["api"] and fl.get("type", "") == s["type"] and (st.get("id") == s["step"]) and st.get("note"):
                        note = f"\n{cmark} {st['note']}"
        s["commented"] = head + note + "\n" + s["text"]
        if DASH.search(s["commented"]):
            gate.fail("text", f"{s['api']}/{s['step']}: dash in a comment line")
    ok = gate.report()
    if out_dir is None:
        return ok
    os.makedirs(os.path.join(out_dir, "samples"), exist_ok=True)
    ext = "json" if fmt == "json" else "xml"
    lang = "json" if fmt == "json" else "xml"
    md = ["## API catalogue", "", "| # | API | Types | Interaction | Messages | Section |", "|---|---|---|---|---|---|"]
    for i, c in enumerate(catalogue, 1):
        md.append(f"| {i} | {c['api']} | {c['types']} | {c['interaction']} | {c['messages']} | {c['section']} |")
    for api in spec.get("apis", []):
        head = f"{api.get('section', '')} {api.get('api')}".strip()
        md += ["", f"## {head}"]
        msgs = []
        for fl in api.get("flows", []):
            for st in fl.get("steps", []):
                if st.get("msg") in tables and st.get("msg") not in msgs:
                    msgs.append(st["msg"])
        for msg in msgs:
            md += ["", f"### {msg} field table", "", "| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
            md += ["| " + " | ".join(r) + " |" for r in tables[msg]]
        md += ["", f"### {api.get('api')} sample payloads"]
        for s in [x for x in samples if x["api"] == api.get("api")]:
            label = "Ack" if s["kind"] == "ack" else s["msg"]
            tpart = f"{s['type']}: " if s["type"] else ""
            md += ["", f"{tpart}{label}, {s['from']} to {s['to']}", "", f"```{lang}", s["commented"], "```"]
            fn = f"{s['api']}__{s['type'] or 'na'}__{s['step']}__{label}.{ext}"
            with open(os.path.join(out_dir, "samples", re.sub(r"[^\w.\-]+", "_", fn)), "w", encoding="utf-8") as f:
                f.write(s["text"] + "\n")
    if open_items:
        md += ["", "## Open items referenced", "", "| ID | Elements |", "|---|---|"]
        md += [f"| {k} | {', '.join(sorted(v))} |" for k, v in sorted(open_items.items())]
    with open(os.path.join(out_dir, "forge.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    with open(os.path.join(out_dir, "forge.json"), "w", encoding="utf-8") as f:
        json.dump({"catalogue": catalogue, "tables": tables,
                   "samples": [{k: v for k, v in s.items() if k != "doc"} for s in samples],
                   "commentRules": "first line: From to To and the message; second line only for a non-obvious value; plain words, no citations, no dashes",
                   "openItems": {k: sorted(v) for k, v in open_items.items()}}, f, indent=2, ensure_ascii=False)
    print(f"wrote {out_dir}/forge.md, forge.json and {len(samples)} samples")
    if run_doc_gate:
        dg = find_doc_gate()
        if dg:
            r = subprocess.run([sys.executable, dg, os.path.join(out_dir, "forge.md"), "--api", "--quiet"],
                               capture_output=True, text=True)
            fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
            for l in fails:
                print("doc_gate " + l)
            print(f"doc_gate --api on forge.md: {'PASS' if r.returncode == 0 else 'FAIL'}")
            ok = ok and r.returncode == 0
        else:
            print("doc_gate.py not found beside ooxml-surgeon; run it on forge.md before delivery")
    return ok


def find_doc_gate():
    here = os.path.dirname(os.path.abspath(__file__))
    for p in [os.path.join(here, "..", "..", "ooxml-surgeon", "scripts", "doc_gate.py"),
              "/mnt/skills/user/ooxml-surgeon/scripts/doc_gate.py",
              "/home/claude/doc_gate.py"]:
        if os.path.exists(p):
            return os.path.abspath(p)
    return None


# ---------------------------------------------------------------- init

def extract_xml_blocks(md_text):
    blocks, cur, fence = [], [], False
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            if fence:
                if cur:
                    blocks.append("\n".join(cur))
                cur, fence = [], False
            else:
                fence = True
            continue
        if fence:
            if not s.startswith("#"):
                cur.append(line)
    return blocks


def parse_md_tables(md_text):
    out = {}
    for line in md_text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and cells[0] and cells[0] != "Name" and not set(cells[0]) <= set("-: "):
            out.setdefault(cells[0], dict(zip(["type", "length", "format", "moc", "validation"], cells[1:])))
    return out


def init(payloads, out, tables_md=None):
    text = open(payloads, encoding="utf-8").read()
    table_meta = parse_md_tables(open(tables_md, encoding="utf-8").read()) if tables_md else {}
    parser = etree.XMLParser(remove_blank_text=True, recover=False)
    messages, orgs, fields, types_by_msg, skipped = {}, [], {}, {}, 0
    for blk in extract_xml_blocks(text):
        try:
            root = etree.fromstring(blk.encode("utf-8"), parser)
        except Exception:  # noqa: BLE001
            skipped += 1
            continue
        name = local(root.tag)
        for el in root.iter():
            if not isinstance(el.tag, str):
                continue
            for k, v in el.attrib.items():
                lk = local(k)
                if lk in ("orgId", "destinationOrgId") and v and v not in orgs:
                    orgs.append(v)
                if lk == "type" and local(el.tag).lower() == "txn":
                    types_by_msg.setdefault(name, [])
                    if v not in types_by_msg[name]:
                        types_by_msg[name].append(v)
        if name in messages and len(xml_rows(root)) <= messages[name]["_rows"]:
            continue
        n_rows = len(xml_rows(root))
        tok = {"ver": "{ver}", "msgId": "{msgId}", "ts": "{ts}", "orgId": "{org}", "destinationOrgId": "{receiverOrg}"}
        for el in root.iter():
            if not isinstance(el.tag, str):
                continue
            for k in list(el.attrib):
                lk = local(k)
                if lk in tok:
                    el.attrib[k] = tok[lk]
                elif lk == "id" and local(el.tag).lower() == "txn":
                    el.attrib[k] = "{txnId}"
                elif lk == "type" and local(el.tag).lower() == "txn":
                    el.attrib[k] = "{type}"
                elif lk == "reqMsgId":
                    el.attrib[k] = "{ack:Head@msgId}" if "ack" in name.lower() else el.attrib[k]
                elif lk == "api" and "ack" in name.lower():
                    el.attrib[k] = "{api}"
        messages[name] = {"template": etree.tostring(root, encoding="unicode"), "_rows": n_rows}
    for name, m in messages.items():
        root = etree.fromstring(m["template"].encode("utf-8"), parser)
        rows = xml_rows(root)
        for (path, n, kind, _), disp in zip(rows, display_names(rows)):
            fields.setdefault(disp, table_meta.get(disp, table_meta.get(n, {k: "" for k in META})))
    for m in messages.values():
        m.pop("_rows", None)
    roles = {f"ROLE{i + 1}": {"orgId": o, "msgIdPrefix": o[:4].upper()} for i, o in enumerate(orgs)}
    ack = {k: v for k, v in messages.items() if "ack" in k.lower()}
    spec = {
        "spec": "spec-forge/1", "title": os.path.basename(payloads), "format": "xml", "ver": "1.0",
        "baseTs": dt.datetime.now().replace(hour=10, minute=0, second=0, microsecond=0).isoformat() + "+00:00",
        "roles": roles, "ids": {"msgIdLength": 35, "txnIdPrefix": "", "txnIdLength": 35},
        "correlation": [{"ack": "@reqMsgId", "equals": "Head@msgId"}, {"reply": "Txn@id", "equals": "Txn@id"}],
        "fields": fields,
        "messages": {k: v for k, v in messages.items() if k not in ack},
        "apis": [{"api": k, "section": "", "types": types_by_msg.get(k, []), "interaction": "",
                  "flows": [{"type": t, "steps": [{"id": "s1", "msg": k, "from": "", "to": ""}]}
                            for t in (types_by_msg.get(k) or [""])]}
                 for k in messages if k not in ack and not k.startswith("Resp")],
    }
    if ack:
        spec["ack"] = next(iter(ack.values()))
    with open(out, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)
    blank = sum(1 for d in fields.values() if not any(str(d.get(m, "")).strip() for m in META))
    print(f"init: {len(messages)} messages, {len(fields)} fields ({blank} without metadata), "
          f"{len(orgs)} orgIds, {skipped} blocks did not parse")
    print("Next: name roles, set from/to and replyTo per step, pair Resp messages into flows, mark "
          "type-specific elements with _types, fill or open-item every blank field, then run build.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("spec")
    b.add_argument("--out", required=True)
    b.add_argument("--no-doc-gate", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("spec")
    i = sub.add_parser("init")
    i.add_argument("payloads")
    i.add_argument("-o", "--out", required=True)
    i.add_argument("--tables")
    a = ap.parse_args()
    if a.cmd == "build":
        sys.exit(0 if build(a.spec, a.out, not a.no_doc_gate) else 1)
    if a.cmd == "check":
        sys.exit(0 if build(a.spec, None, False) else 1)
    init(a.payloads, a.out, a.tables)


if __name__ == "__main__":
    main()
