"""홍보톡톡 디자인 MCP 서버 (Streamable HTTP, 포트 8000, 경로 /mcp)

- 카드뉴스·포스터·홍보 알림 캘린더(.ics)를 만들고, 바로 열 수 있는 링크(view_url / download_url)를 돌려준다.
- 링크에 내용이 압축되어 들어 있어 서버에 아무것도 저장하지 않는다(재시작해도 링크 유지).
- 외부 API 키가 필요 없다.

환경 변수
- PUBLIC_BASE_URL (선택): 링크 앞부분. 비우면 요청 헤더(Host)로 자동 계산
- MCP_API_KEY (선택): 값을 넣으면 /mcp 요청 헤더 x-api-key 가 같아야만 호출 가능 (링크 열기는 제외)
"""

import base64
import json
import os
import zlib
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote

import cards
import uvicorn
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, Response

MCP_API_KEY = os.environ.get("MCP_API_KEY", "")
PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")
# GitHub Pages 뷰어 주소 (index.html). 이 값이 있으면 링크가 이 주소로 만들어진다.
VIEWER_URL = os.environ.get("VIEWER_URL", "https://gyubinf.github.io/hobo/")
KST = timezone(timedelta(hours=9))

mcp = FastMCP("hobo-design", stateless_http=True, json_response=True, host="0.0.0.0",
              transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))


# ---------- 링크 만들기 ----------
def _pack(obj: dict) -> str:
    raw = zlib.compress(json.dumps(obj, ensure_ascii=False).encode("utf-8"), 9)
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def _unpack(s: str) -> dict:
    raw = base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
    return json.loads(zlib.decompress(raw).decode("utf-8"))


def _base_url(ctx: Context | None) -> str:
    if PUBLIC_BASE_URL:
        return PUBLIC_BASE_URL
    try:
        req = ctx.request_context.request
        h = req.headers
        host = h.get("x-forwarded-host") or h.get("host")
        proto = h.get("x-forwarded-proto") or ("http" if host and host.startswith(("localhost", "127.")) else "https")
        return f"{proto}://{host}"
    except Exception:
        return ""


def _link(ctx, kind: str, payload: dict) -> str:
    if VIEWER_URL:
        return f"{VIEWER_URL}#{kind}={_pack(payload)}"
    return f"{_base_url(ctx)}/v/{kind}?d={_pack(payload)}"


# ---------- 입력 정리 (모델이 형식을 조금 다르게 줘도 받아들이기) ----------
def _norm_cards(cards_text) -> list[dict]:
    if isinstance(cards_text, str):
        try:
            cards_text = json.loads(cards_text)
        except Exception:
            cards_text = [line for line in cards_text.split("\n") if line.strip()]
    out = []
    for c in cards_text or []:
        if isinstance(c, str):
            parts = [p.strip() for p in c.split("|")]
            parts += [""] * 3
            out.append({"title": parts[0], "sub": parts[1], "photo": parts[2]})
        elif isinstance(c, dict):
            g = lambda *ks: next((str(c[k]) for k in ks if c.get(k)), "")  # noqa: E731
            out.append({
                "title": g("title", "큰 문구", "큰문구", "heading", "headline", "main"),
                "sub": g("sub", "작은 문구", "작은문구", "subtitle", "description", "text"),
                "photo": g("photo", "사진 구도", "사진구도", "image", "사진"),
            })
    return out[:4]


def _cat(category) -> str:
    c = str(category or "")
    for k in ("음식점", "소품샵", "디저트"):
        if k in c:
            return k
    if any(w in c for w in ("카페", "베이커리", "케이크", "빵")):
        return "디저트"
    if any(w in c for w in ("소품", "잡화", "문구", "편집숍", "공방")):
        return "소품샵"
    return "음식점"


# ---------- 카드뉴스 ----------
@mcp.tool()
def list_card_styles(category: str | None = None) -> dict:
    """카드뉴스·포스터 공통 색감 스타일 목록. category(음식점/소품샵/디저트)를 주면 그 업종의 3가지만,
    비우면 전체를 돌려준다. default가 true인 것이 기본 스타일이다."""
    return cards.list_styles(category or None)


