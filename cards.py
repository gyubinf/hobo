"""홍보톡톡 카드뉴스 템플릿: 업종 3종 x 스타일 3종 = 9가지 디자인"""

import json
from html import escape

STYLES = {
    "음식점": {
        "warm": {"name": "따뜻한 집밥", "desc": "주황빛 따뜻한 색감, 사진을 크게 보여 주는 구성",
                 "bg": "#FFF3E6", "fg": "#3B1F0E", "accent": "#E8590C", "font": "Gowun Dodum", "layout": "split"},
        "bold": {"name": "강렬한 메뉴판", "desc": "검정 배경에 노란 포인트, 굵은 글씨로 눈에 띄게",
                 "bg": "#1F1F1F", "fg": "#FFFFFF", "accent": "#FFD43B", "font": "Black Han Sans", "layout": "band"},
        "retro": {"name": "레트로 분식", "desc": "크림색 바탕에 빨강·초록, 옛날 간판 느낌 테두리",
                  "bg": "#FFF8DC", "fg": "#C92A2A", "accent": "#2B8A3E", "font": "Do Hyeon", "layout": "frame"},
    },
    "소품샵": {
        "minimal": {"name": "미니멀 화이트", "desc": "여백 많은 흰 바탕, 왼쪽 정렬의 깔끔한 구성",
                    "bg": "#FAFAF7", "fg": "#333333", "accent": "#A68A64", "font": "Noto Sans KR", "layout": "left"},
        "pastel": {"name": "파스텔 다꾸", "desc": "연보라·핑크 파스텔, 스티커 같은 귀여운 제목",
                   "bg": "#EEF2FF", "fg": "#5B4B8A", "accent": "#F783AC", "font": "Jua", "layout": "bubble"},
        "vintage": {"name": "빈티지 감성", "desc": "베이지·브라운 톤, 명조체와 액자 테두리",
                    "bg": "#EFE6D8", "fg": "#5C4033", "accent": "#8C6A4F", "font": "Gowun Batang", "layout": "frame"},
    },
    "디저트": {
        "lovely": {"name": "러블리 핑크", "desc": "연핑크 바탕, 동글동글 귀여운 제목",
                   "bg": "#FFF0F3", "fg": "#4A2C2A", "accent": "#E64980", "font": "Jua", "layout": "bubble"},
        "modern": {"name": "모던 카페", "desc": "오트밀·브라운 톤, 군더더기 없는 카페 감성",
                   "bg": "#F4F1EC", "fg": "#2B2B2B", "accent": "#6B4F3A", "font": "Noto Sans KR", "layout": "left"},
        "season": {"name": "시즌 이벤트", "desc": "짙은 초록에 살구색 포인트, 연말·명절 이벤트용",
                   "bg": "#1B4332", "fg": "#FFFFFF", "accent": "#FFD8A8", "font": "Do Hyeon", "layout": "band"},
    },
}

DEFAULT = {"음식점": "warm", "소품샵": "minimal", "디저트": "lovely"}

FONT_URL = {
    "Gowun Dodum": "Gowun+Dodum",
    "Black Han Sans": "Black+Han+Sans",
    "Do Hyeon": "Do+Hyeon",
    "Noto Sans KR": "Noto+Sans+KR:wght@300;700;900",
    "Jua": "Jua",
    "Gowun Batang": "Gowun+Batang:wght@400;700",
}

BASE_CSS = """
*{box-sizing:border-box}
body{margin:0;background:#e9e9e9;font-family:'{font}','Apple SD Gothic Neo','Malgun Gothic',sans-serif}
.card{position:relative;width:min(94vw,540px);aspect-ratio:1/1;margin:16px auto;background:{bg};color:{fg};
  display:flex;flex-direction:column;padding:8%;border-radius:14px;overflow:hidden}
.no{font-size:14px;opacity:.65;letter-spacing:.05em}
.big{font-size:clamp(28px,8vw,46px);font-weight:900;line-height:1.25;margin:auto 0 12px;word-break:keep-all}
.sub{font-size:clamp(15px,4vw,20px);line-height:1.5;word-break:keep-all}
.photo{margin:16px 0 auto;border:2px dashed {accent};border-radius:10px;padding:12px;font-size:14px;opacity:.9}
.tag{font-size:14px;color:{accent};font-weight:700;margin-top:10px}
"""

