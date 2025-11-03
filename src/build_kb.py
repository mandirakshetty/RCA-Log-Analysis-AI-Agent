# src/build_kb.py
import json, os

OUT = "data/kb.json"
KB = [
    {"id":"KB01","error":"500 Internal Server Error","fix":"Restart API service, clear cache, check DB pool","version":"v2.1"},
    {"id":"KB02","error":"E_DB_TIMEOUT","fix":"Increase DB connection pool and optimize long queries","version":"v3.0"},
    {"id":"KB03","error":"E_DEADLOCK","fix":"Add retry logic and optimize transaction boundaries","version":"v2.8"},
    {"id":"KB04","error":"502 Bad Gateway","fix":"Failover to backup upstream or restart gateway","version":"v2.5"},
    {"id":"KB05","error":"503 Service Unavailable","fix":"Scale replicas / investigate resource pressure","version":"v3.5"},
    {"id":"KB06","error":"404 Not Found","fix":"Fix route mapping or add missing route","version":"v2.4"},
    {"id":"KB07","error":"401 Unauthorized","fix":"Check auth token issuance & refresh flow","version":"v1.3"},
    {"id":"KB08","error":"400 Bad Request","fix":"Validate client payload and add schema checks","version":"v1.2"},
    {"id":"KB09","error":"E_CONN","fix":"Investigate network path, firewall rules, and NICs","version":"v1.5"},
    {"id":"KB10","error":"408 Request Timeout","fix":"Tune timeouts and retry policy for upstream calls","version":"v2.0"},
    {"id":"KB11","error":"TLS handshake failure","fix":"Rotate/update certificates and restart TLS service","version":"v1.9"},
    {"id":"KB12","error":"High latency detected","fix":"Check slow downstream service and rediscover routes","version":"v2.2"},
    {"id":"KB13","error":"Query timeout","fix":"Add proper indexing or rewrite the slow query","version":"v2.7"},
    {"id":"KB14","error":"Disk usage high","fix":"Clean logs, rotate files and increase disk size","version":"v1.6"},
    {"id":"KB15","error":"Memory leak","fix":"Restart service and analyze heap dumps; patch leak","version":"v3.1"},
    {"id":"KB16","error":"Rate limit exceeded","fix":"Throttle clients or increase rate-limits for trusted clients","version":"v2.0"},
    {"id":"KB17","error":"Service dependency failure","fix":"Restart dependency service or re-route traffic","version":"v3.3"},
    {"id":"KB18","error":"Config mismatch","fix":"Sync configuration from repo and redeploy","version":"v2.9"},
    {"id":"KB19","error":"Authentication DB down","fix":"Failover DB or restore from standby; check replication","version":"v3.2"},
    {"id":"KB20","error":"Call processing error","fix":"Restart call handler service; check trunk connectivity","version":"v1.8"}
]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fo:
    json.dump(KB, fo, indent=2, ensure_ascii=False)
print(f"[build_kb] Wrote {len(KB)} entries to {OUT}")
