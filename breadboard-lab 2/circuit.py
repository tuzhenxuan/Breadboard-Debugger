"""Connectivity checks for user-confirmed terminals, not electrical measurements."""
import re
from collections import defaultdict, deque


def node(hole, split_rails=True):
    hole = str(hole).upper().strip()
    m = re.fullmatch(r"([A-J])(\d{1,2})", hole)
    if m and 1 <= int(m[2]) <= 30:
        return ("LEFT" if m[1] <= "E" else "RIGHT") + m[2].lstrip("0")
    m = re.fullmatch(r"(L\+|L-|R\+|R-)(\d{1,2})", hole)
    if m and 1 <= int(m[2]) <= 30:
        return m[1] + ("TOP" if int(m[2]) <= 15 else "BOTTOM") if split_rails else m[1]
    raise ValueError(f"Invalid hole {hole!r}. Use A1–J30 or L+1/L-1/R+1/R-1 through 30.")


def check_circuit(payload):
    components = payload.get("components", [])
    reference = payload.get("reference", {})
    split = bool(payload.get("splitRails", True))
    issues, pending = [], []
    ids = [str(c.get("id", "")) for c in components]
    if not all(ids) or len(ids) != len(set(ids)):
        raise ValueError("Every component must have a unique nonempty ID.")
    graph = defaultdict(list)
    expected = {str(c["id"]): c for c in reference.get("components", [])}
    confirmed = {}
    for c in components:
        pins = c.get("pins", [])
        if not c.get("confirmed") or len(pins) < 2 or any(not p.get("hole") for p in pins):
            pending.append(c["id"])
            continue
        nodes = [node(p["hole"], split) for p in pins]
        confirmed[c["id"]] = (c, nodes)
        kind = str(c.get("kind", "")).lower()
        if kind in {"wire", "jumper"}:
            if len(nodes) != 2:
                raise ValueError("A jumper must have exactly two terminals.")
            a, b = nodes
            graph[a].append((b, c["id"]))
            graph[b].append((a, c["id"]))
        if kind in {"resistor", "led", "diode", "led/diode", "capacitor"} and len(set(nodes)) == 1:
            issues.append({"id": c["id"], "type": "bypassed", "message": "Both terminals are in the same connected breadboard strip; this component is bypassed."})
        if c["id"] in expected:
            exp = expected[c["id"]]
            epins = exp.get("pins", [])
            if len(epins) != len(pins):
                issues.append({"id": c["id"], "type": "wrong_connection", "message": "Terminal count differs from the reference circuit."})
                continue
            enodes = [node(p["hole"], split) for p in epins]
            # LEDs, diodes, capacitors, ICs and Arduino terminals preserve pin identity.
            unordered = kind in {"wire", "jumper", "resistor"}
            matches = sorted(nodes) == sorted(enodes) if unordered else all(
                n == node(next((q["hole"] for q in epins if q.get("name") == p.get("name")), ""), split)
                for p, n in zip(pins, nodes)
            )
            if not matches:
                target = ", ".join(f"{p.get('name', '?')} at {p['hole']}" for p in epins)
                issues.append({"id": c["id"], "type": "wrong_connection", "message": f"Wrong connection relative to reference. Expected {target}."})
            if str(exp.get("kind", "")).lower() != kind:
                issues.append({"id": c["id"], "type": "wrong_component", "message": "Component type differs from the reference."})
    power = reference.get("power", {})
    if power.get("vcc") and power.get("gnd"):
        start, end = node(power["vcc"], split), node(power["gnd"], split)
        queue, prev = deque([start]), {start: None}
        while queue and end not in prev:
            a = queue.popleft()
            for b, wid in graph[a]:
                if b not in prev:
                    prev[b] = (a, wid)
                    queue.append(b)
        if end in prev:
            path, cursor = [], end
            while prev[cursor] is not None:
                cursor, wid = prev[cursor]
                path.append(wid)
            if not path:
                issues.append({"id": None, "type": "short", "message": "Supply and ground are assigned to the same internally connected strip."})
            for wid in path:
                issues.append({"id": wid, "type": "short", "message": "Possible supply-to-ground short: this jumper is on a confirmed conductive path between VCC and GND. Verify with power off."})
    for cid in expected:
        if cid not in confirmed:
            issues.append({"id": cid, "type": "missing", "message": "Reference component is missing or its terminals have not been confirmed."})
    complete = not pending and bool(confirmed)
    has_reference = bool(expected) and bool(power.get("vcc")) and bool(power.get("gnd"))
    return {"issues": issues, "pending": pending, "confirmed": len(confirmed),
            "status": "issues" if issues else "checked" if complete and has_reference else "incomplete",
            "note": "Visual connectivity only. Hidden contact, resistor values, power state and failed parts are not measured. Reference checks compare equivalent strips in the specified layout."}
