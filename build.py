import sys, json; sys.path.insert(0,'/home/claude')
from menu_data import *
won=lambda p: f"{p:,}원"
t=open('/home/claude/template.html').read()
EMB='<div class="emboss" aria-hidden="true"><svg viewBox="0 0 1109 621"><use href="#ttt"/></svg></div>'
esc=lambda s: s.replace("&","&amp;")
def card(slug,n,e,p,d,big=False):
    src=f'src="img/{slug}.webp" width="960" height="960"' if big else (f'src="img/{slug}-m.webp" width="560" height="560"' if slug in SIGS else f'src="img/{slug}.webp" width="520" height="520"')
    return f'          <li class="mc"><div class="mp"><img {src} alt="탄토탄토 {n}" loading="lazy" decoding="async"></div><div class="mt"><h4>{esc(n)}</h4><b class="pr">{p:,}<small>원</small></b></div><p class="d">{d}</p></li>'
SIGS={x[0] for x in SIG}
def cat(cid,kn,en,items,feat=False):
    rows="\n".join(card(s,n,e,p,d,feat and i==0) for i,(s,h,n,e,p,d) in enumerate(items))
    return f"""      <div class="mcat" id="{cid}">
        <h3 class="mh3">{kn}</h3>
        <ul class="mgrid{" feat" if feat else ""}">
{rows}
        </ul>
      </div>"""
_all={x[0]:x for x in SIG}
for _c in CATS:
    for x in _c[3]: _all[x[0]]=x
_cat={c[0]:c[3] for c in CATS}
def pick(*slugs): return [_all[s] for s in slugs]
PASTA=[("oil","오일",pick("myeongran-aglio-olio","truffle-aglio-olio","minari-vongole")),
 ("tomato","토마토",pick("shakshuka","burrata-pomodoro","seafood-tomato","lasagna","salmon-steak-rose","shrimp-rose-pasta")),
 ("cream","크림",pick("steak-cream-pasta","black-truffle-cream","brie-basil-gnocchi","scallop-cream-pasta","toowoomba","spicy-cream-pasta"))]
STEAK=pick("house-steak","bbq-chop-steak","black-pepper-chop-steak")
SIDE=pick("gambas","steak-salad","burrata-rucola-salad","fruit-ricotta-salad")
def grid(items,feat=False):
    rows="\n".join(card(s,n,e,p,d,False) for s,h,n,e,p,d in items)
    return f'        <ul class="mgrid{" feat" if feat else ""}">\n{rows}\n        </ul>'
def cat(cid,kn,items,feat=False):
    return f"""      <div class="mcat" id="{cid}">
        <h3 class="mh3">{kn}</h3>
{grid(items,feat)}
      </div>"""
_n=sum(len(g[2]) for g in PASTA)
_sub='<div class="subtabs" role="group" aria-label="파스타 종류"><button type="button" data-g="all" aria-pressed="true">전체 <span>'+str(_n)+'</span></button>'+''.join(f'<button type="button" data-g="{g}" aria-pressed="false">{k} <span>{len(it)}</span></button>' for g,k,it in PASTA)+'</div>'
_pasta="\n".join(f'        <div class="msub" data-g="{g}">\n        <h4 class="msh">{k} 파스타</h4>\n{grid(it)}\n        </div>' for g,k,it in PASTA)
menu=[cat("signature","대표 메뉴",SIG,True),
 f"""      <div class="mcat" id="pasta">
        <h3 class="mh3">파스타</h3>
        {_sub}
{_pasta}
      </div>""",
 cat("rice","라이스",_cat["rice"]),cat("steak","스테이크",STEAK),cat("side","사이드",SIDE)]
hs=[SIG[0],SIG[1],SIG[3],SIG[2],SIG[4]]
hsig="\n".join(f'          <li><a href="#signature"><span class="ph2"><img src="img/{s}-m.webp" width="560" height="560" alt="탄토탄토 {n}" decoding="async"></span><b>{esc(n)}</b><span class="pr">{p:,}원</span></a></li>' for s,h,n,e,p,d in hs)
import re as _re
def _dp(p):
    m=_re.match(r'([\d,]+)원(.*)',p); return f'{m.group(1)}<small>원{m.group(2)}</small>' if m else p
def dgroup(t,items):
    rows="\n".join(f'              <li class="dr"><div><h4>{esc(n)}{f" <span>{o}</span>" if o else ""}</h4><p class="d">{d}</p></div><b class="pr">{p:,}<small>원</small></b></li>' for n,o,d,p in items)
    return f"""            <div class="dg"><h4 class="dgt">{t}</h4><ul>
{rows}
            </ul></div>"""