LAYOUT_CSS = {
    # 사진 자리를 위쪽에 크게
    "split": """
.card{padding:0}
.card .photo{order:-1;margin:0;height:46%;border:none;border-bottom:3px dashed {accent};border-radius:0;
  display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.04)}
.card .no{position:absolute;top:14px;right:18px}
.card .big,.card .sub,.card .tag{padding:0 8%}
.card .big{margin:6% 0 8px}
.card .tag{margin:auto 0 7%}
""",
    # 위쪽 색 띠
    "band": """
.card{padding:0}
.card .no{background:{accent};color:{bg};opacity:1;font-weight:700;padding:14px 8%;font-size:15px}
.card .big{padding:0 8%;text-align:center}
.card .sub{padding:0 8%;text-align:center}
.card .photo{margin:18px 8% auto}
.card .tag{padding:0 8% 7%;text-align:center}
""",
    # 액자 테두리
    "frame": """
.card::before{content:"";position:absolute;inset:4%;border:3px double {accent};border-radius:6px;pointer-events:none}
.card{text-align:center}
.card .big{margin-top:auto}
""",
    # 왼쪽 정렬 + 포인트 막대
    "left": """
.card .big{font-weight:700;border-left:6px solid {accent};padding-left:16px}
.card .sub{font-weight:300;padding-left:22px}
.card .photo{border-style:solid;border-width:1px}
""",
    # 스티커처럼 감싼 제목
    "bubble": """
.card{text-align:center;align-items:center}
.card .big{font-size:clamp(22px,6vw,34px);background:{accent};color:#fff;padding:12px 22px;border-radius:28px;display:inline-block;
  box-shadow:4px 4px 0 rgba(0,0,0,.12)}
.card .photo{width:100%}
.card::after{content:"✦  ✧  ✦";position:absolute;top:5%;right:7%;color:{accent};font-size:18px}
""",
}


def list_styles(category: str | None = None) -> dict:
    cats = [category] if category in STYLES else list(STYLES)
    return {
        c: [
            {"style": key, "name": s["name"], "description": s["desc"], "default": key == DEFAULT[c]}
            for key, s in STYLES[c].items()
        ]
        for c in cats
    }


def _fill(css: str, s: dict) -> str:
    return (css.replace("{bg}", s["bg"]).replace("{fg}", s["fg"])
            .replace("{accent}", s["accent"]).replace("{font}", s["font"]))


