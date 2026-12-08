"""GitHub Pages용 뷰어(index.html)를 만든다.  실행: python gen_viewer.py

cards.py의 디자인(카드뉴스 9종, 포스터 9종 x 구성 5종)을 템플릿으로 미리 만들어 index.html 한 파일에 담는다.
링크(#card=..., #poster=..., #ics=...)의 압축된 내용을 브라우저가 풀어서 템플릿에 채워 보여 준다.
"""

import json

import cards

CARD_T, POSTER_T = {}, {}
for cat, styles in cards.STYLES.items():
    for st in styles:
        h = cards.render(cat, st, "§N§", "§A§",
                         [{"title": f"§T{i}§", "sub": f"§S{i}§", "photo": f"§P{i}§"} for i in range(1, 5)])["html"]
        CARD_T[f"{cat}|{st}"] = h.replace('"카드뉴스_§N§"', "§BASE§")
        for lay in cards.POSTER_LAYOUTS:
            h = cards.render_poster(cat, st, "§N§", "§A§", "§E§", "§H§", "§U§", ["§D§"], "§P§", "§X§", "§F§", lay)["html"]
            POSTER_T[f"{cat}|{st}|{lay}"] = h.replace('"포스터_§N§"', "§BASE§")


def js(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>홍보톡톡</title>
<style>body{font-family:'Apple SD Gothic Neo','Malgun Gothic',sans-serif;margin:0;background:#f6f6f6;color:#222}
.box{max-width:520px;margin:40px auto;padding:24px;background:#fff;border-radius:16px;box-shadow:0 2px 10px rgba(0,0,0,.06)}
h1{font-size:22px;margin:0 0 8px}p{color:#555;line-height:1.6}li{line-height:1.8}
.btn{display:block;text-align:center;background:#222;color:#fff;text-decoration:none;border-radius:999px;padding:14px;font-weight:700;margin:18px 0 8px}
.muted{font-size:13px;color:#888}</style></head><body>
<div class="box" id="box"><h1>📣 홍보톡톡</h1><p>홍보톡톡이 만든 카드뉴스·포스터·홍보 알림 캘린더를 여는 페이지예요.<br>홍보톡톡이 보내 준 링크로 들어와 주세요.</p></div>
<script>
const CARD=__CARD__;
const POSTER=__POSTER__;
const DEF={"음식점":"warm","소품샵":"minimal","디저트":"lovely"};
const LAYS=["basic","photo","menu","coupon","event"];
const esc=s=>String(s??"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#x27;");
const br=s=>esc(s).replace(/\\\\n|\\n/g,"<br>");
const fill=(t,m)=>t.replace(/§([A-Z]+\\d?)§/g,(x,k)=>k in m?m[k]:x);
function pickStyle(c,s){return (s && (c+"|"+s) in CARD)?s:DEF[c];}
function cat(c){c=String(c||"");for(const k of ["음식점","소품샵","디저트"]) if(c.includes(k)) return k;return "음식점";}

async function unpack(s){
  s=s.replace(/-/g,"+").replace(/_/g,"/"); while(s.length%4) s+="=";
  const bin=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  const ds=new Blob([bin]).stream().pipeThrough(new DecompressionStream("deflate"));
  return JSON.parse(await new Response(ds).text());
}
function show(html){document.open();document.write(html);document.close();}

function renderCard(p){
  const c=cat(p.c), st=pickStyle(c,p.s), t=(p.t||[]).concat([{},{},{},{}]).slice(0,4);
  const m={N:esc(p.n),A:esc(p.a),BASE:JSON.stringify("카드뉴스_"+(p.n||""))};
  t.forEach((x,i)=>{m["T"+(i+1)]=br(x.title);m["S"+(i+1)]=esc(x.sub);m["P"+(i+1)]=esc(x.photo||"가게 사진");});
  return fill(CARD[c+"|"+st],m);
}
function renderPoster(p){
  const c=cat(p.c), st=pickStyle(c,p.s), lay=LAYS.includes(p.l)?p.l:"basic";
  let det=(p.d||[]).map(String).slice(0,lay==="menu"?6:4), items;
  if(lay==="menu") items=det.map(d=>{const i=d.indexOf(":");const mm=i<0?d:d.slice(0,i),pr=i<0?"":d.slice(i+1);
    return `<li><span class="m">${esc(mm.trim())}</span><span class="dots"></span><span class="p">${esc(pr.trim()||"[가격]")}</span></li>`}).join("");
  else items=det.map(d=>`<li>${esc(d)}</li>`).join("");
  let t=POSTER[c+"|"+st+"|"+lay].replace(/<ul class="details">[\\s\\S]*?<\\/ul>/,`<ul class="details">${items}</ul>`);
  return fill(t,{N:esc(p.n),A:esc(p.a),E:esc(p.e||p.n),H:br(p.h),U:esc(p.u),P:esc(p.p||"대표 사진"),X:esc(p.x),
    F:p.f?esc(p.f):`${esc(p.n)} · #${esc(p.a)}`,BASE:JSON.stringify("포스터_"+(p.n||""))});
}

// ---- 캘린더 ----
const DAY={"월":0,"화":1,"수":2,"목":3,"금":4,"토":5,"일":6,"MO":0,"TU":1,"WE":2,"TH":3,"FR":4,"SA":5,"SU":6};
const RR=["MO","TU","WE","TH","FR","SA","SU"], KD=["월","화","수","목","금","토","일"];
const pad=n=>String(n).padStart(2,"0");
function hm(t){t=String(t||"10:00").replace("시",":").replace("분","").replace(/\\s/g,"");const [h,m]=t.split(":");return [parseInt(h||10),parseInt(m||0)];}
function ymd(d){return `${d.getUTCFullYear()}-${pad(d.getUTCMonth()+1)}-${pad(d.getUTCDate())}`;}
function addDays(d,n){const x=new Date(d);x.setUTCDate(x.getUTCDate()+n);return x;}
function wd(d){return (d.getUTCDay()+6)%7;}
function events(p){
  const ev=[], today=new Date(p.td+"T00:00:00Z");
  const days=[...new Set((p.w||[]).map(d=>String(d).trim()).map(d=>DAY[d[0]]??DAY[d.toUpperCase().slice(0,2)]).filter(x=>x!==undefined))].sort();
  if(days.length){const [h,m]=hm(p.wt);
    const first=days.map(d=>addDays(today,(d-wd(today)+7)%7)).sort((a,b)=>a-b)[0];
    ev.push({d:first,h,m,title:"[홍보톡톡] 오늘은 홍보하는 날",desc:"가게 소식 한 줄만 홍보톡톡에 보내 주세요!",
      rr:"FREQ=WEEKLY;BYDAY="+days.map(d=>RR[d]).join(","),label:`매주 ${days.map(d=>KD[d]).join("·")} ${pad(h)}:${pad(m)}`});}
  if(p.ld){const [h,m]=hm(p.lt), base=new Date(p.ld+"T00:00:00Z"), menu=p.lm||"신메뉴";
    for(const [off,name] of [[-7,"예고 홍보"],[0,"출시 홍보"],[7,"후기 요청 홍보"]]){const d=addDays(base,off);
      ev.push({d,h,m,title:`[홍보톡톡] ${menu} ${name}`,desc:`${menu} ${name} 날이에요. 홍보톡톡에 소식 한 줄을 보내 주세요!`,
        label:`${ymd(d)}(${KD[wd(d)]}) ${pad(h)}:${pad(m)}`});}}
  return ev;
}
function ics(name,ev){
  const st=(d,h,m)=>`${ymd(d).replace(/-/g,"")}T${pad(h)}${pad(m)}00`;
  const now=new Date().toISOString().replace(/[-:]/g,"").slice(0,15)+"Z";
  const L=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//hongbo-toktok//KO","CALSCALE:GREGORIAN","METHOD:PUBLISH",
    "X-WR-CALNAME:홍보톡톡 "+name,"BEGIN:VTIMEZONE","TZID:Asia/Seoul","BEGIN:STANDARD","DTSTART:19700101T000000",
    "TZOFFSETFROM:+0900","TZOFFSETTO:+0900","TZNAME:KST","END:STANDARD","END:VTIMEZONE"];
  ev.forEach((e,i)=>{const em=e.m+30, eh=e.h+Math.floor(em/60);
    L.push("BEGIN:VEVENT",`UID:hongbo-${st(e.d,e.h,e.m)}-${i}@hongbo-toktok`,"DTSTAMP:"+now,
      "DTSTART;TZID=Asia/Seoul:"+st(e.d,e.h,e.m),"DTEND;TZID=Asia/Seoul:"+st(e.d,eh%24,em%60),
      "SUMMARY:"+e.title,"DESCRIPTION:"+e.desc);
    if(e.rr) L.push("RRULE:"+e.rr);
    L.push("BEGIN:VALARM","ACTION:DISPLAY","DESCRIPTION:"+e.title,"TRIGGER:PT0M","END:VALARM","END:VEVENT");});
  L.push("END:VCALENDAR"); return L.join("\\r\\n")+"\\r\\n";
}
function renderIcs(p){
  const ev=events(p); const text=ics(p.n||"우리 가게",ev);
  const url="data:text/calendar;charset=utf-8,"+encodeURIComponent(text);
  document.getElementById("box").innerHTML=`<h1>📅 홍보 알림 일정</h1><p><b>${esc(p.n||"")}</b></p>
    <ul>${ev.map(e=>`<li>${esc(e.label)} · ${esc(e.title)}</li>`).join("")}</ul>
    <a class="btn" href="${url}" download="홍보알림_${esc(p.n||"가게")}.ics">📅 내 캘린더에 추가하기</a>
    <p class="muted">아이폰: 누르면 '추가' 화면이 나와요. 안드로이드·PC: 내려받은 파일을 열면 캘린더(톡캘린더·구글 캘린더)에 알림과 함께 추가돼요.</p>`;
}

(async()=>{
  const h=location.hash.slice(1); if(!h) return;
  const i=h.indexOf("="), kind=h.slice(0,i), data=h.slice(i+1);
  try{
    if(!("DecompressionStream" in window)) throw new Error("old");
    const p=await unpack(data);
    if(kind==="card") show(renderCard(p));
    else if(kind==="poster") show(renderPoster(p));
    else if(kind==="ics") renderIcs(p);
  }catch(e){
    document.getElementById("box").innerHTML="<h1>링크를 열 수 없어요</h1><p>링크가 잘렸거나 브라우저가 오래됐어요. 링크 전체를 복사해 Chrome이나 Safari 최신 버전에서 열어 주세요.</p>";
  }
})();
</script></body></html>"""

out = HTML.replace("__CARD__", js(CARD_T)).replace("__POSTER__", js(POSTER_T))
open("index.html", "w", encoding="utf-8").write(out)
print(f"index.html 생성: 카드 템플릿 {len(CARD_T)}개, 포스터 템플릿 {len(POSTER_T)}개, {len(out)//1024}KB")