@mcp.tool()
def make_card_news(category: str, cards_text: list | str, store_name: str | None = None, area: str | None = None,
                   style: str | None = None, ctx: Context = None) -> dict:
    """카드뉴스 4장을 만들고 바로 열 수 있는 링크(view_url)를 돌려준다. 링크를 사용자에게 그대로 전달하면 된다.
    - category: 음식점 / 소품샵 / 디저트
    - style: list_card_styles의 style 값 (모르면 빈 문자열 → 업종 기본 스타일)
    - store_name: 가게 이름, area: 동네 이름(예: 성수동)
    - cards_text: 정확히 4개. 각 항목은 {"title": 큰 문구(줄바꿈은 \\n), "sub": 작은 문구 한 줄, "photo": 사진 구도}
    링크를 열면 카드 4장이 보이고 "4장 모두 이미지로 저장" 버튼으로 PNG를 받을 수 있다."""
    category, style, store_name, area = _cat(category), style or "", store_name or "우리 가게", area or ""
    cs = _norm_cards(cards_text)
    if not any(c["title"] for c in cs):
        return {"ok": False, "error": "cards_text에 title(큰 문구)이 비어 있어요. 4장의 title/sub/photo를 채워 다시 불러 주세요."}
    payload = {"c": category, "s": style, "n": store_name, "a": area, "t": cs}
    r = cards.render(category, style, store_name, area, cs)
    return {"ok": True, "style_name": r["style_name"], "view_url": _link(ctx, "card", payload),
            "cards": [c["title"].replace("\n", " ") for c in cs]}


# ---------- 포스터 ----------
@mcp.tool()
def list_poster_layouts() -> list:
    """포스터 구성(레이아웃) 5종 목록: basic(기본), photo(사진 강조), menu(메뉴판), coupon(쿠폰), event(이벤트).
    색감·글꼴은 list_card_styles의 스타일을 함께 고른다."""
    return cards.list_poster_layouts()


@mcp.tool()
def make_poster(category: str, headline: str, store_name: str | None = None, area: str | None = None,
                sub: str | None = None, details: list | str | None = None, photo: str | None = None,
                cta: str | None = None, eyebrow: str | None = None, footer: str | None = None,
                layout: str | None = None, style: str | None = None, ctx: Context = None) -> dict:
    """A4 세로 홍보 포스터를 만들고 바로 열 수 있는 링크(view_url)를 돌려준다 (이미지 저장·A4 인쇄 버튼 포함).
    - category, style, store_name, area: make_card_news와 같음 (style을 모르면 빈 문자열)
    - layout: basic / photo / menu / coupon / event (모르면 basic)
    - eyebrow: 맨 위 작은 문구. event 레이아웃에서는 크게 보이니 날짜·기간을 넣어 (예: "12.20 ~ 12.25")
    - headline: 가장 큰 문구 (줄바꿈은 \\n). coupon 레이아웃에서는 혜택 문구 (예: "아메리카노\\n1+1")
    - sub: 부제 한 줄. coupon에서는 사용 조건 (예: "이 쿠폰을 보여 주세요")
    - details: 정보 최대 4줄. menu 레이아웃은 "메뉴: 가격" 형식으로 최대 6줄.
      사용자가 말하지 않은 가격·기간은 넣지 말고 "[가격]"처럼 빈칸으로
    - photo: 사진 자리에 적을 사진 구도, cta: 행동 유도 버튼 문구
    - footer: 맨 아래 문구 (비우면 "가게 이름 · #동네")"""
    category, style, layout = _cat(category), style or "", layout or "basic"
    store_name, area, sub, photo = store_name or "우리 가게", area or "", sub or "", photo or "대표 사진"
    cta, eyebrow, footer, headline = cta or "지금 방문하세요", eyebrow or "", footer or "", headline or ""
    if isinstance(details, str):
        details = [d for d in details.split("\n") if d.strip()]
    payload = {"c": category, "s": style, "n": store_name, "a": area, "e": eyebrow, "h": headline, "u": sub,
               "d": details or [], "p": photo, "x": cta, "f": footer, "l": layout}
    r = cards.render_poster(category, style, store_name, area, eyebrow, headline, sub, details or [],
                            photo, cta, footer, layout)
    return {"ok": True, "layout_name": r["layout_name"], "style_name": r["style_name"],
            "view_url": _link(ctx, "poster", payload)}


