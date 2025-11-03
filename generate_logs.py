"""
generate_logs.py

Creates a folder structure for multiple log system aggregators and generates
sample error and debug logs for each component.

Folder layout created:
logs/
  └── <component>/
        └── bin/
            ├── error/
            │    └── error.log
            └── debug/
                 └── debug.log

Each error.log contains timestamped ERROR lines with error codes like 400, 505.
Each debug.log contains timestamped DEBUG lines containing the suggested fix
and referencing the timestamp+error-code they address.

Usage:
    python generate_logs.py

Config at top of file:
- COMPONENTS: list of components to create
- ENTRIES_PER_FILE: how many lines per error/debug file (default 50)
"""

import os
import random
from datetime import datetime, timedelta

# ----------------------------
# CONFIG
OUTPUT_ROOT = "logs"        # root output folder
COMPONENTS = [
    "system",
    "voice",
    "data_structure",   # databases / SQL / query logs
    "notifier",
    "service",
    "library",
    "registrar",
    "trunk",
    "call_processing"
]
ENTRIES_PER_FILE = 50      # number of lines in each error/debug file (adjustable)
TIME_START = datetime.now() - timedelta(minutes=120)  # base time for logs
# Error codes and simple descriptions
ERROR_CODES = [
    ("400", "Bad Request"),
    ("401", "Unauthorized"),
    ("403", "Forbidden"),
    ("404", "Not Found"),
    ("408", "Request Timeout"),
    ("500", "Internal Server Error"),
    ("502", "Bad Gateway"),
    ("503", "Service Unavailable"),
    ("505", "HTTP Version Not Supported"),
    ("E_CONN", "Connection Lost"),
    ("E_DB_TIMEOUT", "DB connection timeout"),
    ("E_DEADLOCK", "Deadlock detected")
]

# Mapping from error code -> example debug/fix template
FIX_TEMPLATES = {
    "400": "Check client payload & validation logic; return proper schema errors.",
    "401": "Verify authentication token flow; refresh tokens or reissue login.",
    "403": "Check ACLs and permissions for the resource and user role mapping.",
    "404": "Validate routing rules & API endpoint; fix path or add redirect.",
    "408": "Investigate slow upstream calls; increase timeout buffer or retry.",
    "500": "Inspect application logs & stacktrace; restart service if unrecoverable.",
    "502": "Check gateway/back-end connectivity; failover to backup upstream.",
    "503": "Scale service replicas or restart unhealthy pods/instances.",
    "505": "Validate HTTP client/server versions; force compatible protocol.",
    "E_CONN": "Check network interfaces, firewall rules, and cable/links.",
    "E_DB_TIMEOUT": "Increase DB pool size or optimize slow queries; restart DB node.",
    "E_DEADLOCK": "Review transaction isolation and retries; apply query fixes."
}
# ----------------------------

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def iso_ts(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

def generate_component_logs(component, entries=ENTRIES_PER_FILE, start_time=TIME_START):
    comp_root = os.path.join(OUTPUT_ROOT, component, "bin")
    error_dir = os.path.join(comp_root, "error")
    debug_dir = os.path.join(comp_root, "debug")
    ensure_dir(error_dir)
    ensure_dir(debug_dir)

    error_file_path = os.path.join(error_dir, "error.log")
    debug_file_path = os.path.join(debug_dir, "debug.log")

    # We'll link debug entries to recent error entries by storing some generated errors
    generated_errors = []

    time_cursor = start_time
    with open(error_file_path, "w", encoding="utf-8") as errf:
        for i in range(entries):
            # increment time by random small delta
            time_cursor += timedelta(seconds=random.randint(5, 90))
            ts = iso_ts(time_cursor)

            code, desc = random.choice(ERROR_CODES)
            # For more realistic distribution, let some components use specific errors more
            if component == "data_structure" and random.random() < 0.4:
                code = random.choice(["E_DB_TIMEOUT", "E_DEADLOCK", "408"])
            if component == "network" and random.random() < 0.4:
                code = random.choice(["E_CONN", "502", "503"])
            if component == "voice" and random.random() < 0.3:
                code = random.choice(["404", "408", "E_CONN"])

            # message examples per component can vary
            message = f"{ts} ERROR [{component}] Code:{code} - {desc} - context: sample_event_{i}"
            errf.write(message + "\n")

            # store minimal meta so debug can reference it
            generated_errors.append({
                "ts": ts,
                "code": code,
                "message": desc,
                "event_id": f"{component}-{i}"
            })

    # create debug file that references errors with fixes
    with open(debug_file_path, "w", encoding="utf-8") as dbgf:
        # we'll craft one debug entry per error, but sometimes add multiple debug lines for one error
        for e in generated_errors:
            # debug timestamp a few seconds after the error
            debug_ts_dt = datetime.strptime(e["ts"], "%Y-%m-%dT%H:%M:%S.%fZ") + timedelta(seconds=random.randint(1,30))
            debug_ts = iso_ts(debug_ts_dt)

            code = e["code"]
            fix = FIX_TEMPLATES.get(code, "Investigate and consult runbook; escalate if required.")
            debug_message = (f"{debug_ts} DEBUG [{component}] Fix for Code:{code} (error_ts:{e['ts']}) - "
                             f"{fix} -- referenced_event:{e['event_id']}")
            dbgf.write(debug_message + "\n")

        # Add some additional generic debug info lines
        for j in range(max(0, entries//10)):
            debug_ts_dt = time_cursor + timedelta(seconds=random.randint(60, 600))
            debug_ts = iso_ts(debug_ts_dt)
            dbgf.write(f"{debug_ts} DEBUG [{component}] Routine maintenance log - health ok\n")

    return error_file_path, debug_file_path

def main():
    print("Creating logs in folder:", OUTPUT_ROOT)
    ensure_dir(OUTPUT_ROOT)

    # If you want a different number per component, change here.
    per_component_entries = ENTRIES_PER_FILE

    created_files = []
    for comp in COMPONENTS:
        # normalize naming: map 'data_structure' to 'database' in message if needed
        error_path, debug_path = generate_component_logs(comp, entries=per_component_entries)
        created_files.append((error_path, debug_path))
        print(f"  - Created component '{comp}':")
        print(f"      error -> {error_path}")
        print(f"      debug -> {debug_path}")

    print("\nDone. Generated files for components:")
    for e,d in created_files:
        print("  ", e, "|", d)

if __name__ == "__main__":
    main()
