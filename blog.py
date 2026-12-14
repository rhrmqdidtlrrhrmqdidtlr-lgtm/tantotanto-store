# /blog 생성: 목록, 카테고리, 글 상세, 사이트맵·llms.txt 반영. build.py, intl.py 다음에 실행.
import json, os, re, html, importlib
import blog_posts as B
importlib.reload(B)

OUT = '/home/claude/tantotanto'
SITE = 'https://tantotanto.store'
RID = SITE + '/#restaurant'
CT = 'https://www.catchtable.net/shop/tantotanto_ku'
NV = 'https://naver.me/5D8tWduC'
GMAP = 'https://www.google.com/maps/search/?api=1&query=%ED%83%84%ED%86%A0%ED%83%84%ED%86%A0&query_place_id=ChIJ1ZfJBdClfDURNxgI5aD3f-I'
LOGO = ('<svg class="ttt" viewBox="0 0 1109 621" aria-hidden="true"><path d="M1 131H1107V276H807V620H663V276H254V620H111V276H1Z"/>'
        '<path d="M363 0H495V294.5A47.5 54 0 0 0 542.5 348.5H557V488H539A176 178 0 0 1 363 310Z"/>'
        '<path transform="translate(552 0)" d="M363 0H495V294.5A47.5 54 0 0 0 542.5 348.5H557V488H539A176 178 0 0 1 363 310Z"/></svg>')
CSP = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'"
ARROW = '<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 11 11 3M5 3h6v6"/></svg>'

import datetime as _dt
TODAY_KST = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=9))).strftime('%Y-%m-%d')
PREVIEW = os.environ.get('PREVIEW') == '1'   # 미리보기: 예약된 글도 모두 빌드
posts = sorted([p for p in B.POSTS if p.get('status', 'publish') == 'publish' and (PREVIEW or p['date'] <= TODAY_KST)], key=lambda p: p['date'], reverse=True)
scheduled = [p for p in B.POSTS if p['date'] > TODAY_KST]
if scheduled and not PREVIEW: print('blog: 예약 대기', ', '.join(f"{p['date']} {p['slug']}" for p in sorted(scheduled, key=lambda x: x['date'])))
CATS = B.CATEGORIES
esc = html.escape

def kdate(d):
    y, m, dd = d.split('-'); return f'{y}.{m}.{dd}'

def head(title, desc, url, robots='index, follow, max-image-preview:large', og_img=SITE + '/og-image.jpg', og_type='website', ld=None, depth=1):
    up = '../' * depth
    s = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#FFB700">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="ko_KR">