menu.append(f"""      <div class="mcat" id="beverage">
        <h3 class="mh3">음료</h3>
        <div class="dcols">
          <div>
{dgroup(*DRINKS[0])}
          </div>
          <figure class="dfig"><img src="img/space-sofa.webp" width="1280" height="854" alt="통유리창을 따라 길게 놓인 탄토탄토의 노란 소파 자리와 둥근 원목 테이블" loading="lazy" decoding="async"></figure>
        </div>
      </div>""")
menu.append(f"""      <div class="mcat" id="drinks">
        <h3 class="mh3">주류</h3>
        <div class="dcols">
          <div>
{dgroup(*DRINKS[1])}
          </div>
          <div>
{dgroup(*DRINKS[2])}
          </div>
        </div>
      </div>""")

FAQ=[
("탄토탄토는 어떤 식당인가요?",["건대입구역 2번 출구에서 걸어서 5분 거리에 있는 이탈리안 레스토랑이에요.","건대 맛집을 찾는 분들이 파스타와 스테이크를 먹으러 오는 곳이에요.","파스타 15종과 스테이크, 리조또, 샐러드를 한 상에 나눠 먹기 좋아요.","파스타는 14,800원부터 21,800원, 하우스 스테이크는 32,800원이에요.","노란 타일 벽과 노란 소파 창가 자리가 있는 밝은 2층 매장이에요."]),
("탄토탄토는 어디에 있나요?",["서울 광진구 아차산로33길 49, 2층이에요.","건대입구역 2번 출구에서 걸어서 5분 걸려요.","큰길을 따라 걷다가 메가MGC커피에서 왼쪽 골목으로 들어오세요."]),
("영업시간과 라스트오더는 어떻게 되나요?",["매일 11:00~22:00 영업해요.",("브레이크타임","평일 15:00~17:00, 주말 15:00~16:00"),("라스트오더 평일","점심 14:30, 저녁 20:50"),("라스트오더 주말","점심 14:50, 저녁 20:50")]),
("대표 메뉴와 가격은 어떻게 되나요?",[("채끝스테이크 크림","19,800원"),("샥슈카(에그인헬)","19,800원"),("명란 알리오올리오","15,800원"),("브리&바질 뇨끼","18,800원"),("하우스 스테이크","32,800원")]),
("건대에서 데이트나 기념일에 가기 좋은 식당인가요?",["네, 데이트와 기념일, 친구 모임에 잘 어울려요.","주황빛 조명과 노란 소파 창가 자리, 원목 테이블이 있는 밝고 따뜻한 공간이에요.","하이볼과 와인도 있어요."]),
("예약할 수 있나요?",["캐치테이블과 네이버에서 예약할 수 있어요.","온라인 예약은 최대 6명까지 가능해요.","전화 예약은 02-2039-2915로 해 주세요."]),
("건대에서 연말 모임이나 송년회 하기 좋은가요?",["네, 파스타와 스테이크를 나눠 먹는 연말 모임과 송년회 장소로 잘 어울려요.","창가 소파 자리는 2~6명이 앉을 수 있고, 온라인 예약은 최대 6명이에요.","7명 이상 단체나 회식은 전화(02-2039-2915)로 예약해 주세요.","룸은 없고, 연말 금·토 저녁은 예약이 몰리는 편이라 미리 예약하시는 게 좋아요."]),
("단체로 가도 되나요?",["7명 이상 단체는 매장으로 전화 주시면 안내해 드려요.","전화: 02-2039-2915"]),
("창가 소파 자리를 예약할 수 있나요?",["네, 창가 소파 좌석은 4개 테이블이고 2~6명이 앉을 수 있어요.","예약할 때 요청 사항에 '창가 자리'라고 적어 주시면 마련해 드려요."]),
("콜키지가 되나요?",["와인과 사케는 콜키지 무료예요.",("와인","무료"),("사케","무료"),("위스키","병당 30,000원")]),
("1인 예산은 얼마 정도인가요?",["점심과 저녁 가격이 같고, 1인 1만~3만 원대예요.","파스타는 14,800원부터, 하우스 스테이크는 32,800원이에요."]),
("주차할 수 있나요?",["전용 주차장은 없고, 가까운 한아름 528주차장(유료)을 이용해 주세요.",("기본","1시간 3,000원"),("추가","20분당 1,000원"),("하루 최대","50,000원")]),
("아이와 함께 가도 되나요?",["네, 아이를 환영하는 웰컴키즈존이에요.","아기의자가 있어요."]),
("스테이크 메뉴도 있나요?",["네, 호주산 채끝등심 200g 하우스 스테이크가 32,800원이에요.","채끝등심 100g을 올린 채끝스테이크 크림과 토마토 스테이크 리조또는 19,800원이에요."]),
("점심 메뉴나 점심 가격이 따로 있나요?",["점심과 저녁 가격이 같아요.","매일 11:00에 열고, 한 접시 메뉴는 14,800원부터예요."]),
("할인 쿠폰이 있나요?",["네이버 플레이스에서 받는 쿠폰이 있고, 모두 네이버 예약 전용이에요.",("얼리버드","11:00~11:50 주문 시 샐러드 증정"),("심야","19:30~21:00 매장 와인 50%"),("하이볼","와인하이볼 1+1")]),
("엘리베이터가 있나요?",["네, 2층 매장까지 엘리베이터로 올라올 수 있어요."]),
]
def fa_html(a):
    out=[];rows=[]
    def flush():
        if rows: out.append('<dl class="arows">'+''.join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k,v in rows)+'</dl>'); rows.clear()
    for x in a:
        if isinstance(x,tuple): rows.append(x)
        else: flush(); out.append(f'<p>{esc(x)}</p>')
    flush(); return ''.join(out)
