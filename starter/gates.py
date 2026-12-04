from datetime import datetime
from duckdb import DuckDBPyConnection
from lib.clock import parse_utc
from lib.db import compare_groups, compare_orders
from lib.silver_rules import group_by_key
from lib.types import DedupResult, Event, GateResult


def validate_envelope(raw: object) -> str | None:
    if not isinstance(raw, dict) or raw.get("op") not in ("c", "u"): return "BAD_OP"
    after=raw.get("after")
    if not isinstance(after,dict): return "MISSING_AFTER"
    source=raw.get("source")
    if not isinstance(source,dict): return "MISSING_SOURCE"
    if not isinstance(after.get("order_id"),str) or not after["order_id"].strip(): return "EMPTY_ORDER_ID"
    seq=source.get("source_seq")
    if type(seq) is not int or not 0 <= seq < 2**63: return "BAD_SOURCE_SEQ"
    try:
        parse_utc(after.get("event_at")); parse_utc(raw.get("ingest_ts"))
    except (ValueError, TypeError): return "BAD_TIMESTAMP"
    if not isinstance(raw.get("ingest_id"),str) or not raw["ingest_id"].strip(): return "BAD_INGEST_ID"
    return None


def deduplicate(events: list[Event]) -> DedupResult:
    groups=group_by_key(events); kept=[]; replay=[]; quarantined=[]
    for key in sorted(groups):
        group=sorted(groups[key],key=lambda e:(e.ingest_ts,e.ingest_id))
        if len({e.payload for e in group})>1: quarantined.extend(e.ingest_id for e in group)
        else:
            kept.append(group[0]); replay.extend(e.ingest_id for e in group[1:])
    return DedupResult(sorted(kept,key=lambda e:(e.order_id,e.source_seq)),sorted(replay),sorted(quarantined))


def reconcile(con: DuckDBPyConnection, candidate_id: str, cutoff: datetime) -> GateResult:
    upstream_hold, silver_count, diffs=compare_groups(con,candidate_id,cutoff)
    if upstream_hold: return GateResult("HOLD","UPSTREAM_HOLD",diffs,[])
    if not silver_count: return GateResult("HOLD","EMPTY_SILVER",diffs,[])
    orders=compare_orders(con,candidate_id,cutoff)
    if diffs or orders: return GateResult("HOLD","GROUP_MISMATCH",diffs,orders)
    return GateResult("PUBLISH","RECONCILED",[],[])
