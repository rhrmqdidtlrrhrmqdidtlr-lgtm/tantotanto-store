# 전체 빌드: 한국어 3페이지 → 외국어 3페이지 → 블로그 → 로고 파일 → 글꼴 서브셋
import subprocess, shutil, glob, re, os, html
R = '/home/claude'
OUT = R + '/tantotanto'
for s in ['build.py', 'intl.py', 'blog.py']:
    subprocess.run(['python3', s], cwd=R, check=True)
# 구글 애널리틱스(GA4): 모든 페이지에 측정 코드, 예약·전화 클릭은 이벤트로 기록
# 인라인 스크립트 없이 /ga.js로 두고, CSP에는 구글 분석 도메인만 추가한다.
GA_ID = 'G-F6N2XKT0ZX'
open(OUT + '/ga.js', 'w', encoding='utf-8').write(
    "window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
    "gtag('js',new Date());gtag('config','" + GA_ID + "');"
    "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;"
    "var h=a.getAttribute('href')||'';"
    "if(h.indexOf('tel:')===0)gtag('event','call_click',{link_url:h});"
    "else if(/catchtable|naver\\.me|map\\.naver|booking\\.naver|place\\.naver/.test(h))gtag('event','reservation_click',{link_url:h});},true);\n")
GA = f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>\n<script src="/ga.js"></script>\n'
G_SCRIPT = " https://*.googletagmanager.com"
G_CONN = " https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com"
for p in glob.glob(OUT + '/**/*.html', recursive=True):
    if os.path.basename(p).startswith('google'):
        continue
    t = open(p, encoding='utf-8').read()
    t = t.replace("script-src 'self';", "script-src 'self'" + G_SCRIPT + ";")
    t = t.replace("img-src 'self' data:;", "img-src 'self' data:" + G_CONN + ";")
    t = t.replace("connect-src 'self';", "connect-src 'self'" + G_CONN + ";")
    if GA_ID not in t and '</head>' in t:
        t = t.replace('</head>', GA + '</head>', 1)
    open(p, 'w', encoding='utf-8').write(t)
for f in ['og-image.jpg', 'favicon.ico', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png']:
    shutil.copy(f'{R}/logo/{f}', f'{OUT}/{f}')
# 글꼴 서브셋: 모든 HTML의 글자 + 기본 글자
chars = set()
for p in glob.glob(OUT + '/**/*.html', recursive=True) + [OUT + '/site.js', OUT + '/blog/blog.js']:
    t = open(p, encoding='utf-8').read()
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t)) + t
    chars |= set(t)
chars |= set('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ .,:;!?\'"()[]{}<>/\\|-_=+*&^%$#@~`·…–—→←↑↓₩')
open('/tmp/chars.txt', 'w', encoding='utf-8').write(''.join(sorted(chars)))
subprocess.run(['pyftsubset', '/tmp/pt/package/dist/web/variable/woff2/PretendardVariable.woff2', '--text-file=/tmp/chars.txt',
                '--flavor=woff2', '--layout-features=*', f'--output-file={OUT}/fonts/pretendard-subset.woff2'], check=True)
print('font', os.path.getsize(f'{OUT}/fonts/pretendard-subset.woff2'), 'bytes,', len(chars), 'chars')
