#!/usr/bin/env python3
"""Weekly updater for Market Days feed.json using Gemini Interactions API + Google Search."""

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

TAIPEI_TZ = timezone(timedelta(hours=8))
FEED_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "feed.json")


def strip_fences(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        nl = t.find("\n")
        end = t.rfind("```")
        if nl > 0 and end > nl:
            return t[nl + 1 : end].strip()
    return t


def extract_output_text(resp: dict) -> str:
    for step in reversed(resp.get("steps", [])):
        if step.get("type") == "model_output":
            parts = [c.get("text", "") for c in step.get("content", []) if c.get("type") == "text"]
            if parts:
                return "".join(parts)
    for item in reversed(resp.get("outputs", [])):
        if item.get("type") == "text" and item.get("text"):
            return item["text"]
    raise RuntimeError("No text output found in Gemini Interactions API response")


def call_gemini(api_key: str, model: str, today_str: str) -> dict:
    prompt = (
        f"今天是 {today_str}（台灣時間）。請使用 Google Search 查核最新官方行事曆與新聞，整理「美股與台股」最重要的總經行事曆與近期突發市場事件：\n"
        "1. 未來 90 天內最重要的 10~12 筆即將到來事件：FOMC 聯準會會議、美國 CPI、美國非農就業 (NFP)、美國 PCE、美股四巫日、NVIDIA 等指標財報、台灣央行理監事會議、台積電法說會／除息、台指期結算或台股封關／開紅盤。\n"
        "2. 過去 30 天內已發生的 4~6 筆重大突發事件或總經轉折（例如央行升息／降息、重大關稅或出口管制衝擊、美台股大盤單日暴跌／創高等事件）。\n"
        "請一律使用繁體中文，targetDate 必須是精準 YYYY-MM-DD 格式，id 請用穩定英文 slug（例如 macro-us-cpi-2027-0211）。"
    )

    schema = {
        "type": "object",
        "properties": {
            "summary": {"type": "string"},
            "events": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "title": {"type": "string"},
                        "targetDate": {"type": "string"},
                        "market": {"type": "string", "enum": ["US", "TW", "GLOBAL"]},
                        "kind": {"type": "string", "enum": ["MACRO", "EARNINGS", "MARKET", "BREAKING"]},
                        "impact": {"type": "string", "enum": ["HIGH", "MEDIUM", "LOW"]},
                        "isPinned": {"type": "boolean"},
                        "metrics": {"type": "string"},
                        "note": {"type": "string"},
                    },
                    "required": ["id", "title", "targetDate", "market", "kind", "impact", "metrics", "note"],
                },
            },
        },
        "required": ["summary", "events"],
    }

    body = json.dumps(
        {
            "model": model,
            "input": prompt,
            "store": False,
            "tools": [{"type": "google_search"}],
            "response_format": {
                "type": "text",
                "mime_type": "application/json",
                "schema": schema,
            },
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/interactions",
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json; charset=UTF-8",
            "x-goog-api-key": api_key,
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    raw_text = extract_output_text(data)
    return json.loads(strip_fences(raw_text))


def main() -> int:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY secret is not configured yet; skipping update cleanly.")
        return 0

    model = os.environ.get("GEMINI_MODEL", "gemini-helium").strip() or "gemini-helium"
    now = datetime.now(TAIPEI_TZ)
    today_str = now.strftime("%Y-%m-%d")
    cutoff_date = (now - timedelta(days=120)).strftime("%Y-%m-%d")

    existing_events = []
    if os.path.exists(FEED_PATH):
        with open(FEED_PATH, "r", encoding="utf-8") as f:
            existing_events = json.load(f).get("events", [])

    result = call_gemini(api_key, model, today_str)
    incoming = result.get("events", [])
    if not incoming:
        print("Gemini returned empty events list; keeping existing feed.json.")
        return 1

    # Merge incoming with recent historical events (last 120 days)
    by_id = {}
    for ev in existing_events:
        if ev.get("targetDate", "") >= cutoff_date:
            by_id[ev["id"]] = ev

    for ev in incoming:
        ev_id = ev.get("id", "").strip()
        if not ev_id or not ev.get("title") or not ev.get("targetDate"):
            continue
        by_id[ev_id] = {
            "id": ev_id,
            "title": ev["title"].strip(),
            "targetDate": ev["targetDate"][:10],
            "market": ev.get("market", "GLOBAL"),
            "kind": ev.get("kind", "MACRO"),
            "impact": ev.get("impact", "MEDIUM"),
            "isPinned": bool(ev.get("isPinned", False)),
            "source": "FEED",
            "metrics": ev.get("metrics", "").strip(),
            "note": ev.get("note", "").strip(),
            "repeatType": "NONE",
        }

    merged_events = sorted(by_id.values(), key=lambda x: x["targetDate"])
    payload = {
        "version": 1,
        "updatedAt": now.isoformat(timespec="seconds"),
        "updatedBy": f"GitHub Actions ({model})",
        "summary": result.get("summary", "").strip(),
        "events": merged_events,
    }

    with open(FEED_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"Updated feed.json successfully: {len(merged_events)} events.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