def render(category: str, style: str, store_name: str, area: str, cards: list[dict]) -> dict:
    if category not in STYLES:
        raise ValueError("category는 음식점, 소품샵, 디저트 중 하나여야 해요.")
    if style not in STYLES[category]:
        style = DEFAULT[category]
    s = STYLES[category][style]
    cards = (list(cards) + [{}] * 4)[:4]

    sections = []
    for i, c in enumerate(cards, 1):
        title = escape(str(c.get("title", ""))).replace("\\n", "<br>").replace("\n", "<br>")
        sub = escape(str(c.get("sub", "")))
        photo = escape(str(c.get("photo", "가게 사진")))
        sections.append(
            f'<div class="item"><section class="card"><div class="no">{i}/4</div>'
            f'<div class="big">{title}</div><div class="sub">{sub}</div>'
            f'<div class="photo">📷 {photo}</div>'
            f'<div class="tag">{escape(store_name)} · #{escape(area)}</div></section>'
            f'<button class="btn sub-btn" onclick="saveEl(this.previousElementSibling,base+\'_{i}\',1080)">⬇ {i}장 이미지 저장</button></div>'
        )

    css = _fill(BASE_CSS + LAYOUT_CSS[s["layout"]], s) + TOOLS_CSS
    base = f"카드뉴스_{store_name}".replace("'", "")
    toolbar = ('<div class="toolbar"><button class="btn sub-btn" onclick="toggleEdit(this)">✏️ 글자 수정</button>'
               '<button class="btn sub-btn" onclick="cutout()">✂️ 누끼</button>'
               '<select class="btn sub-btn fontsel" onchange="setFont(this.value)" aria-label="글씨체">'
               '<option value="">🔤 글씨체: 기본</option><option value="Do Hyeon">도현 (굵고 또렷)</option>'
               '<option value="Black Han Sans">검은고딕 (아주 굵게)</option><option value="Jua">주아 (동글동글)</option>'
               '<option value="Gaegu">개구 (손글씨 귀엽게)</option><option value="Nanum Pen Script">나눔펜 (손글씨)</option>'
               '<option value="Gowun Dodum">고운돋움 (부드럽게)</option><option value="Sunflower">해바라기 (깔끔)</option>'
               '<option value="Noto Sans KR">본고딕 (기본 고딕)</option><option value="Gowun Batang">고운바탕 (명조)</option>'
               '<option value="Nanum Myeongjo">나눔명조 (고급스럽게)</option></select>'
               '<button class="btn" onclick="saveAll(\'.card\',base,1080)">⬇ 4장 모두 이미지로 저장</button>'
               '<div class="hint">📷 칸을 눌러 사진 넣기 → ✂️ 누끼로 배경 지우기 · 1080×1080 PNG로 저장 · 아이폰은 이미지가 열리면 길게 눌러 저장</div></div>')
    html = (
        '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(store_name)} 카드뉴스</title>'
        f'<link href="https://fonts.googleapis.com/css2?family={FONT_URL[s["font"]]}&display=swap" rel="stylesheet">'
        f"<style>{css}</style>{DOWNLOAD_JS}<script>const base={json.dumps(base, ensure_ascii=False)};</script>"
        f"</head><body>{toolbar}{''.join(sections)}</body></html>"
    )
    return {
        "filename": f"카드뉴스_{store_name}_{s['name'].replace(' ', '')}.html",
        "style_name": s["name"],
        "html": html,
    }


TOOLS_CSS = """
.toolbar{position:sticky;top:0;z-index:10;display:flex;gap:8px;justify-content:center;flex-wrap:wrap;padding:10px;
  background:rgba(255,255,255,.92);backdrop-filter:blur(6px);box-shadow:0 1px 6px rgba(0,0,0,.08);font-family:'Apple SD Gothic Neo','Malgun Gothic',sans-serif}
.btn{border:0;border-radius:999px;padding:10px 16px;font-size:14px;font-weight:700;cursor:pointer;background:#222;color:#fff}
.btn.sub-btn{background:#fff;color:#222;border:1px solid #ccc}
.item{width:min(94vw,540px);margin:0 auto 8px;text-align:center}
.item .btn{margin:4px 0 18px}
.hint{width:100%;text-align:center;font-size:12px;color:#666}
.fontsel{appearance:auto;padding:9px 12px}
.btn.on{background:#E64980;color:#fff}
body.editing [data-ed]{outline:2px dashed rgba(230,73,128,.8);outline-offset:2px;cursor:text}
body.capturing [data-ed]{outline:none!important}
.photo{cursor:pointer;touch-action:none}
.photo.sel{outline:3px solid #E64980;outline-offset:2px}
body.capturing .photo.sel{outline:none}
.photobar{position:fixed;left:50%;bottom:12px;transform:translateX(-50%);z-index:30;background:#fff;border-radius:14px;
  box-shadow:0 4px 18px rgba(0,0,0,.18);padding:10px 12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;
  width:min(94vw,520px);font-size:13px;font-family:'Apple SD Gothic Neo','Malgun Gothic',sans-serif}
.photobar .t{color:#888}.photobar label{display:flex;align-items:center;gap:6px}
.photobar input[type=range]{width:130px}
.photobar button{border:1px solid #ddd;background:#fff;border-radius:999px;padding:7px 11px;font-size:13px;font-weight:700;cursor:pointer}
.photobar button.k{background:#222;color:#fff;border-color:#222}
@media print{.photobar{display:none}}
.card .photo.has-img{flex:1 1 auto;min-height:110px;margin:14px 0}
.poster .photo.has-img{min-height:160px}
.photo.cutout{background-color:transparent!important}
.cutmsg{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:#222;color:#fff;padding:12px 18px;border-radius:12px;
  font-size:14px;z-index:20;max-width:90vw;text-align:center;font-family:'Apple SD Gothic Neo','Malgun Gothic',sans-serif}
.photo.has-img{border:none!important;color:transparent!important;font-size:0!important}
@media print{.toolbar,.item>.btn,.hint{display:none!important}}
"""

