from pathlib import Path
import json
import os
import re
import ssl
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
import certifi

TZ_TW = timezone(timedelta(hours=8))
SSL_CTX = ssl.create_default_context(cafile=certifi.where())

CLASS_MAP = {
    "1": "自然風景", "2": "休閒農業", "3": "溫泉", "4": "文化古蹟",
    "5": "生態教育", "6": "觀光工廠", "7": "商圈市集", "8": "宗教寺廟",
    "9": "藝術展館", "10": "森林遊樂區", "11": "國家公園", "12": "海岸海灣",
    "13": "湖泊潭池", "14": "步道登山", "15": "主題樂園", "16": "森林與自然景觀"
}

TARGET_CITIES = [
    ("Keelung", "基隆市"),
    ("Tainan", "臺南市"),
]

def load_env_file(path_str: str):
    p = Path(path_str)
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v

def get_tdx_token(client_id: str, client_secret: str) -> str:
    url = "https://tdx.transportdata.tw/auth/realms/TDXConnect/protocol/openid-connect/token"
    data = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=20, context=SSL_CTX) as resp:
        return json.loads(resp.read().decode("utf-8"))["access_token"]

def fetch_json(url: str, token: str):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/json;odata.metadata=none",
        "User-Agent": "Mozilla/5.0",
    })
    with urllib.request.urlopen(req, timeout=30, context=SSL_CTX) as resp:
        return json.loads(resp.read().decode("utf-8"))

def clean_text(val) -> str:
    if not val:
        return ""
    s = re.sub(r"<[^>]+>", " ", str(val))
    return re.sub(r"\s+", " ", s).strip()

def extract_city_area(item: dict, default_city: str):
    pa = item.get("PostalAddress") if isinstance(item.get("PostalAddress"), dict) else {}
    city = clean_text(pa.get("City") or item.get("City")) or default_city
    town = clean_text(pa.get("Town") or item.get("Town"))
    street = clean_text(pa.get("StreetAddress") or item.get("Address"))

    if not city and street:
        m = re.match(r"^([\u4e00-\u9fa5]{2,3}[市縣])", street)
        if m:
            city = m.group(1)

    if city and town:
        area = f"{city}{town}"
    elif street:
        area = street
    elif city:
        area = city
    else:
        area = default_city
    return city, area

def normalize_category(raw) -> str:
    if isinstance(raw, list) and raw:
        raw = raw[0]
    s = clean_text(raw)
    return CLASS_MAP.get(s, s) if s else "16"

def parse_fee(raw_ticket, full_desc: str):
    txt = clean_text(raw_ticket)
    if not txt:
        if any(k in full_desc for k in ["免門票", "免費參觀", "免費入園", "自由參觀"]):
            txt = "免門票／戶外公共空間"
        else:
            txt = "依現場公告為準"

    nums = [int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", txt)]
    valid_nums = [n for n in nums if 0 <= n <= 5000]
    if "免門票" in txt or "免費" in txt:
        return 0, "free", txt
    if valid_nums:
        est = min(valid_nums)
        tier = "free" if est == 0 else ("under_500" if est <= 500 else "over_500")
        return est, tier, f"{txt}（參考金額約 {est} 元）"
    return None, "unknown", txt

def main():
    for env_candidate in [".env", "pipeline/.env", "../.env"]:
        load_env_file(env_candidate)

    token = get_tdx_token(os.getenv("TDX_CLIENT_ID", "").strip(), os.getenv("TDX_CLIENT_SECRET", "").strip())
    now_iso = datetime.now(TZ_TW).isoformat(timespec="seconds")
    stops = []
    seen = set()

    for city_en, city_zh in TARGET_CITIES:
        filter_q = urllib.parse.quote(f"PostalAddress/City eq '{city_zh}'")
        url = f"https://tdx.transportdata.tw/api/tourism/service/odata/V2/Tourism/Attraction?%24filter={filter_q}&%24top=60"
        raw_items = fetch_json(url, token)
        if isinstance(raw_items, dict) and "value" in raw_items:
            raw_items = raw_items["value"]

        count = 0
        for item in raw_items:
            name = clean_text(item.get("ScenicSpotName") or item.get("AttractionName") or item.get("Name"))
            if not name or name in seen:
                continue
            seen.add(name)

            full_desc = clean_text(item.get("DescriptionDetail") or item.get("Description"))
            short_desc = full_desc if len(full_desc) <= 95 else full_desc[:95].rstrip() + "…"
            city, area = extract_city_area(item, city_zh)
            cat = normalize_category(item.get("Class1") or item.get("Class2") or item.get("Class"))
            est_cost, budget_tier, fee_info = parse_fee(item.get("TicketInfo") or item.get("FeeInfo"), full_desc)
            open_time = clean_text(item.get("OpenTime")) or "依現場及官方公告為準"
            maps_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(f'{name} {area}')}"

            stops.append({
                "order": len(stops) + 1,
                "name": name,
                "city": city,
                "category": cat,
                "area": area,
                "description": short_desc,
                "full_description": full_desc,
                "open_time": open_time,
                "budget_tier": budget_tier,
                "estimated_cost": est_cost,
                "fee_info": fee_info,
                "source": "TDX 政府開放資料 (API)",
                "queried_at": now_iso,
                "verified_by": "human_review_pending",
                "google_maps_url": maps_url,
            })
            count += 1
        print(f"Fetched {count} spots for {city_zh} ({city_en})")

    Path("data").mkdir(parents=True, exist_ok=True)
    payload = {
        "project": "WHERE TO GO 去哪玩",
        "source_mode": "TDX 政府開放資料 (API) - 基隆市＆臺南市",
        "generated_at": now_iso,
        "stops": stops,
    }
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    Path("data/tdx_stops.json").write_text(text, encoding="utf-8")
    Path("data/draft_plans.json").write_text(text, encoding="utf-8")
    print(f"Done! Total {len(stops)} spots saved to data/tdx_stops.json and data/draft_plans.json.")

if __name__ == "__main__":
    main()