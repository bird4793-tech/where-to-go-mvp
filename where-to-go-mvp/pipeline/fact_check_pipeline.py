from pathlib import Path
import json, os, re, ssl, urllib.request
from datetime import datetime, timezone, timedelta
import certifi

TZ_TW = timezone(timedelta(hours=8))
SSL_CTX = ssl.create_default_context(cafile=certifi.where())

CITY_MAP = {
    "太平山":"宜蘭縣","龜山島":"宜蘭縣","冬山河":"宜蘭縣","棲蘭":"宜蘭縣","明池":"宜蘭縣","羅東":"宜蘭縣","礁溪":"宜蘭縣","蘇澳":"宜蘭縣",
    "滿月圓":"新北市","內洞":"新北市","野柳":"新北市","九份":"新北市","平溪":"新北市","淡水":"新北市","烏來":"新北市","三峽":"新北市","瑞芳":"新北市","貢寮":"新北市","金山":"新北市",
    "陽明山":"臺北市","故宮":"臺北市","北投":"臺北市","貓空":"臺北市","大稻埕":"臺北市","士林":"臺北市","信義區":"臺北市","中正紀念堂":"臺北市",
    "拉拉山":"桃園市","大溪":"桃園市","石門水庫":"桃園市","小烏來":"桃園市","角板山":"桃園市","復興區":"桃園市",
    "觀霧":"新竹縣","司馬庫斯":"新竹縣","內灣":"新竹縣","尖石":"新竹縣","五峰":"新竹縣","北埔":"新竹縣",
    "雪霸":"苗栗縣","南庄":"苗栗縣","三義":"苗栗縣","大湖":"苗栗縣","泰安":"苗栗縣","通霄":"苗栗縣",
    "大雪山":"臺中市","武陵":"臺中市","八仙山":"臺中市","高美濕地":"臺中市","谷關":"臺中市","和平區":"臺中市","東勢":"臺中市",
    "合歡山":"南投縣","日月潭":"南投縣","溪頭":"南投縣","奧萬大":"南投縣","清境":"南投縣","杉林溪":"南投縣","埔里":"南投縣","魚池":"南投縣","仁愛鄉":"南投縣","信義鄉":"南投縣","竹山":"南投縣",
    "八卦山":"彰化縣","鹿港":"彰化縣","田尾":"彰化縣","王功":"彰化縣","古坑":"雲林縣","草嶺":"雲林縣","北港":"雲林縣",
    "阿里山":"嘉義縣","奮起湖":"嘉義縣","故宮南院":"嘉義縣","曾文水庫":"嘉義縣","梅山":"嘉義縣","竹崎":"嘉義縣","東石":"嘉義縣","布袋":"嘉義縣",
    "七股":"臺南市","安平":"臺南市","關子嶺":"臺南市","奇美博物館":"臺南市","四草":"臺南市","北門":"臺南市",
    "藤枝":"高雄市","茂林":"高雄市","旗津":"高雄市","駁二":"高雄市","佛光山":"高雄市","美濃":"高雄市","六龜":"高雄市","桃源區":"高雄市","田寮":"高雄市",
    "墾丁":"屏東縣","雙流":"屏東縣","小琉球":"屏東縣","大鵬灣":"屏東縣","霧台":"屏東縣","恆春":"屏東縣","滿州":"屏東縣","車城":"屏東縣","獅子鄉":"屏東縣",
    "知本":"臺東縣","三仙台":"臺東縣","池上":"臺東縣","鹿野":"臺東縣","蘭嶼":"臺東縣","綠島":"臺東縣","卑南":"臺東縣","太麻里":"臺東縣","成功鎮":"臺東縣",
    "太魯閣":"花蓮縣","七星潭":"花蓮縣","池南":"花蓮縣","富源":"花蓮縣","瑞穗":"花蓮縣","鯉魚潭":"花蓮縣","秀林鄉":"花蓮縣","壽豐":"花蓮縣","光復":"花蓮縣","玉里":"花蓮縣",
    "澎湖":"澎湖縣","七美":"澎湖縣","望安":"澎湖縣","馬公":"澎湖縣","金門":"金門縣","烈嶼":"金門縣","馬祖":"連江縣","南竿":"連江縣","北竿":"連江縣"
}

def load_env(path_str):
    p = Path(path_str)
    if p.exists():
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

