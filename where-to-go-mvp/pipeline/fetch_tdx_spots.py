import json
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_FILE = DATA_DIR / "tdx_stops.json"
TZ_TW = timezone(timedelta(hours=8))

TDX_TOKEN_URL = "https://tdx.transportdata.tw/auth/realms/TDXConnect/protocol/openid-connect/token"
TDX_SCENIC_URL = "https://tdx.transportdata.tw/api/basic/v2/Tourism/ScenicSpot/Taipei?$top=10&$format=JSON"


def build_google_maps_url(name: str, area: str = "台北") -> str:
    query = quote(f"{name} {area}".strip())
    return f"https://www.google.com/maps/search/?api=1&query={query}"


def get_tdx_access_token() -> str | None:
    client_id = os.environ.get("TDX_CLIENT_ID")
    client_secret = os.environ.get("TDX_CLIENT_SECRET")
    if not client_id or not client_secret:
        return None

    body = urlencode(
        {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        }
    ).encode("utf-8")
    req = Request(
        TDX_TOKEN_URL,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data.get("access_token")


def fetch_raw_spots() -> tuple[list[dict], str]:
    token = get_tdx_access_token()
    if token:
        req = Request(
            TDX_SCENIC_URL,
            headers={"Authorization": f"Bearer {token}"},
            method="GET",
        )
        with urlopen(req, timeout=15) as resp:
            raw_items = json.loads(resp.read().decode("utf-8"))
        normalized = []
        for item in raw_items:
            name = item.get("ScenicSpotName") or item.get("Name") or "未命名景點"
            address = item.get("Address") or "台北"
            normalized.append(
                {
                    "name": name,
                    "category": item.get("Class1") or "觀光景點",
                    "area": address[:6] if address else "台北",
                    "source": "TDX 政府開放資料 (API)",
                }
            )
        return normalized, "TDX 政府開放資料 (API)"

    fallback_items = [
        {
            "name": "大稻埕碼頭貨櫃市集",
            "category": "河岸散步",
            "area": "台北市大同區",
            "source": "TDX 模擬測試資料（尚未設定 TDX 金鑰）",
        },
        {
            "name": "松山文創園區",
            "category": "藝文空間",
            "area": "台北市信義區",
            "source": "TDX 模擬測試資料（尚未設定 TDX 金鑰）",
        },
        {
            "name": "剝皮寮歷史街區",
            "category": "老街文化",
            "area": "台北市萬華區",
            "source": "TDX 模擬測試資料（尚未設定 TDX 金鑰）",
        },
    ]
    return fallback_items, "TDX 模擬測試資料（尚未設定 TDX 金鑰）"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    raw_spots, source_label = fetch_raw_spots()
    now_iso = datetime.now(TZ_TW).isoformat(timespec="seconds")

    stops = []
    for idx, spot in enumerate(raw_spots, start=1):
        stops.append(
            {
                "order": idx,
                "name": spot["name"],
                "category": spot["category"],
                "area": spot["area"],
                "source": spot["source"],
                "queried_at": now_iso,
                "verified_by": "human_review_pending",
                "google_maps_url": build_google_maps_url(spot["name"], "台北"),
            }
        )

    output_payload = {
        "project": "去哪玩",
        "source_mode": source_label,
        "generated_at": now_iso,
        "stops": stops,
    }
    OUTPUT_FILE.write_text(
        json.dumps(output_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"已完成：{OUTPUT_FILE}（共 {len(stops)} 筆，來源：{source_label}）")


if __name__ == "__main__":
    try:
        main()
    except URLError as exc:
        print(f"網路請求發生問題：{exc}")