<meta property="og:site_name" content="탄토탄토">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="탄토탄토 블로그" href="{SITE}/blog/feed.xml">
<link rel="stylesheet" href="{up}fonts/pretendard.css">
<link rel="stylesheet" href="{up}blog/blog.css">
'''
    if ld:
        s += '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=1) + '\n</script>\n'
    return s + '</head>\n'

def top():
    return (f'<header class="top"><a class="brand" href="/blog/"><img src="/icon-192.png" alt="" width="36" height="36"><span><b>탄토탄토 블로그</b><small>건대입구역 이탈리안 레스토랑</small></span></a>'
            '<nav aria-label="주요 메뉴"><a href="/">홈페이지</a><a href="/menu/">메뉴</a><a href="/visit/">오시는 길</a></nav></header>\n')

def foot():
    return ('<footer class="foot"><div class="wrap">'
            '<div><b>탄토탄토</b>서울 광진구 아차산로33길 49, 2층<br>건대입구역 2번 출구에서 걸어서 5분</div>'
            '<div><b>영업시간</b>평일 11:00~15:00, 17:00~22:00<br>주말 11:00~15:00, 16:00~22:00</div>'
            '<div><b>연락</b>02-2039-2915<br><a href="https://www.instagram.com/tantotanto_ku" target="_blank" rel="noopener">instagram.com/tantotanto_ku</a></div>'
            '</div><p class="copy">© 탄토탄토 TantoTanto · <a href="/">홈</a> · <a href="/menu/">메뉴</a> · <a href="/visit/">오시는 길</a> · <a href="/blog/">블로그</a></p></footer>\n'
            '<script src="/blog/blog.js" defer></script>\n</body>\n</html>\n')

def crumbs(items):
    # items: [(name, url or None)]
    li = []
    for i, (n, u) in enumerate(items):
        li.append(f'<li><a href="{u}">{esc(n)}</a></li>' if u else f'<li aria-current="page">{esc(n)}</li>')
    ld = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, **({"item": SITE + u} if u else {})} for i, (n, u) in enumerate(items)]}
    return '<nav class="crumbs" aria-label="현재 위치"><ol>' + ''.join(li) + '</ol></nav>', ld

def card(p):
    cn = CATS[p['category']][0]
    return (f'<li class="card"><a href="/blog/{p["slug"]}/"><div class="ct">'
            f'<span class="cat">{esc(cn)}</span><h3>{esc(p["title"])}</h3><p>{esc(p["desc"])}</p>'
            f'<time datetime="{p["date"]}">{kdate(p["date"])} · {rtime(p)}분 읽기</time></div>'
            f'<img src="/img/{p["image"]}" alt="{esc(p["image_alt"])}" width="320" height="320" loading="lazy" decoding="async"></a></li>')

def imgsize(name):
    try:
        from PIL import Image
        return Image.open(os.path.join(OUT, 'img', name)).size
    except Exception:
        return (1280, 854)

def body_images(p):
    return [p['image']] + [m for m in re.findall(r'src="/img/([^"]+)"', p['body']) if m != p['image']]

_SENT = re.compile(r'([.!?])\s+(?=[가-힣A-Za-z0-9(“"\'<])')
def sentence_breaks(html):
    """본문 <p>와 FAQ 답변에서 문장이 끝날 때마다 줄을 바꿔 읽기 편하게 해요."""
    return re.sub(r'(<p(?: class="tip")?>)(.*?)(</p>)', lambda m: m.group(1) + _SENT.sub(r'\1<br>', m.group(2)) + m.group(3), html, flags=re.S)

def rtime(p):
    t = re.sub('<[^>]+>', '', p['body'])
    return max(1, round(len(re.sub(r'\s', '', t)) / 500))

def tabs(active=None):
    out = [f'<a href="/blog/"{" aria-current=\"page\"" if active is None else ""}>전체</a>']
    for k, (n, _) in CATS.items():
        if not any(p['category'] == k for p in posts): continue
        out.append(f'<a href="/blog/category/{k}/"{" aria-current=\"page\"" if active == k else ""}>{esc(n)}</a>')
    return '<nav class="tabs" aria-label="카테고리">' + ''.join(out) + '</nav>'

PER = 12
def listing(items, base, title, intro, crumb_items, active, depth_base):
    pages = max(1, (len(items) + PER - 1) // PER)
    for pg in range(1, pages + 1):
        chunk = items[(pg - 1) * PER: pg * PER]
        url = SITE + base + ('' if pg == 1 else f'page/{pg}/')
        depth = depth_base + (0 if pg == 1 else 2)
        cr, cld = crumbs(crumb_items)
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "CollectionPage", "name": title, "url": url, "inLanguage": "ko", "about": {"@id": RID},
             "isPartOf": {"@type": "WebSite", "name": "탄토탄토", "url": SITE + "/"}}, cld]}
        robots = 'index, follow, max-image-preview:large' if items else 'noindex, follow'
        body = top() + '<main class="wrap narrow">' + cr + f'<header class="phead"><h1>{esc(title)}</h1><p>{esc(intro)}</p></header>' + (tabs(active) if posts else '')
        if chunk:
            if pg == 1 and active is None:
                f0 = chunk[0]; fw, fh = imgsize(f0['image'])
                body += (f'<a class="feat" href="/blog/{f0["slug"]}/"><img src="/img/{f0["image"]}" alt="{esc(f0["image_alt"])}" width="{fw}" height="{fh}" decoding="async">'
                         f'<span class="cat">{esc(CATS[f0["category"]][0])}</span><h2>{esc(f0["title"])}</h2><p>{esc(f0["desc"])}</p>'
                         f'<time datetime="{f0["date"]}">{kdate(f0["date"])} · {rtime(f0)}분 읽기</time></a>')
                chunk = chunk[1:]
            if chunk: body += '<ul class="cards">' + ''.join(card(p) for p in chunk) + '</ul>'
        else:
            body += ('<div class="empty"><p>첫 글을 준비하고 있어요.</p>'
                     '<p>그동안 <a href="/menu/">메뉴</a>와 <a href="/visit/">오시는 길</a>을 먼저 확인해 보세요.</p></div>')
        if pages > 1:
            nav = []
            for i in range(1, pages + 1):
                href = base if i == 1 else f'{base}page/{i}/'
                nav.append(f'<a href="{href}"{" aria-current=\"page\"" if i == pg else ""}>{i}</a>')
            body += '<nav class="pager" aria-label="페이지">' + ''.join(nav) + '</nav>'
        body += cta() + '</main>\n' + foot()
        d = os.path.join(OUT, base.strip('/'), '' if pg == 1 else f'page/{pg}')
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(head(title + ' | 탄토탄토', intro, url, robots=robots, ld=ld, depth=depth) + '<body>\n' + body)

def cta():
    return ('<aside class="cta" aria-label="예약 안내"><div><b>탄토탄토에서 만나요</b>'
            '<p>건대입구역 2번 출구에서 걸어서 5분. 온라인 예약은 최대 6명, 7명 이상은 전화로 예약해 주세요.</p></div>'
            f'<div class="ctab"><a class="btn" href="{CT}" target="_blank" rel="noopener">캐치테이블 예약 {ARROW}</a>'
            f'<a class="btn ghost" href="{NV}" target="_blank" rel="noopener">네이버 예약 {ARROW}</a>'
            '<a class="btn ghost" href="tel:+82220392915">전화 02-2039-2915</a></div></aside>')

INFO = ('<aside class="place" aria-labelledby="place-t"><div class="pl-head"><img src="/icon-192.png" alt="" width="48" height="48">'
        '<div><b id="place-t"><a href="/">탄토탄토</a></b><span>건대 맛집 · 이탈리안 · 서울 광진구 화양동</span></div></div>'
        '<ul><li><b>주소</b>서울 광진구 아차산로33길 49, 2층 (건대입구역 2번 출구 도보 5분)</li>'
        '<li><b>영업</b>매일 11:00~22:00 · 브레이크 평일 15:00~17:00, 주말 15:00~16:00</li>'
        '<li><b>라스트오더</b>평일 점심 14:30, 주말 점심 14:50, 저녁 20:50</li>'
        '<li><b>예약</b>캐치테이블·네이버 최대 6명, 7명 이상 전화 02-2039-2915</li>'
        '<li><b>그 외</b>와인·사케 콜키지 무료(와인잔 제공) · 웰컴키즈존 · 엘리베이터 있음 · 전용 주차장 없음(한아름 528주차장 유료)</li></ul>'
        f'<div class="pl-btn"><a href="{GMAP}" target="_blank" rel="noopener">지도 보기</a><a href="{CT}" target="_blank" rel="noopener">캐치테이블 예약</a><a href="{NV}" target="_blank" rel="noopener">네이버 예약</a><a href="tel:+82220392915">전화</a></div></aside>')

AUTHOR = ('<aside class="author" aria-label="글쓴이"><img src="/icon-192.png" alt="" width="56" height="56"><div><b>탄토탄토</b>'
          '<p>건대입구역 2번 출구 근처 파스타·스테이크 이탈리안 레스토랑이에요. 이 블로그의 글은 매장에서 직접 확인한 메뉴, 가격, 영업 정보로 써요. 정보가 바뀌면 글도 함께 고쳐요.</p>'
          '<p class="al"><a href="/">건대 맛집 탄토탄토 홈</a><a href="/menu/">메뉴</a><a href="/visit/">오시는 길</a><a href="https://www.instagram.com/tantotanto_ku" target="_blank" rel="noopener">인스타그램</a></p></div></aside>')
BAR = (f'<nav class="bar" aria-label="빠른 예약"><a href="{CT}" target="_blank" rel="noopener">캐치테이블 예약</a>'
       f'<a href="{NV}" target="_blank" rel="noopener">네이버 예약</a><a href="tel:+82220392915">전화</a></nav>\n')

def slugify_h2(text, i):
    return f's{i}'

def post_page(p):
    url = f'{SITE}/blog/{p["slug"]}/'
    cn = CATS[p['category']][0]
    body_html = sentence_breaks(p['body'])
    # H2에 id를 붙이고 목차 생성
    toc = []
    def addid(m):
        i = len(toc) + 1; txt = re.sub('<[^>]+>', '', m.group(1)); toc.append((f's{i}', txt))
        return f'<h2 id="s{i}">{m.group(1)}</h2>'
    body_html = re.sub(r'<h2>(.*?)</h2>', addid, body_html)
    toc_html = ('<nav class="toc" aria-label="목차"><b>목차</b><ol>' + ''.join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in toc) + '</ol></nav>') if len(toc) >= 3 else ''
    if '</div>' in body_html and body_html.lstrip().startswith('<div class="summary">'):
        k = body_html.index('</div>') + 6; body_html = body_html[:k] + toc_html + body_html[k:]
    else:
        body_html = toc_html + body_html
    faq_html = ''
    if p.get('faq'):
        faq_html = '<section class="faq" aria-labelledby="faq-t"><h2 id="faq-t">자주 묻는 질문</h2>' + ''.join(
            f'<details><summary>{esc(q)}</summary>' + sentence_breaks(f'<p>{esc(a)}</p>') + '</details>' for q, a in p['faq']) + '</section>'
    rel = [x for x in posts if x['slug'] != p['slug'] and x['category'] == p['category']][:6]
    if len(rel) < 3: rel += [x for x in posts if x['slug'] != p['slug'] and x not in rel][:3 - len(rel)]
    rel_html = ('<section class="related" aria-labelledby="rel-t"><h2 id="rel-t">함께 보면 좋은 글</h2><ul class="cards">' + ''.join(card(x) for x in rel) + '</ul></section>') if rel else ''
    cr, cld = crumbs([('홈', '/'), ('블로그', '/blog/'), (cn, f'/blog/category/{p["category"]}/'), (p['title'], None)])
    img = f'{SITE}/img/{p["image"]}'
    hw, hh = imgsize(p['image'])
    imgs = [f'{SITE}/img/{x}' for x in body_images(p)]
    upd = p.get('updated', p['date'])
    post_ld = {"@type": "BlogPosting", "@id": url + "#post", "headline": p['title'], "description": p['desc'],
               "url": url, "mainEntityOfPage": url, "inLanguage": "ko", "datePublished": p['date'] + "T09:00:00+09:00",
               "dateModified": upd + "T09:00:00+09:00", "image": imgs,
               "author": {"@type": "Organization", "name": "탄토탄토", "url": SITE + "/"},
               "publisher": {"@type": "Organization", "name": "탄토탄토", "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png"}},
               "about": {"@id": RID}, "articleSection": cn, "keywords": p.get('tags', [])}
    graph = [post_ld, cld, {"@type": "Restaurant", "@id": RID, "name": "탄토탄토", "url": SITE + "/"}]
    if p.get('faq'):
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faq']]})
    ld = {"@context": "https://schema.org", "@graph": graph}
    dates = f'<time datetime="{p["date"]}">{kdate(p["date"])}</time>' + (f' · 수정 <time datetime="{upd}">{kdate(upd)}</time>' if upd != p['date'] else '')
    art = (top() + '<main class="wrap narrow">' + cr + '<article class="post">'
           f'<header class="phead"><a class="cat" href="/blog/category/{p["category"]}/">{esc(cn)}</a><h1>{esc(p["title"])}</h1>'
           f'<div class="byline"><img src="/icon-192.png" alt="" width="40" height="40"><span><b>탄토탄토</b>{dates} · {rtime(p)}분 읽기</span></div></header>'
           f'<figure class="hero"><img src="/img/{p["image"]}" alt="{esc(p["image_alt"])}" width="{hw}" height="{hh}" fetchpriority="high" decoding="async"></figure>'
           + f'<div class="body">{body_html}</div>' + faq_html + INFO
           + ('<p class="tags">' + ''.join(f'<span>#{esc(t.replace(" ", ""))}</span>' for t in p.get('tags', [])) + '</p>' if p.get('tags') else '')
           + '<p class="share"><button type="button" data-share>링크 공유</button></p>'
           + AUTHOR + '</article>' + rel_html + '</main>\n' + foot() + BAR)
    d = os.path.join(OUT, 'blog', p['slug']); os.makedirs(d, exist_ok=True)
    title = p.get('seo_title') or (p['title'] + ' | 탄토탄토')
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
        head(title, p['desc'], url, og_img=img, og_type='article', ld=ld, depth=2) + '<body>\n' + art)

CSS = '''*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
:root{--ink:#1d1a17;--ink2:#6b645c;--yolk:#F6C61A;--cove:#E8780F;--paper:#fff;--soft:#FFF8E1;--line:#ece7df}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;font-size:17px;line-height:1.85;word-break:keep-all}
a{color:inherit}img{max-width:100%;height:auto;display:block}
.top{display:flex;align-items:center;gap:16px;max-width:1040px;margin:0 auto;padding:14px clamp(16px,4vw,32px);border-bottom:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:10px;text-decoration:none}.brand img{border-radius:50%}
.brand b{display:block;font-size:17px;line-height:1.2}.brand small{display:block;font-size:12px;color:var(--ink2);line-height:1.3}
.top nav{display:flex;gap:16px;margin-left:auto;font-size:14px;color:var(--ink2)}.top nav a{text-decoration:none}.top nav a:hover{color:var(--ink)}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid var(--cove);outline-offset:2px}
.wrap{max-width:1040px;margin:0 auto;padding:0 clamp(16px,4vw,32px)}.narrow{max-width:744px}.top{max-width:744px}
.crumbs ol{list-style:none;display:flex;flex-wrap:wrap;gap:6px;padding:0;margin:18px 0 0;font-size:13px;color:var(--ink2)}
.crumbs li+li::before{content:"›";margin-right:6px}.crumbs a{text-decoration:none}.crumbs a:hover{text-decoration:underline}
.phead{margin:26px 0 24px}.phead h1{font-size:clamp(26px,4vw,36px);line-height:1.35;letter-spacing:-.02em;margin:8px 0 18px}
.phead>p{margin:0;color:var(--ink2);max-width:60ch;font-size:16px}
.cat{display:inline-block;font-size:13px;font-weight:700;color:var(--cove);text-decoration:none}
.byline{display:flex;align-items:center;gap:10px;padding-bottom:20px;border-bottom:1px solid var(--line);font-size:13px;color:var(--ink2)}
.byline img{border-radius:50%}.byline b{display:block;color:var(--ink);font-size:15px}
.tabs{display:flex;flex-wrap:wrap;gap:4px 18px;margin:0 0 8px;border-bottom:1px solid var(--line)}
.tabs a{padding:10px 0;text-decoration:none;font-weight:600;font-size:15px;color:var(--ink2);border-bottom:2px solid transparent;margin-bottom:-1px}
.tabs a[aria-current]{color:var(--ink);border-bottom-color:var(--ink)}
.cards{list-style:none;padding:0;margin:0 0 40px}
.card a{display:grid;grid-template-columns:1fr 132px;gap:20px;align-items:center;padding:24px 0;border-bottom:1px solid var(--line);text-decoration:none}
.card img{width:132px;height:132px;object-fit:cover;border-radius:10px}
.card h3{margin:4px 0 6px;font-size:19px;line-height:1.45}.card p{margin:0;font-size:15px;line-height:1.6;color:var(--ink2);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card time{display:block;margin-top:8px;font-size:13px;color:var(--ink2)}
@media (hover:hover){.card a:hover h3{text-decoration:underline;text-underline-offset:4px}}
.empty{padding:56px 24px;text-align:center;color:var(--ink2);margin-bottom:40px}.empty p{margin:4px 0}
.pager{display:flex;gap:6px;justify-content:center;margin:0 0 40px}.pager a{min-width:36px;text-align:center;padding:4px 8px;border-radius:6px;text-decoration:none;color:var(--ink2)}.pager a[aria-current]{background:var(--ink);color:#fff}
.post{max-width:680px;margin:0 auto}
.hero{margin:0 0 8px}.hero img{width:100%;border-radius:12px}
.body p,.body li,.summary li,.faq p,.cpn p,.cpn small,.body figcaption,.card p,.feat p,.author p,.place li{text-wrap:pretty}
h1,h2,h3,.card h3,.feat h2,.faq summary{text-wrap:balance}

.summary{background:var(--soft);border-radius:12px;padding:18px 22px;margin:24px 0}.summary b{display:block;margin-bottom:4px}.summary ul{margin:0;padding-left:1.2em}.summary li{margin:2px 0;font-size:16px}
.toc{margin:0 0 28px;padding:14px 22px;border:1px solid var(--line);border-radius:12px;font-size:15px}.toc b{font-size:14px;color:var(--ink2)}.toc ol{margin:4px 0 0;padding-left:1.3em}.toc a{text-decoration:none}.toc a:hover{text-decoration:underline}
.body h2,.post>section h2{font-size:23px;line-height:1.45;margin:52px 0 14px;scroll-margin-top:24px}
.body h2::before{content:"";display:block;width:28px;height:4px;background:var(--yolk);border-radius:2px;margin-bottom:12px}
.body h3{font-size:19px;margin:34px 0 8px}.body p{margin:0 0 18px}.body ul,.body ol{padding-left:1.3em;margin:0 0 18px}.body li{margin:0 0 6px}
.body strong{background:linear-gradient(transparent 62%,rgba(246,198,26,.45) 0)}
.body figure{margin:28px 0}.body figure img{width:100%;border-radius:12px}.body figcaption{font-size:14px;color:var(--ink2);margin-top:8px;text-align:center}
.body .tip{padding:14px 18px;border-radius:10px;background:#F7F5F1;font-size:16px}
.body .tip::before{content:"TIP  ";font-weight:800;color:var(--cove)}
.bill{list-style:none;padding:16px 20px!important;margin:0 0 22px!important;background:#FBFAF7;border:1px solid var(--line);border-radius:12px;font-size:15px}
.bill li{display:flex;justify-content:space-between;gap:12px;margin:0!important;padding:5px 0}.bill li span:last-child{white-space:nowrap}
.bill .sum{border-top:1px dashed #d8d1c6;margin-top:6px!important;padding-top:10px;font-weight:800}.bill .per{color:var(--cove);font-weight:700}
.body table{width:100%;border-collapse:collapse;margin:0 0 20px;font-size:15px}.body th,.body td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--line)}
.faq{margin-top:52px}.faq h2{font-size:23px}.faq details{border-bottom:1px solid var(--line);padding:14px 0}.faq summary{cursor:pointer;font-weight:700}.faq p{margin:8px 0 0;color:#433d36}
.place{margin:44px 0 0;border:1px solid var(--line);border-radius:14px;overflow:hidden;font-size:15px}
.pl-head{display:flex;align-items:center;gap:12px;padding:16px 18px;background:var(--soft)}.pl-head img{border-radius:50%}.pl-head b{display:block;font-size:18px}.pl-head span{font-size:13px;color:var(--ink2)}
.place ul{list-style:none;margin:0;padding:10px 18px}.place li{display:grid;grid-template-columns:5.5em 1fr;gap:8px;padding:6px 0;line-height:1.6}.place li b{color:var(--ink2);font-weight:600}
.pl-btn{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--line)}.pl-btn a{padding:12px 4px;text-align:center;text-decoration:none;font-weight:700;font-size:14px}.pl-btn a+a{border-left:1px solid var(--line)}
@media (hover:hover){.pl-btn a:hover{background:var(--soft)}}
.cpn{display:flex;gap:12px;align-items:flex-start;margin:0 0 24px;padding:14px 16px;border:1.5px dashed #E9C23A;border-radius:12px;background:#FFFCEF}
.cpn .tag{flex:none;margin-top:3px;padding:1px 7px;border-radius:5px;background:#03C75A;color:#fff;font-size:12px;font-weight:800;line-height:1.7}
.cpn b{display:block;font-size:16px;line-height:1.5}.cpn p{margin:2px 0 0!important;font-size:15px;line-height:1.6}
.cpn small{display:block;margin-top:6px;font-size:12.5px;line-height:1.6;color:var(--ink2)}.cpn small a{color:#03A94F;font-weight:700}
.bill .cpl{color:#03A94F;border-top:1px dashed #d8d1c6;margin-top:6px!important;padding-top:10px}.bill .cp{color:#03A94F}
.feat{display:block;text-decoration:none;padding:24px 0;border-bottom:1px solid var(--line)}.feat img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:12px;margin-bottom:14px}
.feat h2{font-size:22px;line-height:1.45;margin:4px 0 6px}.feat p{margin:0;font-size:15px;line-height:1.65;color:var(--ink2)}.feat time{display:block;margin-top:8px;font-size:13px;color:var(--ink2)}
@media (hover:hover){.feat:hover h2{text-decoration:underline;text-underline-offset:4px}}
.author{display:flex;gap:14px;margin:28px 0 0;padding:20px;border-radius:14px;background:#F7F5F1}.author img{flex:none;border-radius:50%;width:56px;height:56px}
.author b{font-size:16px}.author p{margin:4px 0 0;font-size:14px;line-height:1.7;color:#4a443d}.author .al{display:flex;flex-wrap:wrap;gap:4px 14px;margin-top:8px}.author .al a{font-weight:700;color:var(--ink);font-size:13px}
.bar{display:none}
@media (max-width:640px){.bar{display:grid;grid-template-columns:1fr 1fr 72px;position:fixed;left:0;right:0;bottom:0;z-index:10;background:#fff;border-top:1px solid var(--line);padding:8px 10px calc(8px + env(safe-area-inset-bottom));gap:6px}
.bar a{display:flex;align-items:center;justify-content:center;min-height:44px;border-radius:10px;font-size:14px;font-weight:800;text-decoration:none;background:#F4F2EE}.bar a:first-child{background:var(--ink);color:#fff}
body:has(.bar){padding-bottom:72px}}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:28px 0 0}.tags span{font-size:13px;color:var(--ink2);background:#F4F2EE;border-radius:999px;padding:4px 10px}
.share{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:20px 0 0;font-size:13px;color:var(--ink2)}
.share button{font:inherit;font-weight:700;color:var(--ink);background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 14px;cursor:pointer}
.cta{display:flex;flex-wrap:wrap;gap:14px;justify-content:space-between;align-items:center;margin:44px auto;padding:20px 22px;background:var(--soft);border-radius:14px;max-width:680px}
.cta b{font-size:17px}.cta p{margin:2px 0 0;font-size:14px;color:var(--ink2);max-width:46ch;line-height:1.6}.ctab{display:flex;flex-wrap:wrap;gap:6px}
.btn{display:inline-flex;align-items:center;gap:5px;padding:8px 14px;border-radius:999px;background:var(--ink);color:#fff;font-weight:700;font-size:14px;text-decoration:none;white-space:nowrap}.btn svg{width:11px;height:11px}.btn.ghost{background:#fff;color:var(--ink);border:1px solid var(--line)}
.related{max-width:680px;margin:0 auto}.related h2{font-size:19px;margin:0 0 4px}
.foot{border-top:1px solid var(--line);margin-top:48px;padding:28px 0 60px;font-size:13px;color:var(--ink2)}
.foot .wrap{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}.foot b{display:block;color:var(--ink)}
.copy{text-align:center;margin:20px 0 0}
@media (max-width:640px){body{font-size:16px}.top nav{display:none}.card a{grid-template-columns:1fr 96px;gap:14px;padding:18px 0}.card img{width:96px;height:96px}.card h3{font-size:17px}.place li{grid-template-columns:1fr;gap:0}.pl-btn{grid-template-columns:1fr 1fr}.pl-btn a:nth-child(3){border-left:0}.pl-btn a:nth-child(n+3){border-top:1px solid var(--line)}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
'''
JS = '''(function(){var b=document.querySelector('[data-share]');if(!b)return;b.addEventListener('click',function(){var u=location.href,t=document.title;if(navigator.share){navigator.share({title:t,url:u}).catch(function(){});return;}if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){b.textContent='링크를 복사했어요';setTimeout(function(){b.textContent='링크 공유';},2000);});}});})();
'''

def run():
    os.makedirs(os.path.join(OUT, 'blog'), exist_ok=True)
    # 이전 생성물 정리 (글 폴더, 카테고리, 페이지)
    import shutil
    for n in os.listdir(os.path.join(OUT, 'blog')):
        pth = os.path.join(OUT, 'blog', n)
        if os.path.isdir(pth): shutil.rmtree(pth)
    open(os.path.join(OUT, 'blog', 'blog.css'), 'w', encoding='utf-8').write(CSS)
    open(os.path.join(OUT, 'blog', 'blog.js'), 'w', encoding='utf-8').write(JS)
    listing(posts, '/blog/', '탄토탄토 블로그', '건대입구역 이탈리안 레스토랑 탄토탄토가 연말 약속, 모임, 데이트, 가족 외식에 맞춘 이용 팁과 메뉴 이야기를 전해요.',
            [('홈', '/'), ('블로그', None)], None, 1)
    for k, (n, intro) in CATS.items():
        items = [p for p in posts if p['category'] == k]
        if items:
            listing(items, f'/blog/category/{k}/', n, intro, [('홈', '/'), ('블로그', '/blog/'), (n, None)], k, 3)
    for p in posts: post_page(p)
    # RSS
    items = ''.join(f'<item><title>{esc(p["title"])}</title><link>{SITE}/blog/{p["slug"]}/</link><guid>{SITE}/blog/{p["slug"]}/</guid><pubDate>{p["date"]}</pubDate><description>{esc(p["desc"])}</description></item>' for p in posts)
    open(os.path.join(OUT, 'blog', 'feed.xml'), 'w', encoding='utf-8').write(
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>탄토탄토 블로그</title><link>{SITE}/blog/</link><description>건대입구역 이탈리안 레스토랑 탄토탄토 블로그</description>{items}</channel></rss>\n')
    # 사이트맵: 글이 있을 때만 블로그 URL 추가
    sp = os.path.join(OUT, 'sitemap.xml'); s = open(sp, encoding='utf-8').read()
    s = re.sub(r' <url><loc>https://tantotanto\.store/blog/[^\n]*\n', '', s)
    if posts:
        add = f' <url><loc>{SITE}/blog/</loc><lastmod>{posts[0].get("updated", posts[0]["date"])}</lastmod></url>\n'
        for k in CATS:
            its = [p for p in posts if p['category'] == k]
            if its: add += f' <url><loc>{SITE}/blog/category/{k}/</loc><lastmod>{max(p.get("updated", p["date"]) for p in its)}</lastmod></url>\n'
        for p in posts:
            add += f' <url><loc>{SITE}/blog/{p["slug"]}/</loc><lastmod>{p.get("updated", p["date"])}</lastmod>{"".join(f"<image:image><image:loc>{SITE}/img/{x}</image:loc></image:image>" for x in body_images(p))}</url>\n'
        s = s.replace('</urlset>', add + '</urlset>')
    open(sp, 'w', encoding='utf-8').write(s)
    # llms.txt
    lp = os.path.join(OUT, 'llms.txt'); l = open(lp, encoding='utf-8').read()
    l = re.sub(r'\n## 블로그\n.*', '', l, flags=re.S).rstrip() + '\n'
    if posts:
        l += '\n## 블로그\n' + ''.join(f'- [{p["title"]}]({SITE}/blog/{p["slug"]}/): {p["desc"]}\n' for p in posts)
    open(lp, 'w', encoding='utf-8').write(l)
    print('blog: posts', len(posts))

run()