def call_llm(sys_p, usr_p):
    key = (os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY") or "").strip()
    if not key:
        return None
    base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    payload = json.dumps({
        "model": os.getenv("LLM_MODEL", "gpt-4o-mini"),
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": sys_p}, {"role": "user", "content": usr_p}]
    }).encode("utf-8")
    req = urllib.request.Request(f"{base}/chat/completions", data=payload, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=25, context=SSL_CTX) as r:
            return json.loads(json.loads(r.read().decode("utf-8"))["choices"][0]["message"]["content"])
    except Exception:
        return None

def main():
    for f in [".env", "pipeline/.env", "../.env"]:
        load_env(f)
    src = Path("data/draft_plans.json")
    data = json.loads(src.read_text(encoding="utf-8"))
    now = datetime.now(TZ_TW).isoformat(timespec="seconds")

    # Process 1: 去重與格式清洗
    seen, stops = set(), []
    for s in data.get("stops", []):
        key = re.sub(r"\s+", "", s.get("name", ""))
        if not key or key in seen:
            continue
        seen.add(key)
        for k in ["description", "full_description", "fee_info", "open_time"]:
            v = str(s.get(k) or "").replace("&nbsp;", " ").replace("&amp;", "&").strip()
            s[k] = "依現場公告為準" if "????" in v else v
        stops.append(s)
    for i, s in enumerate(stops, 1):
        s["order"] = i

    # Process 2 & 3: 挑錯稽核與自動勘誤
    sys_p = '你是台灣旅遊事實查核員，檢查矛盾或過時資訊，回傳JSON：{"is_suspect":bool,"issues":["問題"],"suggested_city":"縣市或空字串","suggested_fee":"票價或空字串"}'
    suspect_cnt = fixed_cnt = llm_cnt = 0

    for s in stops:
        issues, sug = [], {}
        name, city, area = s.get("name", ""), s.get("city", ""), s.get("area", "")
        desc = s.get("full_description") or s.get("description") or ""
        fee, cost, otime = s.get("fee_info", ""), s.get("estimated_cost"), s.get("open_time", "")

        if not city or area in ("", "台灣"):
            issues.append("缺少明確縣市與行政區資訊")
        if any(k in desc for k in ["全票", "門票", "收費站", "清潔費", "入園費", "票價", "售票"]) and ("免門票" in fee or "依現場公告" in fee or cost == 0):
            issues.append("內文提及門票或收費站，但費用欄位未標明需購票入園")
        if len(desc) < 40:
            issues.append("景點簡介字數過短（不足 40 字）")
        if not otime:
            issues.append("開放時間欄位為空值")
        if any(k in desc for k in ["休園中", "無限期停業", "已拆除", "暫停開放", "封閉中"]):
            issues.append("內文含休園或封閉關鍵字，疑似為暫停開放資訊")

        if llm_cnt < 15:
            res = call_llm(sys_p, json.dumps({"name": name, "area": area, "desc": desc[:350], "fee": fee, "open": otime}, ensure_ascii=False))
            if res:
                llm_cnt += 1
                if res.get("is_suspect"):
                    issues.extend(res.get("issues", []))
                sug = res

        issues = list(dict.fromkeys(issues))
        if not issues:
            s["verified_by"] = "verified_clean"
            continue

        suspect_cnt += 1
        fixed, unresolved = False, []

        if any("缺少明確縣市" in i for i in issues):
            c = sug.get("suggested_city", "").strip()
            if not c:
                m = re.search(r"([臺台]北市|新北市|桃園市|[臺台]中市|[臺台]南市|高雄市|基隆市|新竹[市縣]|嘉義[市縣]|苗栗縣|彰化縣|南投縣|雲林縣|屏東縣|宜蘭縣|花蓮縣|[臺台]東縣|澎湖縣|金門縣|連江縣)", f"{name} {desc}")
                c = m.group(1).replace("台", "臺") if m else ""
            if not c:
                c = next((v for k, v in CITY_MAP.items() if k in name or k in desc), "")
            if c:
                s["city"] = s["area"] = c
                s["google_maps_url"] = f"https://www.google.com/maps/search/?api=1&query={name}%20{c}"
                fixed = True
            else:
                unresolved.append("缺少明確縣市（自動推論無果，待人工確認）")

        if any("費用欄位未標明" in i for i in issues):
            s["fee_info"] = sug.get("suggested_fee") or "需購票入園／依現場公告票價為準（AI 勘誤修正）"
            s["budget_tier"] = "under_500"
            fixed = True

        if any("開放時間欄位為空值" in i for i in issues):
            s["open_time"] = "依現場及官方公告為準（AI 補全提醒）"
            fixed = True

        for i in issues:
            if not any(k in i for k in ["缺少明確縣市", "費用欄位未標明", "開放時間欄位為空值"]):
                unresolved.append(i)

        s["audit_notes"] = issues
        s["queried_at"] = now
        if fixed and not unresolved:
            s["verified_by"] = "ai_auto_corrected"
            fixed_cnt += 1
        elif fixed:
            s["verified_by"] = "partially_corrected_review_needed"
            fixed_cnt += 1
        else:
            s["verified_by"] = "human_review_required"

    clean_cnt = sum(1 for s in stops if s["verified_by"] == "verified_clean")
    human_cnt = sum(1 for s in stops if "review_needed" in s["verified_by"] or "human_review" in s["verified_by"])
    data["pipeline_version"] = data.get("pipeline_version", 1) + 1
    data["generated_at"] = now
    data["fact_check_summary"] = {"total": len(stops), "clean": clean_cnt, "suspects": suspect_cnt, "auto_corrected": fixed_cnt, "human_review": human_cnt}
    data["stops"] = stops

    out = json.dumps(data, ensure_ascii=False, indent=2)
    src.write_text(out, encoding="utf-8")
    Path("data/tdx_stops.json").write_text(out, encoding="utf-8")

    rep = [f"# 去哪玩（WHERE TO GO）事實查核演算法執行報告（v{data['pipeline_version']}）", f"- 執行時間：{now}", f"- 總筆數：{len(stops)}｜通過無誤：{clean_cnt}｜偵測異常：{suspect_cnt}｜自動勘誤：{fixed_cnt}｜待人工複核：{human_cnt}\n"]
    for s in [x for x in stops if x.get("audit_notes")][:15]:
        rep.append(f"### {s['order']}. {s['name']}（`{s['verified_by']}`）\n- 地區：{s['area']}｜費用：{s['fee_info']}\n- 稽核發現：{'；'.join(s['audit_notes'])}")
    Path("data/fact_check_report.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"完成！總計 {len(stops)} 筆｜無誤 {clean_cnt} 筆｜偵測異常 {suspect_cnt} 筆｜自動修正 {fixed_cnt} 筆｜待人工複核 {human_cnt} 筆")

if __name__ == "__main__":
    main()
