import json
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
INPUT_FILE = DATA_DIR / "tdx_stops.json"
OUTPUT_FILE = DATA_DIR / "draft_plans.json"
TZ_TW = timezone(timedelta(hours=8))


def call_groq(prompt: str, api_key: str) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": "你是繁體中文旅遊方案整理助手，語氣簡潔清楚，不虛構營業時間或價格保證。"},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.4,
    }
    req = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"].strip()


def call_gemini(prompt: str, api_key: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"請用繁體中文簡潔回答，不要虛構價格保證或代訂資訊：\n{prompt}"}
                ]
            }
        ]
    }
    req = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        candidates = body.get("candidates", [])
        parts = candidates[0]["content"]["parts"]
        return parts[0]["text"].strip()


def generate_summary_with_fallback(theme: str, stops: list[dict]) -> tuple[str, str]:
    spot_names = "、".join(s.get("name", "") for s in stops if s.get("name"))
    prompt = (
        f"主題：{theme}\n"
        f"候選地點：{spot_names}\n"
        "請寫出一段約 50–80 字的方案摘要，說明適合什麼樣的出遊節奏，並提醒資訊需人工查核。"
    )

    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    # 1. 主模型嘗試 Groq
    if groq_key:
        try:
            text = call_groq(prompt, groq_key)
            if text:
                return text, "Groq (主模型)"
        except Exception as exc:
            print(f"[備援觸發] Groq 呼叫失敗，改試 Gemini：{exc}")

    # 2. 備援模型嘗試 Gemini
    if gemini_key:
        try:
            text = call_gemini(prompt, gemini_key)
            if text:
                return text, "Gemini (備援模型)"
        except Exception as exc:
            print(f"[備援觸發] Gemini 呼叫失敗，改用本地規則摘要：{exc}")

    # 3. 尚未設定金鑰或雙模型皆不可用時的本地安全摘要
    fallback_summary = (
        f"以「{spot_names}」串聯的{theme}方案初稿，"
        "適合安排半日至一日輕鬆走訪；實際開放時間與路線請以官方資訊與人工查核為準。"
    )
    return fallback_summary, "Local Rule Fallback（尚未設定 Groq / Gemini 金鑰）"


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"找不到輸入檔：{INPUT_FILE}，請先執行 pipeline/fetch_tdx_spots.py")

    source_data = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    stops = source_data.get("stops", [])
    now_iso = datetime.now(TZ_TW).isoformat(timespec="seconds")
    theme = "半日慢走與城市探索"

    summary, generator_used = generate_summary_with_fallback(theme, stops)

    draft_payload = {
        "project": "去哪玩",
        "stage": "draft_for_human_review",
        "mvp_scope": {
            "booking": False,
            "payment": False,
            "lowest_price_guarantee": False,
            "login_required": False,
        },
        "generated_at": now_iso,
        "generator_used": generator_used,
        "plans": [
            {
                "plan_id": "draft-001",
                "theme": theme,
                "area": "台北市",
                "summary": summary,
                "verified_by": "human_review_pending",
                "stops": stops,
            }
        ],
    }

    OUTPUT_FILE.write_text(
        json.dumps(draft_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"已完成：{OUTPUT_FILE}（產出方式：{generator_used}，景點數：{len(stops)}）")


if __name__ == "__main__":
    try:
        main()
    except URLError as exc:
        print(f"網路連線問題：{exc}")