# ---------- 홍보 알림 캘린더 ----------
DAY = {"월": 0, "화": 1, "수": 2, "목": 3, "금": 4, "토": 5, "일": 6,
       "MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}
RRDAY = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
KDAY = ["월", "화", "수", "목", "금", "토", "일"]


def _hm(t: str) -> tuple[int, int]:
    t = (t or "10:00").replace("시", ":").replace("분", "").replace(" ", "")
    h, _, m = t.partition(":")
    return int(h or 10), int(m or 0)


def _ics(store_name: str, events: list[dict]) -> str:
    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//hongbo-toktok//KO", "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH", f"X-WR-CALNAME:홍보톡톡 {store_name}",
             "BEGIN:VTIMEZONE", "TZID:Asia/Seoul", "BEGIN:STANDARD", "DTSTART:19700101T000000",
             "TZOFFSETFROM:+0900", "TZOFFSETTO:+0900", "TZNAME:KST", "END:STANDARD", "END:VTIMEZONE"]
    for i, e in enumerate(events):
        start = e["start"]
        end = start + timedelta(minutes=30)
        lines += ["BEGIN:VEVENT", f"UID:hongbo-{start:%Y%m%dT%H%M}-{i}@hongbo-toktok", f"DTSTAMP:{now}",
                  f"DTSTART;TZID=Asia/Seoul:{start:%Y%m%dT%H%M%S}", f"DTEND;TZID=Asia/Seoul:{end:%Y%m%dT%H%M%S}",
                  f"SUMMARY:{e['title']}", f"DESCRIPTION:{e['desc']}"]
        if e.get("rrule"):
            lines.append(f"RRULE:{e['rrule']}")
        lines += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{e['title']}", "TRIGGER:PT0M", "END:VALARM",
                  "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def _build_events(weekly_days, weekly_time, launch_date, launch_menu, launch_time, today: date) -> list[dict]:
    events = []
    days = [DAY[d.strip()[:1] if d.strip()[:1] in DAY else d.strip().upper()[:2]]
            for d in (weekly_days or []) if d and (d.strip()[:1] in DAY or d.strip().upper()[:2] in DAY)]
    if days:
        h, m = _hm(weekly_time)
        first = min((today + timedelta(days=(d - today.weekday()) % 7)) for d in days)
        byday = ",".join(RRDAY[d] for d in sorted(set(days)))
        events.append({"start": datetime(first.year, first.month, first.day, h, m),
                       "title": "[홍보톡톡] 오늘은 홍보하는 날",
                       "desc": "가게 소식 한 줄만 홍보톡톡에 보내 주세요!",
                       "rrule": f"FREQ=WEEKLY;BYDAY={byday}",
                       "label": f"매주 {'·'.join(KDAY[d] for d in sorted(set(days)))} {h:02d}:{m:02d}"})
    if launch_date:
        ld = date.fromisoformat(launch_date)
        h, m = _hm(launch_time)
        menu = launch_menu or "신메뉴"
        for off, name in [(-7, "예고 홍보"), (0, "출시 홍보"), (7, "후기 요청 홍보")]:
            d = ld + timedelta(days=off)
            events.append({"start": datetime(d.year, d.month, d.day, h, m),
                           "title": f"[홍보톡톡] {menu} {name}",
                           "desc": f"{menu} {name} 날이에요. 홍보톡톡에 소식 한 줄을 보내 주세요!",
                           "label": f"{d:%Y-%m-%d}({KDAY[d.weekday()]}) {h:02d}:{m:02d}"})
    return events