DOWNLOAD_JS = """
<script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js"></script>
<script>
const ED_SEL='.card .no,.card .big,.card .sub,.card .tag,.poster .eyebrow,.poster .head,.poster .sub,.poster .details li,.poster .cta,.poster .foot,.coupon .offer,.coupon .cond';
function toggleEdit(btn){
  const on=document.body.classList.toggle('editing');
  document.querySelectorAll(ED_SEL).forEach(e=>{e.setAttribute('data-ed','');e.contentEditable=on?'true':'false';});
  btn.classList.toggle('on',on); btn.textContent=on?'✅ 수정 끝내기':'✏️ 글자 수정';
}
function pickPhoto(ph){
  const inp=document.createElement('input'); inp.type='file'; inp.accept='image/*';
  inp.onchange=()=>{const f=inp.files[0]; if(!f) return; const rd=new FileReader();
    rd.onload=()=>setPhoto(ph,rd.result,false); rd.readAsDataURL(f);};
  inp.click();
}
function setPhoto(ph,url,cut){
  const im=new Image(); im.onload=()=>{
    ph._st={url,iw:im.naturalWidth,ih:im.naturalHeight,z:100,dx:0,dy:0,fit:cut?'contain':'cover'};
    if(!cut) ph.dataset.src=url;
    ph.classList.add('has-img'); ph.classList.toggle('cutout',!!cut); lastPhoto=ph; applyPhoto(ph); showPhotoBar(ph);
  }; im.src=url;
}
function applyPhoto(ph){
  const s=ph._st; if(!s) return; const W=ph.clientWidth, H=ph.clientHeight;
  const base=(s.fit==='contain'?Math.min:Math.max)(W/s.iw,H/s.ih)*s.z/100;
  const w=s.iw*base, h=s.ih*base;
  ph.style.backgroundImage='url('+s.url+')';
  ph.style.backgroundSize=w+'px '+h+'px';
  ph.style.backgroundPosition=((W-w)/2+s.dx)+'px '+((H-h)/2+s.dy)+'px';
  ph.style.backgroundRepeat='no-repeat';
}
window.addEventListener('resize',()=>document.querySelectorAll('.photo.has-img').forEach(applyPhoto));
function showPhotoBar(ph){
  let b=document.querySelector('.photobar');
  if(!b){b=document.createElement('div');b.className='photobar';document.body.appendChild(b);
    b.innerHTML='<b>📷 사진 조절</b> <span class="t">끌어서 위치 이동</span>'+
      '<label>크기 <input type="range" min="40" max="300" value="100"></label>'+
      '<button data-a="fit">전체 보기</button><button data-a="reset">↺ 원래대로</button>'+
      '<button data-a="change">사진 바꾸기</button><button data-a="del">사진 빼기</button><button data-a="done" class="k">완료</button>';
    b.querySelector('input').oninput=e=>{if(!b._ph)return;b._ph._st.z=+e.target.value;applyPhoto(b._ph);};
    b.onclick=e=>{const a=e.target.dataset.a, q=b._ph; if(!a||!q) return; const s=q._st;
      if(a==='fit'){s.fit=s.fit==='cover'?'contain':'cover';e.target.textContent=s.fit==='cover'?'전체 보기':'꽉 채우기';applyPhoto(q);}
      if(a==='reset'){s.z=100;s.dx=0;s.dy=0;b.querySelector('input').value=100;applyPhoto(q);}
      if(a==='change'){pickPhoto(q);}
      if(a==='del'){q._st=null;q.classList.remove('has-img','cutout');q.removeAttribute('style');delete q.dataset.src;b.remove();}
      if(a==='done'){b.remove();document.querySelectorAll('.photo.sel').forEach(x=>x.classList.remove('sel'));}};
  }
  document.querySelectorAll('.photo.sel').forEach(x=>x.classList.remove('sel')); ph.classList.add('sel');
  b._ph=ph; b.querySelector('input').value=ph._st.z;
  b.querySelector('[data-a=fit]').textContent=ph._st.fit==='cover'?'전체 보기':'꽉 채우기';
}
document.addEventListener('click',ev=>{
  if(ev.target.closest('.photobar')) return;
  const ph=ev.target.closest('.photo'); if(!ph) return;
  if(ph._moved){ph._moved=false;return;}
  if(ph.classList.contains('has-img')){lastPhoto=ph;showPhotoBar(ph);} else pickPhoto(ph);
});
document.addEventListener('pointerdown',ev=>{
  const ph=ev.target.closest('.photo.has-img'); if(!ph||!ph._st) return;
  const s=ph._st, sx=ev.clientX, sy=ev.clientY, ox=s.dx, oy=s.dy; ph._moved=false;
  const mv=e=>{const dx=e.clientX-sx, dy=e.clientY-sy; if(Math.abs(dx)+Math.abs(dy)>4) ph._moved=true;
    s.dx=ox+dx; s.dy=oy+dy; applyPhoto(ph); e.preventDefault();};
  const up=()=>{document.removeEventListener('pointermove',mv);document.removeEventListener('pointerup',up);};
  document.addEventListener('pointermove',mv,{passive:false}); document.addEventListener('pointerup',up);
});
let lastPhoto=null, bgLib=null;
const FONT_Q={"Do Hyeon":"Do+Hyeon","Jua":"Jua","Black Han Sans":"Black+Han+Sans","Gowun Dodum":"Gowun+Dodum",
  "Gowun Batang":"Gowun+Batang:wght@400;700","Nanum Pen Script":"Nanum+Pen+Script","Noto Sans KR":"Noto+Sans+KR:wght@300;700;900",
  "Nanum Myeongjo":"Nanum+Myeongjo:wght@400;800","Gaegu":"Gaegu:wght@400;700","Sunflower":"Sunflower:wght@300;700"};
async function setFont(f){
  const els=document.querySelectorAll('.card,.poster');
  if(!f){els.forEach(e=>e.style.fontFamily='');return;}
  if(FONT_Q[f]&&!document.querySelector('link[data-f="'+f+'"]')){const l=document.createElement('link');l.rel='stylesheet';l.dataset.f=f;
    l.href='https://fonts.googleapis.com/css2?family='+FONT_Q[f]+'&display=swap';document.head.appendChild(l);}
  els.forEach(e=>e.style.fontFamily="'"+f+"','Apple SD Gothic Neo','Malgun Gothic',sans-serif");
  try{await document.fonts.load("20px '"+f+"'");}catch(e){}
}
function cutMsg(t){let m=document.querySelector('.cutmsg'); if(!m){m=document.createElement('div');m.className='cutmsg';document.body.appendChild(m);}
  if(t===null){m.remove();return;} m.textContent=t;}
async function cutout(){
  const ph=lastPhoto||document.querySelector('.photo.has-img');
  if(!ph||!ph.dataset.src){alert('먼저 📷 칸을 눌러 사진을 넣어 주세요.');return;}
  try{
    cutMsg('✂️ 누끼 준비 중… 처음 한 번은 AI 모델을 받느라 30초~1분 걸려요');
    if(!bgLib) bgLib=await import('https://cdn.jsdelivr.net/npm/@imgly/background-removal@1/+esm');
    const blob=await bgLib.removeBackground(ph.dataset.src,{progress:(k,c,t)=>{
      if(t) cutMsg('✂️ AI 모델 받는 중… '+Math.round(c/t*100)+'%');}});
    cutMsg('✂️ 배경 지우는 중…');
    const url=await new Promise(r=>{const rd=new FileReader();rd.onload=()=>r(rd.result);rd.readAsDataURL(blob);});
    setPhoto(ph,url,true);
    cutMsg('✅ 누끼 완료! 마음에 안 들면 📷 칸을 눌러 사진을 다시 넣으세요'); setTimeout(()=>cutMsg(null),3000);
  }catch(e){cutMsg(null); alert('누끼를 따지 못했어요. 인터넷 연결을 확인하거나 PC의 Chrome에서 다시 시도해 주세요.');}
}
async function saveEl(el, name, width){
  if(!window.html2canvas){alert('이미지 저장 도구를 불러오지 못했어요. 인터넷 연결을 확인하거나 화면 캡처를 이용해 주세요.');return;}
  if(document.fonts&&document.fonts.ready){await document.fonts.ready;}
  document.body.classList.add('capturing');
  const canvas = await html2canvas(el,{scale:width/el.offsetWidth,backgroundColor:null,useCORS:true});
  document.body.classList.remove('capturing');
  const a=document.createElement('a'); a.download=name+'.png'; a.href=canvas.toDataURL('image/png');
  document.body.appendChild(a); a.click(); a.remove();
}
async function saveAll(sel, base, width){
  const els=[...document.querySelectorAll(sel)];
  for(let i=0;i<els.length;i++){ await saveEl(els[i], base+'_'+(i+1), width); await new Promise(r=>setTimeout(r,400)); }
}
</script>
"""

