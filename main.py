"""Build an offline incident evidence timeline without discarding the original clock."""
from datetime import datetime,timedelta,timezone

def evaluate(data):
    clocks=data["offset_correction_seconds"]
    seen=set()
    normalized=[]
    pending=[]
    for record in data["events"]:
        source=record["source"]
        key=(source,record["id"])
        if key in seen:
            raise ValueError("Duplicate source record")
        seen.add(key)
        row=dict(record)
        stamp=datetime.fromisoformat(row["time"])
        if stamp.utcoffset() is None or source not in clocks:
            pending.append({**row,"reason":"uncalibrated_clock"})
            continue
        instant=stamp.astimezone(timezone.utc)+timedelta(seconds=clocks[source])
        normalized.append({**row,"utc":instant.isoformat(timespec="seconds")})
    normalized.sort(key=lambda row:(row["utc"],row["source"],row["id"]))
    cases={}
    for row in normalized:
        case=cases.setdefault(row["incident"],{"sources":[],"evidence":[]})
        case["evidence"].append(row)
        if row["source"] not in case["sources"]:
            case["sources"].append(row["source"])
    for case in cases.values():
        case["correlation"]="multiple_sources" if len(case["sources"])>=2 else "single_source"
    return {"incidents":cases,"needs_clock_review":pending}

if __name__=="__main__":
    import argparse
    import json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample",nargs="?",type=Path,default=Path(__file__).with_name("样例数据.json"))
    print(json.dumps(evaluate(json.loads(parser.parse_args().sample.read_text(encoding="utf-8"))),
        ensure_ascii=False,indent=2))
