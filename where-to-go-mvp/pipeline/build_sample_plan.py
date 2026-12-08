import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import quote

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_FILE = DATA_DIR / "sample_plans.json"
TZ_TW = timezone(timedelta(hours=8))


def build_google_maps_url(name: str, area: str = "") -> str:
    query = quote(f"{name} {area}".strip())
    return f"https://www.google.com/maps/search/?api=1&query={query}"


def create_stop(
    order: int,
    name: str,
    category: str,
    area: str,
    source: str,
    verified_by: str = "human_review_pending",
) -> dict:
    now_iso = datetime.now(TZ_TW).isoformat(timespec="seconds")
    return {
        "order": order,
        "name": name,
        "category": category,
        "source": source,
        "queried_at": now_iso,
        "verified_by": verified_by,
        "google_maps_url": build_google_maps_url(name, area),
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "project": "去哪玩",
        "mvp_scope": {
            "booking": False,
            "payment": False,
            "lowest_price_guarantee": False,
            "login_required": False,
        },
        "plans": [
            {
                "plan_id": "plan-001",
                "theme": "半日慢走與老街小吃",
                "area": "台北市／大稻埕",
                "summary": "以步行串聯老街建築與在地小吃，適合不想趕行程、只求半日輕鬆散步的組合。",
                "stops": [
                    create_stop(
                        order=1,
                        name="迪化街一段",
                        category="街區散步",
                        area="台北",
                        source="TDX 政府開放資料",
                        verified_by="human_review_pending",
                    ),
                    create_stop(
                        order=2,
                        name="永樂市場",
                        category="在地小吃",
                        area="台北",
                        source="TDX 政府開放資料",
                        verified_by="human_review_pending",
                    ),
                ],
            }
        ],
    }
    OUTPUT_FILE.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"已更新：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()