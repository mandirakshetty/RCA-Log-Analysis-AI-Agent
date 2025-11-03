# src/normalize_logs.py
import os, re, json
from datetime import datetime

LOG_ROOT = "logs"
OUT_FILE = "data/events.jsonl"

# regex patterns
ts_iso_re = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z")
ts_simple_re = re.compile(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})")
code_re = re.compile(r"\b(Code:)?(?P<code>E_[A-Z_]+|\d{3})\b", re.I)
ref_re = re.compile(r"referenced_event[:=]?\s*(?P<eid>[\w\-\_]+)", re.I)

def parse_line(line):
    L = line.strip()
    ts = None
    m = ts_iso_re.search(L)
    if m:
        ts = m.group(0)
    else:
        m2 = ts_simple_re.search(L)
        if m2:
            ts = datetime.strptime(m2.group(1), "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%dT%H:%M:%S")+"Z"
    code = None
    cm = code_re.search(L)
    if cm:
        code = cm.group("code")
    ref = None
    rm = ref_re.search(L)
    if rm:
        ref = rm.group("eid")
    severity = "INFO"
    if "ERROR" in L.upper(): severity = "ERROR"
    elif "WARN" in L.upper(): severity = "WARN"
    elif "DEBUG" in L.upper(): severity = "DEBUG"
    # try to capture short desc after '-' or ' - '
    desc = None
    if " - " in L:
        desc = L.split(" - ",1)[1].strip()
    return {"timestamp_utc": ts, "parsed_message": desc, "error_code": code, "severity": severity, "raw_message": L, "reference_event_id": ref}

def normalize(log_root=LOG_ROOT, out=OUT_FILE):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    events = []
    idx = 0
    # iterate components folders
    for comp in sorted(os.listdir(log_root)):
        comp_bin = os.path.join(log_root, comp, "bin")
        if not os.path.isdir(comp_bin):
            continue
        for log_type in ("error","debug"):
            dirp = os.path.join(comp_bin, log_type)
            if not os.path.isdir(dirp):
                continue
            for fname in sorted(os.listdir(dirp)):
                if not fname.endswith(".log"):
                    continue
                fpath = os.path.join(dirp, fname)
                with open(fpath, "r", encoding="utf-8", errors="ignore") as fh:
                    for ln in fh:
                        if not ln.strip():
                            continue
                        parsed = parse_line(ln)
                        evt = {
                            "event_id": f"{comp}-{log_type}-{idx}",
                            "component": comp,
                            "log_type": log_type,
                            "timestamp_utc": parsed["timestamp_utc"],
                            "raw_message": parsed["raw_message"],
                            "parsed_message": parsed["parsed_message"],
                            "error_code": parsed["error_code"],
                            "severity": parsed["severity"],
                            "reference_event_id": parsed["reference_event_id"]
                        }
                        events.append(evt)
                        idx += 1
    with open(out, "w", encoding="utf-8") as fo:
        for e in events:
            fo.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"[normalize_logs] Wrote {len(events)} events to {out}")

if __name__ == "__main__":
    normalize()