POSTER_CSS = """
*{box-sizing:border-box}
@page{size:A4;margin:0}
body{margin:0;background:#e9e9e9;font-family:'{font}','Apple SD Gothic Neo','Malgun Gothic',sans-serif}
.poster{position:relative;width:min(94vw,600px);aspect-ratio:210/297;margin:16px auto;background:{bg};color:{fg};
  display:flex;flex-direction:column;padding:8% 9%;border-radius:6px}
.eyebrow{font-size:clamp(13px,3vw,17px);font-weight:700;color:{accent};letter-spacing:.08em}
.head{font-size:clamp(26px,8.5vw,60px);font-weight:900;line-height:1.15;margin:14px 0 12px;word-break:keep-all}
.sub{font-size:clamp(16px,4.2vw,24px);line-height:1.5;word-break:keep-all}
.photo{flex:1;margin:22px 0;border:2px dashed {accent};border-radius:12px;display:flex;align-items:center;
  justify-content:center;font-size:15px;text-align:center;padding:12px;min-height:90px}
.details{list-style:none;margin:0 0 18px;padding:0;font-size:clamp(14px,3.6vw,19px);line-height:1.7}
.details li::before{content:"● ";color:{accent}}
.cta{background:{accent};color:{bg};font-weight:800;text-align:center;padding:14px;border-radius:10px;
  font-size:clamp(16px,4.4vw,24px)}
.foot{margin-top:14px;font-size:14px;text-align:center;opacity:.8}
@media print{body{background:none}.poster{width:210mm;height:297mm;margin:0;border-radius:0}}
"""

