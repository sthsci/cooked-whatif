"""
Hong Kong: UGC statistics (data.gov.hk, served by the Common Spatial Data Infrastructure as ArcGIS feature services),
read page by page. Free reuse with attribution under the data.gov.hk terms.

    python3 -I scripts/fetch_hk.py     # writes data/sources/raw/hk_*/rows.json
"""
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "sources" / "raw"
UA = "east-asia-university-ai-explorer/0.1 (open data visualisation project)"
SERVICES = {
    "hk_graduates": "ugc_rcd_1665536130540_9177",     # graduates by university x level x mode x academic programme category
    "hk_enrol_sex": "ugc_rcd_1665536366226_31862",    # enrolment by university x level x mode x sex
    "hk_enrol_origin": "ugc_rcd_1697186814214_75295", # enrolment by university x level x place of origin x mode
    "hk_enrol_field": "ugc_rcd_1697186993343_80839",  # enrolment by university x level x mode x academic programme category
}
BASE = "https://portal.csdi.gov.hk/server/rest/services/common/{}/FeatureServer/0/query"


def main():
    for name, svc in SERVICES.items():
        rows, off = [], 0
        while True:
            url = (BASE.format(svc) + f"?where=1%3D1&outFields=*&returnGeometry=false&f=json&orderByFields=OBJECTID"
                   f"&resultOffset={off}&resultRecordCount=2000")
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                d = json.loads(r.read())
            feats = d.get("features", [])
            rows += [f["attributes"] for f in feats]
            if not feats or not d.get("exceededTransferLimit"):
                break
            off += len(feats)
            time.sleep(1)
        out = RAW / name
        out.mkdir(parents=True, exist_ok=True)
        for p in out.glob("page_*.json"):
            p.unlink()
        (out / "rows.json").write_text(json.dumps(rows, ensure_ascii=False))
        print(name, len(rows), "rows")


if __name__ == "__main__":
    main()