def fa_text(a): return ' '.join((f'{x[0]} {x[1]}.' if isinstance(x,tuple) else x) for x in a)
import blog_posts as _B
import datetime as _dtm
_TODAY_KST=_dtm.datetime.now(_dtm.timezone(_dtm.timedelta(hours=9))).strftime('%Y-%m-%d')
GUIDES='<nav class="guides" aria-label="상황별 가이드"><h3>상황별로 더 자세히</h3><ul>'+''.join(f'<li><a href="/blog/{p["slug"]}/">{_B.TITLES[p["slug"]]}</a></li>' for p in _B.POSTS if p.get('status','publish')=='publish' and p['date']<=_TODAY_KST)+'</ul></nav>'
faq="\n".join(f'        <details{" open" if i==0 else ""}><summary>{q}<i aria-hidden="true"></i></summary><div class="a">{fa_html(a)}</div></details>' for i,(q,a) in enumerate(FAQ))+"\n        "+GUIDES
FAQ=[(q,fa_text(a)) for q,a in FAQ]
mi=lambda n,d,p:{"@type":"MenuItem","name":n,"description":d,"offers":{"@type":"Offer","price":p,"priceCurrency":"KRW"}}
ld={"@context":"https://schema.org","@graph":[{
 "@type":"Restaurant","@id":"#restaurant","name":"탄토탄토","alternateName":["TantoTanto","탄토탄토 건대"],"slogan":"비비드 이탈리안",
 "description":"건대입구역 2번 출구에서 걸어서 5분 거리의 비비드 이탈리안 레스토랑. 주황빛 조명이 켜진 천장과 노란 소파 창가 자리에서 파스타와 스테이크를 한 상에 나눠 먹기 좋아 건대 데이트, 기념일, 친구 모임, 연말 모임과 송년회, 단체 회식에 어울리는 건대 맛집입니다.",
 "servesCuisine":["Italian","이탈리안","파스타","스테이크","리조또"],"priceRange":"₩10,000~₩30,000","telephone":"+82-2-2039-2915",
 "address":{"@type":"PostalAddress","streetAddress":"아차산로33길 49 2층","addressLocality":"광진구","addressRegion":"서울특별시","postalCode":"05016","addressCountry":"KR"},
 "geo":{"@type":"GeoCoordinates","latitude":37.5425129,"longitude":127.0707231},
 "hasMap":"https://www.google.com/maps/search/?api=1&query=%ED%83%84%ED%86%A0%ED%83%84%ED%86%A0&query_place_id=ChIJ1ZfJBdClfDURNxgI5aD3f-I",
 "areaServed":["건대입구","화양동","광진구"],
 "keywords":"건대맛집, 건대 맛집, 건대입구 맛집, 건대입구역 맛집, 건대 파스타, 건대 이탈리안, 건대 데이트 맛집, 건대 스테이크, 건대 리조또, 건대 연말 맛집, 건대 연말 모임, 건대 송년회, 건대 회식, 건대 단체 모임, 건대 모임 장소, 건대 크리스마스 맛집, 건대 청첩장 모임, 건대 소개팅, 건대 기념일, 건대 점심 맛집, 건대 가족 외식, 건대 콜키지 프리, 건대 와인, 화양동 맛집, 광진구 맛집",
 "acceptsReservations":"https://www.catchtable.net/shop/tantotanto_ku",
 "amenityFeature":[{"@type":"LocationFeatureSpecification","name":n,"value":True} for n in ["아기의자","웰컴키즈존","콜키지 프리(와인·사케)","창가 소파 좌석","단체 이용","무선인터넷","대기공간","엘리베이터"]]+[{"@type":"LocationFeatureSpecification","name":"전용 주차장","value":False}],
 "openingHoursSpecification":[
  {"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"11:00","closes":"15:00"},
  {"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"17:00","closes":"22:00"},
  {"@type":"OpeningHoursSpecification","dayOfWeek":["Saturday","Sunday"],"opens":"11:00","closes":"15:00"},
  {"@type":"OpeningHoursSpecification","dayOfWeek":["Saturday","Sunday"],"opens":"16:00","closes":"22:00"}],
 "hasMenu":{"@type":"Menu","name":"탄토탄토 메뉴","hasMenuSection":[{"@type":"MenuSection","name":"대표 메뉴","hasMenuItem":[mi(n,d,p) for s,h,n,e,p,d in SIG]},{"@type":"MenuSection","name":"파스타","hasMenuSection":[{"@type":"MenuSection","name":k+" 파스타","hasMenuItem":[mi(n,d,p) for s,h,n,e,p,d in it]} for g,k,it in PASTA]},{"@type":"MenuSection","name":"라이스","hasMenuItem":[mi(n,d,p) for s,h,n,e,p,d in _cat["rice"]]},{"@type":"MenuSection","name":"스테이크","hasMenuItem":[mi(n,d,p) for s,h,n,e,p,d in STEAK]},{"@type":"MenuSection","name":"사이드","hasMenuItem":[mi(n,d,p) for s,h,n,e,p,d in SIDE]},{"@type":"MenuSection","name":"음료","hasMenuItem":[mi(n,d,p) for n,o,d,p in DRINKS[0][1]]},{"@type":"MenuSection","name":"주류","hasMenuSection":[{"@type":"MenuSection","name":t,"hasMenuItem":[mi(n+(" ("+o+")" if o else ""),d,p) for n,o,d,p in it]} for t,it in DRINKS[1:]]}]},
 "potentialAction":{"@type":"ReserveAction","target":["https://www.catchtable.net/shop/tantotanto_ku","https://naver.me/5D8tWduC","https://www.google.com/maps/place/?q=place_id:ChIJ1ZfJBdClfDURNxgI5aD3f-I"]},
 "sameAs":["https://www.instagram.com/tantotanto_ku","https://www.catchtable.net/shop/tantotanto_ku","https://naver.me/5D8tWduC","https://www.google.com/maps/place/?q=place_id:ChIJ1ZfJBdClfDURNxgI5aD3f-I"]},
 {"@type":"WebPage","@id":"#webpage","name":"탄토탄토 | 건대 맛집, 건대입구역 이탈리안 파스타·스테이크","inLanguage":"ko","about":{"@id":"#restaurant"},"dateModified":"2026-12-03"},
 {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}]}
GLY='<svg class="ttt" viewBox="0 0 1109 621"><use href="#ttt"/></svg>'
names=[x[2] for x in SIG]+[x[2] for c in CATS for x in c[3]][:9]
ticker=''.join(f'<span>{n.replace("&","&amp;")}{GLY}</span>' for n in names)*2
for k,v in {"@@JSONLD@@":json.dumps(ld,ensure_ascii=False,indent=1),"@@MENU@@":"\n".join(menu),"@@HSIG@@":hsig,"@@FAQ@@":faq,"@@X@@":""}.items(): t=t.replace(k,v)
assert "@@" not in t

# ───────── 페이지 나누기: 첫 화면 / 메뉴 / 오시는 길 ─────────
import re, os, copy
SITE_URL="https://tantotanto.store"   # 도메인이 정해지면 "https://도메인" 을 넣으면 대표 주소·공유 사진·사이트맵이 채워져요
TODAY="2026-12-03"
css=re.search(r'<style>\n?(.*?)</style>',t,re.S).group(1)
js=re.findall(r'<script>\n(.*?)</script>',t,re.S)[-1]
head_tpl=t[:t.index('<style>')]
body_open=t[t.index('<body>'):t.index('<main id="top">')]
footer=t[t.index('<footer>'):t.index('</footer>')+9]
def sec(pat): return re.search(pat+r'.*?\n  </section>\n',t,re.S).group(0)
S={'hero':sec(r'  <section class="hero"'),'visit':sec(r'  <section class="band visit" id="visit"'),'menu':sec(r'  <section class="band" id="menu"'),
   'reserve':sec(r'  <section class="band" id="reserve"'),'faq':sec(r'  <section class="band" id="faq"'),'english':sec(r'  <section class="band en" id="english"')}
rest=ld["@graph"][0]; faqld=ld["@graph"][2]
PAGES={
 'home':dict(path='',secs=['hero','reserve','faq','english'],title="탄토탄토 | 건대 맛집, 건대입구역 이탈리안 파스타·스테이크",
   desc=None,ogt="탄토탄토 | 건대 맛집, 건대입구역 비비드 이탈리안 레스토랑"),
 'menu':dict(path='menu/',secs=['menu'],title="탄토탄토 메뉴와 가격 | 건대 파스타·스테이크·와인",
   desc="건대입구역 이탈리안 레스토랑 탄토탄토의 전체 메뉴와 가격. 파스타 15종(오일·토마토·크림), 라이스, 스테이크, 사이드, 하이볼과 와인. 채끝스테이크 크림 19,800원, 하우스 스테이크 32,800원.",
   ogt="탄토탄토 메뉴와 가격"),
 'visit':dict(path='visit/',secs=['visit'],title="탄토탄토 오시는 길·영업시간 | 건대입구역 2번 출구 5분",
   desc="서울 광진구 아차산로33길 49, 2층 탄토탄토. 건대입구역 2번 출구에서 걸어서 5분. 매일 11:00~22:00, 브레이크타임과 라스트오더, 주차, 예약 안내.",
   ogt="탄토탄토 오시는 길·영업시간"),
}
from PIL import Image as _I
def _sz(f): return _I.open('/home/claude/tantotanto/img/'+f).size
PIMG={'home':'steak-cream-pasta.webp','menu':'steak-cream-pasta.webp','visit':'space-sofa.webp'}
IMGS={'home':['steak-cream-pasta.webp','house-steak.webp','space-tile.webp','space-sofa.webp'],'menu':['steak-cream-pasta.webp','shakshuka.webp','myeongran-aglio-olio.webp','brie-basil-gnocchi.webp','house-steak.webp'],'visit':['space-sofa.webp','space-tile.webp']}
def build_site(out,pretty):
    ix='' if pretty else 'index.html'
    def url(page,frm):   # frm 페이지에서 page 로 가는 상대 주소
        up='' if frm=='home' else '../'
        return (up+PAGES[page]['path']+ix) or ('./' if pretty else 'index.html')
    def absu(page): return SITE_URL+'/'+PAGES[page]['path']
    for name,P in PAGES.items():
        R='' if name=='home' else '../'
        h=head_tpl
        h=re.sub(r'<title>.*?</title>',f'<title>{P["title"]}</title>',h)
        if P['desc']: h=re.sub(r'(<meta name="description" content=").*?(">)',lambda m:m.group(1)+P['desc']+m.group(2),h)
        h=re.sub(r'(<meta property="og:title" content=").*?(">)',lambda m:m.group(1)+P['ogt']+m.group(2),h)
        if P['desc']: h=re.sub(r'(<meta property="og:description" content=").*?(">)',lambda m:m.group(1)+P['desc']+m.group(2),h)
        h=re.sub(r'<!-- 도메인을 연결한 뒤[^\n]*-->\n<!-- <link rel="canonical"[^\n]*-->\n', (f'<link rel="canonical" href="{absu(name)}">\n<meta property="og:url" content="{absu(name)}">\n' if SITE_URL else ''), h)
        h=re.sub(r'<!-- 도메인을 연결한 뒤 주석을 풀어주세요 -->\n<!-- <meta property="og:image"[^\n]*-->\n', (f'<meta property="og:image" content="{SITE_URL}/og-image.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="탄토탄토 tanto tanto 로고">\n<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="{SITE_URL}/og-image.jpg">\n' if SITE_URL else ''), h)
        h=h.replace('href="fonts/pretendard.css"',f'href="{R}fonts/pretendard.css"')
        rid=(SITE_URL+'/#restaurant') if SITE_URL else (R+'#restaurant' if R else '#restaurant')
        r=copy.deepcopy(rest); r['@id']=rid
        if SITE_URL: r['url']=SITE_URL+'/'; r['image']=[SITE_URL+'/img/space-tile.webp',SITE_URL+'/img/steak-cream-pasta.webp',SITE_URL+'/img/space-sofa.webp']; r['menu']=absu('menu'); r['logo']=SITE_URL+'/icon-512.png'
        page={"@type":"WebPage","name":P['title'],"inLanguage":"ko","about":{"@id":rid},"dateModified":TODAY}
        if SITE_URL: page['primaryImageOfPage']={"@type":"ImageObject","url":SITE_URL+'/img/'+PIMG[name],"width":_sz(PIMG[name])[0],"height":_sz(PIMG[name])[1]}
        if SITE_URL: page['url']=absu(name)
        graph=[r,page]
        if name=='home': graph.append(faqld)
        if name=='menu':
            for k in ('description','amenityFeature','openingHoursSpecification','keywords','areaServed','slogan','potentialAction'): r.pop(k,None)
        if name=='visit': r.pop('hasMenu',None)
        if name!='home' and SITE_URL:
            graph.append({"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"탄토탄토","item":SITE_URL+'/'},{"@type":"ListItem","position":2,"name":{'menu':'메뉴','visit':'오시는 길'}[name],"item":absu(name)}]})
        h=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m:'<script type="application/ld+json">\n'+json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False,indent=1)+'\n</script>',h,flags=re.S)
        if name!='home': h=h.replace("<script>document.documentElement.classList.add('at-hero');</script>\n",'')
        h+=f'<link rel="stylesheet" href="{R}site.css">\n</head>\n'
        bo=body_open
        body='\n'.join(S[k] for k in P['secs'])
        if name=='home':
            html_tag='<html lang="ko" class="at-hero">'
        else:
            html_tag=f'<html lang="ko" class="app panel-open sub" data-panel="{name}" data-home="{url("home",name)}">'
            bo=re.sub(r'<button class="xbtn" type="button" aria-label="닫고 첫 화면으로">(.*?)</button>',lambda m:f'<a class="xbtn" href="{url("home",name)}" aria-label="닫고 첫 화면으로">{m.group(1)}</a>',bo,flags=re.S)
            body=body.replace(f'id="{name}"',f'id="{name}"',1).replace('<section class="band visit" id="visit"','<section class="band visit open" id="visit"').replace('<section class="band" id="menu"','<section class="band open" id="menu"')
            body=body.replace('<h2 class="ttl" id="menu-title">메뉴</h2>','<h1 class="ttl" id="menu-title"><span class="sr">탄토탄토 </span>메뉴</h1>').replace('<h2 class="ttl" id="visit-title">오시는 길</h2>','<h1 class="ttl" id="visit-title"><span class="sr">탄토탄토 </span>오시는 길</h1>')
        doc=bo+'<main id="top">\n'+body+'</main>\n\n'+footer+'\n'
        # 페이지 사이 링크
        if name=='home': mp={'menu':url('menu',name),'visit':url('visit',name),'signature':url('menu',name)+'#signature'}
        elif name=='menu': mp={'top':url('home',name),'visit':url('visit',name),'reserve':url('home',name)+'#reserve','faq':url('home',name)+'#faq'}
        else: mp={'top':url('home',name),'menu':url('menu',name),'signature':url('menu',name)+'#signature','reserve':url('home',name)+'#reserve','faq':url('home',name)+'#faq'}
        for k,v in mp.items(): doc=doc.replace(f'href="#{k}"',f'href="{v}"')
        if R: doc=doc.replace('src="img/',f'src="{R}img/')
        full=h.replace('<html lang="ko">',html_tag,1)+doc+f'<script src="{R}site.js"></script>\n</body>\n</html>\n'
        assert '<style>' not in full
        d=os.path.join(out,P['path']); os.makedirs(d,exist_ok=True)
        open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(full)
        print(out,name,len(full))
    open(os.path.join(out,'site.css'),'w',encoding='utf-8').write(css)
    open(os.path.join(out,'site.js'),'w',encoding='utf-8').write(js)
    if SITE_URL:
        open(os.path.join(out,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'+''.join(f' <url><loc>{absu(n)}</loc><lastmod>{TODAY}</lastmod>'+''.join(f'<image:image><image:loc>{SITE_URL}/img/{i}</image:loc></image:image>' for i in IMGS.get(n,[]))+'</url>\n' for n in PAGES)+'</urlset>\n')
build_site('/home/claude/tantotanto',True)
os.makedirs('/home/claude/preview',exist_ok=True)
build_site('/home/claude/preview',False)