@mcp.tool()
def make_calendar(store_name: str | None = None, weekly_days: list | str | None = None, weekly_time: str | None = None,
                  launch_date: str | None = None, launch_menu: str | None = None, launch_time: str | None = None,
                  ctx: Context = None) -> dict:
    """홍보 알림 캘린더(.ics)를 만들고 내려받기 링크(download_url)를 돌려준다. 날짜 계산은 서버가 한다.
    - 정기 루틴: weekly_days에 요일 목록(예: ["화", "금"]), weekly_time에 시각("10:00")
    - 신메뉴·이벤트 사전 알림: launch_date에 "YYYY-MM-DD", launch_menu에 메뉴 이름 → D-7 예고, D-day 출시, D+7 후기 요청 3개
    - 둘 다 넣어도 된다. 모든 일정은 시작 시각에 알림이 울린다(Asia/Seoul).
    돌려준 schedule 목록과 download_url을 사용자에게 그대로 보여 주면 된다."""
    store_name, weekly_time, launch_time = store_name or "우리 가게", weekly_time or "10:00", launch_time or "10:00"
    launch_date, launch_menu = launch_date or "", launch_menu or ""
    if isinstance(weekly_days, str):
        weekly_days = [d for d in weekly_days.replace(",", " ").replace("·", " ").split() if d]
    try:
        events = _build_events(weekly_days, weekly_time, launch_date, launch_menu, launch_time,
                               datetime.now(KST).date())
    except Exception as e:  # 잘못된 날짜·시간
        return {"ok": False, "error": f"날짜나 시간 형식을 확인해 주세요 (예: 2026-12-15, 10:00). ({e})"}
    if not events:
        return {"ok": False, "error": "weekly_days 또는 launch_date 중 하나는 있어야 해요."}
    payload = {"n": store_name, "w": weekly_days or [], "wt": weekly_time, "ld": launch_date,
               "lm": launch_menu, "lt": launch_time, "td": datetime.now(KST).date().isoformat()}
    return {"ok": True, "download_url": _link(ctx, "ics", payload),
            "schedule": [f"{e['label']} · {e['title']}" for e in events]}


# ---------- 링크 열기 (GET) ----------
@mcp.custom_route("/v/card", methods=["GET"])
async def view_card(request: Request):
    try:
        p = _unpack(request.query_params["d"])
        return HTMLResponse(cards.render(p["c"], p["s"], p["n"], p["a"], p["t"])["html"])
    except Exception:
        return HTMLResponse("<h3>링크가 올바르지 않아요.</h3>", status_code=400)


@mcp.custom_route("/v/poster", methods=["GET"])
async def view_poster(request: Request):
    try:
        p = _unpack(request.query_params["d"])
        return HTMLResponse(cards.render_poster(p["c"], p["s"], p["n"], p["a"], p["e"], p["h"], p["u"], p["d"],
                                                p["p"], p["x"], p["f"], p["l"])["html"])
    except Exception:
        return HTMLResponse("<h3>링크가 올바르지 않아요.</h3>", status_code=400)


@mcp.custom_route("/v/ics", methods=["GET"])
async def view_ics(request: Request):
    try:
        p = _unpack(request.query_params["d"])
        events = _build_events(p["w"], p["wt"], p["ld"], p["lm"], p["lt"], date.fromisoformat(p["td"]))
        body = _ics(p["n"], events)
        name = quote(f"홍보알림_{p['n']}.ics")
        return Response(body, media_type="text/calendar; charset=utf-8",
                        headers={"Content-Disposition": f"attachment; filename=\"hongbo.ics\"; filename*=UTF-8''{name}"})
    except Exception:
        return HTMLResponse("<h3>링크가 올바르지 않아요.</h3>", status_code=400)


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request):
    return JSONResponse({"ok": True})


async def check_key(request: Request, call_next):
    if MCP_API_KEY and request.url.path.startswith("/mcp") and request.headers.get("x-api-key") != MCP_API_KEY:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    return await call_next(request)


app = mcp.streamable_http_app()
app.add_middleware(BaseHTTPMiddleware, dispatch=check_key)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
