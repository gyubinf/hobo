"""홍보톡톡 디자인 MCP 서버: 카드뉴스·포스터 HTML 생성 (Streamable HTTP, 포트 8000, 경로 /mcp)

외부 API 키가 필요 없어요.
환경 변수
- MCP_API_KEY (선택): 값을 넣으면 요청 헤더 x-api-key 가 같아야만 호출할 수 있음
"""

import os

import cards
import uvicorn
from mcp.server.fastmcp import FastMCP
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

MCP_API_KEY = os.environ.get("MCP_API_KEY", "")

mcp = FastMCP("hobo-design", stateless_http=True, json_response=True)


@mcp.tool()
def list_card_styles(category: str = "") -> dict:
    """카드뉴스 디자인 스타일 목록. category(음식점/소품샵/디저트)를 주면 그 업종의 3가지 스타일만,
    비우면 전체를 돌려준다. default가 true인 것이 기본 스타일이다."""
    return cards.list_styles(category or None)


@mcp.tool()
def make_card_news(category: str, style: str, store_name: str, area: str, cards_text: list[dict]) -> dict:
    """카드뉴스 4장짜리 HTML을 만든다.
    - category: 음식점 / 소품샵 / 디저트
    - style: list_card_styles의 style 값 (모르면 빈 문자열 → 업종 기본 스타일)
    - store_name: 가게 이름, area: 동네 이름(예: 성수동)
    - cards_text: 4개 항목. 각 항목은 {"title": 큰 문구(줄바꿈은 \\n), "sub": 작은 문구 한 줄, "photo": 사진 구도}
    돌려준 filename과 html을 그대로 파일로 저장해 사용자에게 내보내면 된다."""
    return cards.render(category, style, store_name, area, cards_text)


@mcp.tool()
def list_poster_layouts() -> list:
    """포스터 구성(레이아웃) 5종 목록: basic(기본), photo(사진 강조), menu(메뉴판), coupon(쿠폰), event(이벤트).
    색감·글꼴은 list_card_styles의 스타일을 함께 고른다."""
    return cards.list_poster_layouts()


@mcp.tool()
def make_poster(category: str, style: str, store_name: str, area: str, headline: str, sub: str,
                details: list[str], photo: str, cta: str, eyebrow: str = "", footer: str = "",
                layout: str = "basic") -> dict:
    """A4 세로 홍보 포스터 HTML을 만든다 (이미지 저장 버튼, A4 인쇄 버튼 포함).
    - category, style, store_name, area: make_card_news와 같음 (style을 모르면 빈 문자열)
    - layout: basic / photo / menu / coupon / event (list_poster_layouts 참고, 모르면 basic)
    - eyebrow: 맨 위 작은 문구. event 레이아웃에서는 크게 보이니 날짜·기간을 넣어 (예: "12.20 ~ 12.25")
    - headline: 가장 큰 문구 (줄바꿈은 \\n). coupon 레이아웃에서는 혜택 문구 (예: "아메리카노\\n1+1")
    - sub: 부제 한 줄. coupon에서는 사용 조건 (예: "이 쿠폰을 보여 주세요")
    - details: 정보 최대 4줄. menu 레이아웃은 "메뉴: 가격" 형식으로 최대 6줄.
      사용자가 말하지 않은 가격·기간은 넣지 말고 "[가격]"처럼 빈칸으로
    - photo: 사진 자리에 적을 사진 구도, cta: 행동 유도 버튼 문구
    - footer: 맨 아래 문구 (비우면 "가게 이름 · #동네")
    돌려준 filename과 html을 그대로 파일로 저장해 사용자에게 내보내면 된다."""
    return cards.render_poster(category, style, store_name, area, eyebrow, headline, sub, details,
                               photo, cta, footer, layout)


async def check_key(request: Request, call_next):
    if request.url.path == "/health":
        return JSONResponse({"ok": True})
    if MCP_API_KEY and request.headers.get("x-api-key") != MCP_API_KEY:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    return await call_next(request)


app = mcp.streamable_http_app()
app.add_middleware(BaseHTTPMiddleware, dispatch=check_key)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