POSTER_LAYOUT = {
    "split": ".poster .photo{order:-1;margin:0 0 22px;flex:0 0 34%}",
    "band": ".poster{padding-top:0}.poster .eyebrow{background:{accent};color:{bg};margin:0 -10.5% 0;padding:16px 10.5%}"
            ".poster .head,.poster .sub{text-align:center}",
    "frame": ".poster::before{content:'';position:absolute;inset:3.5%;border:4px double {accent};border-radius:6px;pointer-events:none}"
             ".poster .eyebrow,.poster .head,.poster .sub{text-align:center}",
    "left": ".poster .head{font-weight:700;border-left:8px solid {accent};padding-left:18px}"
            ".poster .photo{border-style:solid;border-width:1px}",
    "bubble": ".poster .eyebrow,.poster .sub{text-align:center}"
              ".poster .head{align-self:center;text-align:center;background:{accent};color:#fff;padding:16px 26px;"
              "border-radius:36px;font-size:clamp(28px,8vw,50px);box-shadow:5px 5px 0 rgba(0,0,0,.12)}"
              ".poster::after{content:'✦  ✧  ✦';position:absolute;top:3.5%;right:7%;color:{accent};font-size:20px}",
}


POSTER_LAYOUTS = {
    "basic": {"name": "기본", "desc": "제목 → 사진 → 정보 → 버튼, 어디에나 쓰기 좋은 구성"},
    "photo": {"name": "사진 강조", "desc": "사진 자리를 크게, 글은 아래에 짧게 (신메뉴·대표 메뉴)"},
    "menu": {"name": "메뉴판", "desc": "메뉴와 가격을 줄줄이 보여 주는 메뉴판 구성 (details를 '메뉴: 가격'으로)"},
    "coupon": {"name": "쿠폰", "desc": "가위선 점선 쿠폰 모양, 할인·증정 이벤트용"},
    "event": {"name": "이벤트", "desc": "날짜·기간을 크게 강조하는 이벤트·오픈 공지용"},
}

POSTER_EXTRA = {
    "basic": "",
    "photo": """
.poster{padding:0}
.poster .photo{order:-2;margin:0;flex:0 0 52%;border:none;border-bottom:4px solid {accent};border-radius:6px 6px 0 0;
  background:rgba(0,0,0,.05);font-size:16px}
.poster .eyebrow{order:-1;margin:-22px auto 0;background:{accent};color:{bg};padding:8px 18px;border-radius:999px;z-index:1}
.poster .head,.poster .sub{text-align:center;padding:0 8%}
.poster .head{margin-top:16px}
.poster .details{padding:0 9%;margin-top:14px;text-align:center}
.poster .details li::before{content:""}
.poster .cta{margin:auto 8% 0}
.poster .foot{margin-bottom:6%}
""",
    "menu": """
.poster .eyebrow,.poster .head,.poster .sub{text-align:center}
.poster .photo{flex:0 0 22%;margin:18px 0}
.poster .details{margin:6px 0 22px;font-size:clamp(16px,4.4vw,24px)}
.poster .details li{display:flex;align-items:baseline;gap:8px;padding:6px 0;border-bottom:1px dashed {accent}}
.poster .details li::before{content:""}
.poster .details li .m{font-weight:700}
.poster .details li .dots{flex:1}
.poster .details li .p{color:{accent};font-weight:800}
""",
    "coupon": """
.poster .eyebrow,.poster .head,.poster .sub{text-align:center}
.coupon{margin:20px 0;border:3px dashed {accent};border-radius:14px;padding:18px;text-align:center;position:relative}
.coupon::before{content:"✂";position:absolute;top:-16px;left:14px;background:{bg};padding:0 6px;color:{accent};font-size:20px}
.coupon .offer{font-size:clamp(30px,9vw,58px);font-weight:900;color:{accent};line-height:1.1}
.coupon .cond{font-size:14px;margin-top:8px;opacity:.85}
.poster .photo{flex:1;min-height:80px;margin:0 0 18px}
""",
    "event": """
.poster{text-align:center}
.poster .eyebrow{font-size:clamp(30px,9vw,56px);letter-spacing:0;line-height:1.1;margin-top:4px}
.poster .head{margin-top:10px;background:{fg};color:{bg};padding:12px 16px;border-radius:6px;font-size:clamp(24px,7vw,46px)}
.poster .photo{margin:18px 0}
.poster .details li::before{content:"✔ "}
""",
}


def list_poster_layouts() -> list:
    return [{"layout": k, "name": v["name"], "description": v["desc"]} for k, v in POSTER_LAYOUTS.items()]


def render_poster(category: str, style: str, store_name: str, area: str, eyebrow: str, headline: str,
                  sub: str, details: list[str], photo: str, cta: str, footer: str = "", layout: str = "basic") -> dict:
    if category not in STYLES:
        raise ValueError("category는 음식점, 소품샵, 디저트 중 하나여야 해요.")
    if style not in STYLES[category]:
        style = DEFAULT[category]
    if layout not in POSTER_LAYOUTS:
        layout = "basic"
    s = STYLES[category][style]
    head = escape(headline).replace("\\n", "<br>").replace("\n", "<br>")
    details = [str(d) for d in (details or [])][: (6 if layout == "menu" else 4)]
    if layout == "menu":
        rows = []
        for d in details:
            m, _, pr = d.partition(":")
            rows.append(f'<li><span class="m">{escape(m.strip())}</span><span class="dots"></span>'
                        f'<span class="p">{escape(pr.strip() or "[가격]")}</span></li>')
        items = "".join(rows)
    else:
        items = "".join(f"<li>{escape(d)}</li>" for d in details)
    foot = escape(footer) if footer else f"{escape(store_name)} · #{escape(area)}"
    photo_div = f'<div class="photo">📷 {escape(photo or "대표 사진")}</div>'
    if layout == "coupon":
        middle = (f'<div class="coupon"><div class="offer">{head}</div><div class="cond">{escape(sub)}</div></div>'
                  f'{photo_div}<ul class="details">{items}</ul>')
        top = f'<div class="eyebrow">{escape(eyebrow or store_name)}</div><div class="head" style="font-size:clamp(20px,5.5vw,32px)">{escape(store_name)} 쿠폰</div>'
    else:
        top = (f'<div class="eyebrow">{escape(eyebrow or store_name)}</div>'
               f'<div class="head">{head}</div><div class="sub">{escape(sub)}</div>')
        middle = f'{photo_div}<ul class="details">{items}</ul>'
    body = (f'<section class="poster">{top}{middle}'
            f'<div class="cta">{escape(cta)}</div><div class="foot">{foot}</div></section>')

    base_css = POSTER_CSS + (POSTER_LAYOUT[s["layout"]] if layout == "basic" else "") + POSTER_EXTRA[layout]
    css = _fill(base_css, s) + TOOLS_CSS
    base = f"포스터_{store_name}".replace("'", "")
    toolbar = ('<div class="toolbar"><button class="btn sub-btn" onclick="toggleEdit(this)">✏️ 글자 수정</button>'
               '<button class="btn sub-btn" onclick="cutout()">✂️ 누끼</button>'
               '<select class="btn sub-btn fontsel" onchange="setFont(this.value)" aria-label="글씨체">'
               '<option value="">🔤 글씨체: 기본</option><option value="Do Hyeon">도현 (굵고 또렷)</option>'
               '<option value="Black Han Sans">검은고딕 (아주 굵게)</option><option value="Jua">주아 (동글동글)</option>'
               '<option value="Gaegu">개구 (손글씨 귀엽게)</option><option value="Nanum Pen Script">나눔펜 (손글씨)</option>'
               '<option value="Gowun Dodum">고운돋움 (부드럽게)</option><option value="Sunflower">해바라기 (깔끔)</option>'
               '<option value="Noto Sans KR">본고딕 (기본 고딕)</option><option value="Gowun Batang">고운바탕 (명조)</option>'
               '<option value="Nanum Myeongjo">나눔명조 (고급스럽게)</option></select>'
               '<button class="btn" onclick="saveEl(document.querySelector(\'.poster\'),base,1240)">⬇ 이미지로 저장</button>'
               '<button class="btn sub-btn" onclick="window.print()">🖨 A4 인쇄</button>'
               '<div class="hint">📷 칸을 눌러 사진 넣기 → ✂️ 누끼로 배경 지우기 · 아이폰은 저장한 이미지가 열리면 길게 눌러 저장</div></div>')
    html = (
        '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(store_name)} 포스터</title>'
        f'<link href="https://fonts.googleapis.com/css2?family={FONT_URL[s["font"]]}&display=swap" rel="stylesheet">'
        f"<style>{css}</style>{DOWNLOAD_JS}<script>const base={json.dumps(base, ensure_ascii=False)};</script>"
        f"</head><body>{toolbar}{body}</body></html>"
    )
    return {"filename": f"포스터_{store_name}_{POSTER_LAYOUTS[layout]['name'].replace(' ', '')}_{s['name'].replace(' ', '')}.html",
            "style_name": s["name"], "layout_name": POSTER_LAYOUTS[layout]["name"], "html": html}
