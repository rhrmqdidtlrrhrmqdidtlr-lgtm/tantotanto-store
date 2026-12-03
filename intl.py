# 외국어 페이지(/en/ /ja/ /zh/) 생성. build.py 실행 뒤에 실행.
import json, os, copy, html
import menu_data as m

OUT = '/home/claude/tantotanto'
SITE = 'https://tantotanto.store'
TODAY = '2026-11-26'
LOGO = ('<svg class="mk" viewBox="0 0 1109 621" aria-hidden="true"><path d="M1 131H1107V276H807V620H663V276H254V620H111V276H1Z"/>'
        '<path d="M363 0H495V294.5A47.5 54 0 0 0 542.5 348.5H557V488H539A176 178 0 0 1 363 310Z"/>'
        '<path transform="translate(552 0)" d="M363 0H495V294.5A47.5 54 0 0 0 542.5 348.5H557V488H539A176 178 0 0 1 363 310Z"/></svg>')
GMAP = 'https://www.google.com/maps/place/?q=place_id:ChIJ1ZfJBdClfDURNxgI5aD3f-I'
NMAP = 'https://map.naver.com/p/search/%ED%83%84%ED%86%A0%ED%83%84%ED%86%A0%20%EA%B1%B4%EB%8C%80'
CT = 'https://www.catchtable.net/shop/tantotanto_ku'
NV = 'https://naver.me/5D8tWduC'
IG = 'https://www.instagram.com/tantotanto_ku'

# 메뉴 이름 번역 (slug: (ja, zh))
TR = {
 'steak-cream-pasta': ('サーロインステーキ・クリームパスタ', '西冷牛排奶油意面'),
 'shakshuka': ('シャクシュカ（エッグインヘル）', '北非蛋（地狱蛋）'),
 'myeongran-aglio-olio': ('明太子アーリオオーリオ', '明太子蒜香橄榄油意面'),
 'brie-basil-gnocchi': ('ブリーチーズとバジルのニョッキ', '布里奶酪罗勒团子'),
 'house-steak': ('ハウスステーキ', '招牌牛排'),
 'minari-vongole': ('セリのボンゴレ', '水芹蛤蜊意面'),
 'black-truffle-cream': ('黒トリュフクリームパスタ', '黑松露奶油意面'),
 'lasagna': ('ラザニア', '千层面'),
 'truffle-aglio-olio': ('トリュフ・アーリオオーリオ', '松露蒜香橄榄油意面'),
 'toowoomba': ('トゥーンバパスタ', '图文巴奶油虾仁意面'),
 'spicy-cream-pasta': ('スパイシークリームパスタ', '香辣奶油意面'),
 'scallop-cream-pasta': ('ホタテのクリームパスタ', '扇贝奶油意面'),
 'burrata-pomodoro': ('ブッラータのポモドーロ', '布拉塔奶酪番茄意面'),
 'salmon-steak-rose': ('サーモンステーキのロゼパスタ', '三文鱼排玫瑰酱意面'),
 'seafood-tomato': ('シーフードトマトパスタ', '海鲜番茄意面'),
 'shrimp-rose-pasta': ('エビのロゼパスタ', '鲜虾玫瑰酱意面'),
 'tanto-kimchi-fried-rice': ('タント・キムチチャーハン', 'Tanto 泡菜炒饭'),
 'minari-steak-rice-pot': ('セリとステーキの釜飯', '水芹牛排石锅饭'),
 'tomato-steak-risotto': ('トマトステーキリゾット', '番茄牛排烩饭'),
 'scallop-rose-risotto': ('ホタテのロゼリゾット', '扇贝玫瑰酱烩饭'),
 'perilla-cream-risotto': ('エゴマクリームリゾット', '紫苏奶油烩饭'),
 'bbq-chop-steak': ('BBQチョップステーキ＆トリュフフライ', 'BBQ 肉排配松露薯条'),
 'black-pepper-chop-steak': ('ブラックペッパーチョップステーキ＆トリュフフライ', '黑胡椒肉排配松露薯条'),
 'gambas': ('ガンバス（エビのアヒージョ）', '西班牙蒜香虾'),
 'steak-salad': ('ステーキサラダ', '牛排沙拉'),
 'fruit-ricotta-salad': ('季節のフルーツとリコッタのサラダ', '时令水果乳清奶酪沙拉'),
 'burrata-rucola-salad': ('ブッラータとルッコラのサラダ', '布拉塔奶酪芝麻菜沙拉'),
}
# 대표 메뉴 한 줄 설명 (en, ja, zh)
SIGD = {
 'steak-cream-pasta': ('Spicy cream tagliatelle topped with 100 g of striploin. Our best seller.', 'ピリ辛クリームのタリアテッレにサーロイン100g。一番人気です。', '微辣奶油宽面配西冷牛排100克，店内人气第一。'),
 'shakshuka': ('Spicy tomato sauce with short pasta and three poached eggs, served with baguette.', 'ピリ辛トマトソースにショートパスタと落とし卵3個、バゲット付き。', '香辣番茄酱配短意面和三颗水波蛋，附法棍。'),
 'myeongran-aglio-olio': ('Salty pollock roe and shishito peppers in olive oil. Light, not greasy.', '明太子とししとうのオイルパスタ。あっさりした味です。', '明太子配青椒的橄榄油意面，清爽不腻。'),
 'brie-basil-gnocchi': ('Basil gnocchi with brie cheese and sun-dried tomatoes.', 'バジルのニョッキにブリーチーズとドライトマト。', '罗勒团子配布里奶酪和油渍番茄干。'),
 'house-steak': ('200 g Australian striploin with grilled vegetables.', 'オーストラリア産サーロイン200gと焼き野菜。', '澳洲西冷牛排200克配烤蔬菜。'),
}
SIGS = [s[0] for s in m.SIG]
ALL = {}
for s in m.SIG: ALL[s[0]] = (s[2], s[3], s[4])
for c in m.CATS:
    for it in c[3]: ALL[it[0]] = (it[2], it[3], it[4])
CATN = {'pasta': ('Pasta', 'パスタ', '意面'), 'rice': ('Rice & Risotto', 'ライス・リゾット', '米饭·烩饭'), 'steak': ('Steak, Salad & Tapas', 'ステーキ・サラダ・タパス', '牛排·沙拉·小食')}

def won(p, lang):
    return {'en': f'KRW {p:,}', 'ja': f'{p:,}ウォン', 'zh': f'{p:,}韩元'}[lang]

L = {
 'en': dict(
   htmllang='en', ogl='en_US',
   title='TantoTanto | Italian Restaurant near Konkuk Univ. Station, Seoul (Pasta & Steak)',
   desc='TantoTanto (탄토탄토) is an Italian pasta and steak restaurant a 5-minute walk from Exit 2 of Konkuk Univ. Station in Seoul. Open daily 11:00–22:00. Pasta from KRW 14,800, free corkage for wine.',
   h1='TantoTanto', sub='Italian restaurant · 5 min from Konkuk Univ. Station, Seoul',
   lead='TantoTanto (탄토탄토) is a bright, casual Italian restaurant near Konkuk University Station in Gwangjin-gu, Seoul. We serve pasta, risotto and steak made for sharing, under orange lights with a long yellow sofa by the windows. Wine and sake are corkage-free.',
   book='Book a table', facts_t='Visit information', menu_t='Menu', sig_t='Signature dishes', full_t='Full menu',
   menu_note='Korean names are shown so you can point to them when ordering. Prices include VAT.',
   way_t='How to get here', faq_t='FAQ', links_t='Find us online', ko='한국어',
   facts=[
    ('Address', '2F, 49 Achasan-ro 33-gil, Gwangjin-gu, Seoul<br><span class="ko">서울 광진구 아차산로33길 49 2층</span>'),
    ('Nearest station', 'Konkuk Univ. Station (Line 2 & 7), Exit 2 — 5-minute walk, about 350 m'),
    ('Hours', 'Daily 11:00–22:00, no regular closing day'),
    ('Break time', 'Mon–Fri 15:00–17:00 · Sat–Sun 15:00–16:00'),
    ('Last order', 'Lunch 14:30 (weekdays) / 14:50 (weekends) · Dinner 20:50'),
    ('Price', 'About KRW 10,000–30,000 per person. Pasta from KRW 14,800, House Steak KRW 32,800'),
    ('Reservations', 'CatchTable or Naver, up to 6 guests. For 7 or more, call +82-2-2039-2915'),
    ('Corkage', 'Free for wine and sake · whisky KRW 30,000 per bottle'),
    ('Kids', 'Welcome, high chairs available'),
    ('Parking', 'No private parking. Paid public lot nearby (Hanareum 528 / 한아름 528주차장)'),
    ('Phone', '+82-2-2039-2915'),
   ],
   way=['Take Exit 2 of Konkuk Univ. Station and walk straight along the main road, past Olive Young, Baskin Robbins and Daiso.',
        'At Mega MGC Coffee (메가MGC커피), turn left into the side street at the crosswalk corner.',
        'At Siseon (시선), turn right and walk up a little.',
        'TantoTanto is on the 2nd floor of the building on your left. About 5 minutes in total.'],
   faq=[('Do I need a reservation?', 'Walk-ins are welcome, but weekend evenings fill up. Book on CatchTable or Naver for up to 6 guests, or call +82-2-2039-2915 for 7 or more.'),
        ('Can I order without speaking Korean?', 'Yes. Every dish on this page is listed with its Korean name, so you can show it to our staff.'),
        ('Can I bring my own wine?', 'Yes. Corkage is free for wine and sake. Whisky is KRW 30,000 per bottle.'),
        ('Is it good for kids?', 'Yes. Kids are welcome and we have high chairs.'),
        ('How much does a meal cost?', 'Most guests spend KRW 10,000–30,000 per person. Pasta starts at KRW 14,800 and the House Steak is KRW 32,800.'),
        ('How do I get there from Konkuk Univ. Station?', 'Take Exit 2 of Konkuk Univ. Station (Line 2 & 7) and walk about 5 minutes (350 m). We are on the 2nd floor, and the building has an elevator.'),
        ('What are your opening hours?', 'Open daily 11:00–22:00 with no regular closing day. Break time is 15:00–17:00 on weekdays and 15:00–16:00 on weekends. Last order is 14:30 (weekday lunch), 14:50 (weekend lunch) and 20:50 (dinner).'),
        ('Do you serve steak?', 'Yes. The House Steak is a 200 g Australian striploin for KRW 32,800. Pasta and risotto topped with 100 g of striploin are KRW 19,800.'),
        ('Is lunch cheaper than dinner?', 'No, lunch and dinner prices are the same. We open at 11:00 every day.'),
        ('Is it good for a date or a group?', 'Yes. There are four window sofa booths for 2–6 people and cozy tables for two. Online booking takes up to 6 guests; for 7 or more, please call.')],
   links=[('Google Maps', GMAP), ('Naver Map', NMAP), ('CatchTable (booking)', CT), ('Instagram', IG)],
 ),
 'ja': dict(
   htmllang='ja', ogl='ja_JP',
   title='タントタント（탄토탄토）| 建大入口駅のイタリアン パスタ・ステーキ｜ソウル',
   desc='ソウル・建大入口駅2番出口から徒歩5分のイタリアンレストラン「タントタント（탄토탄토）」。毎日11:00〜22:00営業。パスタ14,800ウォンから、ワインの持ち込み無料。',
   h1='タントタント', sub='イタリアン · ソウル 建大入口駅から徒歩5分',
   lead='タントタント（탄토탄토）は、ソウル広津区・建大入口駅近くにあるカジュアルなイタリアンレストランです。オレンジの照明と窓際の黄色いソファの店内で、みんなでシェアできるパスタ、リゾット、ステーキをご用意しています。ワインと日本酒の持ち込みは無料です。',
   book='予約する', facts_t='店舗情報', menu_t='メニュー', sig_t='おすすめメニュー', full_t='全メニュー',
   menu_note='注文の際に指さしできるよう、韓国語のメニュー名も載せています。価格は税込みです。',
   way_t='アクセス', faq_t='よくある質問', links_t='公式リンク', ko='한국어',
   facts=[
    ('住所', 'ソウル特別市 広津区 峨嵯山路33ギル 49 2階<br><span class="ko">서울 광진구 아차산로33길 49 2층</span>'),
    ('最寄り駅', '建大入口駅（2号線・7号線）2番出口から徒歩5分（約350m）'),
    ('営業時間', '毎日 11:00〜22:00（定休日なし）'),
    ('ブレイクタイム', '平日 15:00〜17:00 ・ 土日 15:00〜16:00'),
    ('ラストオーダー', 'ランチ 平日14:30 / 土日14:50 ・ ディナー 20:50'),
    ('予算', '1人 約10,000〜30,000ウォン。パスタ14,800ウォンから、ハウスステーキ32,800ウォン'),
    ('予約', 'CatchTable・NAVER予約（6名まで）。7名以上は電話 +82-2-2039-2915'),
    ('持ち込み', 'ワイン・日本酒は無料、ウイスキーは1本30,000ウォン'),
    ('お子さま連れ', '歓迎、ベビーチェアあり'),
    ('駐車場', '専用駐車場なし。近くの有料駐車場（한아름 528주차장）をご利用ください'),
    ('電話', '+82-2-2039-2915'),
   ],
   way=['建大入口駅2番出口を出て、大通りをまっすぐ進みます（オリーブヤング、サーティワン、ダイソーを通過）。',
        'メガMGCコーヒー（메가MGC커피）の角で、横断歩道のある路地へ左に入ります。',
        '「시선（シソン）」の前で右に曲がり、少し上ります。',
        '左手の建物の2階がタントタントです。駅から徒歩約5分です。'],
   faq=[('予約は必要ですか？', '予約なしでも入店できますが、週末の夜は混み合います。CatchTableまたはNAVER予約で6名まで予約できます。7名以上はお電話ください。'),
        ('韓国語が話せなくても注文できますか？', 'はい。このページのメニューには韓国語名も載っているので、スタッフに見せて注文できます。'),
        ('ワインを持ち込めますか？', 'はい。ワインと日本酒は持ち込み無料です。ウイスキーは1本30,000ウォンです。'),
        ('子ども連れでも大丈夫ですか？', 'はい。お子さま歓迎で、ベビーチェアもあります。'),
        ('予算はどのくらいですか？', '1人あたり約10,000〜30,000ウォンです。パスタは14,800ウォンから、ハウスステーキは32,800ウォンです。'),
        ('建大入口駅からの行き方は？', '建大入口駅（2号線・7号線）2番出口から徒歩約5分（約350m）です。お店は2階で、エレベーターがあります。'),
        ('営業時間は？', '毎日11:00〜22:00、定休日はありません。ブレイクタイムは平日15:00〜17:00、土日15:00〜16:00です。ラストオーダーはランチ平日14:30・土日14:50、ディナー20:50です。'),
        ('ステーキはありますか？', 'はい。ハウスステーキはオーストラリア産サーロイン200gで32,800ウォンです。サーロイン100gをのせたパスタやリゾットは19,800ウォンです。'),
        ('ランチはディナーより安いですか？', 'ランチとディナーは同じ価格です。毎日11:00に開店します。'),
        ('デートやグループにも向いていますか？', 'はい。窓際のソファ席が4つ（2〜6名）と2人用テーブルがあります。オンライン予約は6名まで、7名以上はお電話ください。')],
   links=[('Googleマップ', GMAP), ('NAVERマップ', NMAP), ('CatchTable（予約）', CT), ('Instagram', IG)],
 ),
 'zh': dict(
   htmllang='zh-Hans', ogl='zh_CN',
   title='TantoTanto（탄토탄토）| 首尔建大入口站意大利餐厅 意面·牛排',
   desc='TantoTanto（탄토탄토）是位于首尔建大入口站2号出口步行5分钟的意大利餐厅。每天11:00–22:00营业，意面14,800韩元起，自带葡萄酒免开瓶费。',
   h1='TantoTanto', sub='意大利餐厅 · 首尔建大入口站步行5分钟',
   lead='TantoTanto（탄토탄토）是一家位于首尔广津区建大入口站附近的休闲意大利餐厅。店内有橙色灯光和靠窗的黄色长沙发，提供适合分享的意面、烩饭和牛排。自带葡萄酒和清酒免开瓶费。',
   book='预约', facts_t='店铺信息', menu_t='菜单', sig_t='招牌菜', full_t='全部菜单',
   menu_note='菜单附有韩文名称，点餐时可直接指给店员看。价格已含税。',
   way_t='交通指南', faq_t='常见问题', links_t='官方链接', ko='한국어',
   facts=[
    ('地址', '首尔特别市 广津区 峨嵯山路33街 49 2层<br><span class="ko">서울 광진구 아차산로33길 49 2층</span>'),
    ('最近地铁站', '建大入口站（2号线、7号线）2号出口，步行5分钟（约350米）'),
    ('营业时间', '每天 11:00–22:00，无固定休息日'),
    ('休息时间', '周一至周五 15:00–17:00 · 周六日 15:00–16:00'),
    ('最后点餐', '午餐 工作日14:30 / 周末14:50 · 晚餐 20:50'),
    ('人均', '约10,000–30,000韩元。意面14,800韩元起，招牌牛排32,800韩元'),
    ('预约', 'CatchTable 或 NAVER 预约（最多6人）。7人以上请致电 +82-2-2039-2915'),
    ('自带酒水', '葡萄酒、清酒免开瓶费，威士忌每瓶30,000韩元'),
    ('儿童', '欢迎带孩子，提供儿童座椅'),
    ('停车', '无专用停车场，可使用附近收费停车场（한아름 528주차장）'),
    ('电话', '+82-2-2039-2915'),
   ],
   way=['从建大入口站2号出口出来，沿大路直走，经过 Olive Young、Baskin Robbins 和 Daiso。',
        '在 Mega MGC Coffee（메가MGC커피）的路口，左转进入有人行横道的小巷。',
        '在“시선”店前右转，再往上走一点。',
        '左手边建筑的2楼就是 TantoTanto，从车站步行约5分钟。'],
   faq=[('需要预约吗？', '不预约也可以用餐，但周末晚上人较多。可通过 CatchTable 或 NAVER 预约（最多6人），7人以上请致电。'),
        ('不会说韩语可以点餐吗？', '可以。本页菜单都附有韩文名称，直接给店员看即可。'),
        ('可以自带葡萄酒吗？', '可以。葡萄酒和清酒免开瓶费，威士忌每瓶30,000韩元。'),
        ('适合带孩子吗？', '适合。欢迎带孩子用餐，店内有儿童座椅。'),
        ('人均消费多少？', '人均约10,000–30,000韩元。意面14,800韩元起，招牌牛排32,800韩元。'),
        ('从建大入口站怎么走？', '从建大入口站（2号线、7号线）2号出口步行约5分钟（约350米）。餐厅在2楼，大楼有电梯。'),
        ('营业时间是？', '每天11:00–22:00，无固定休息日。休息时间：工作日15:00–17:00，周末15:00–16:00。最后点餐：午餐工作日14:30、周末14:50，晚餐20:50。'),
        ('有牛排吗？', '有。招牌牛排为200克澳洲西冷，32,800韩元。配100克西冷的意面和烩饭为19,800韩元。'),
        ('午餐比晚餐便宜吗？', '午餐和晚餐价格相同。每天11:00开门。'),
        ('适合约会或聚餐吗？', '适合。店内有4个靠窗沙发座（2–6人）和双人桌。线上预约最多6人，7人以上请致电。')],
   links=[('Google 地图', GMAP), ('NAVER 地图', NMAP), ('CatchTable（预约）', CT), ('Instagram', IG)],
 ),
}
LANGS = ['en', 'ja', 'zh']
HREF = {'ko': SITE + '/', 'en': SITE + '/en/', 'ja': SITE + '/ja/', 'zh-Hans': SITE + '/zh/'}

def alt_links():
    s = ''.join(f'<link rel="alternate" hreflang="{k}" href="{v}">\n' for k, v in HREF.items())
    return s + f'<link rel="alternate" hreflang="x-default" href="{SITE}/">\n'

def name_of(slug, lang):
    ko, en, p = ALL[slug]
    return en if lang == 'en' else TR[slug][0 if lang == 'ja' else 1]

def page(lang):
    D = L[lang]; i = LANGS.index(lang)
    url = f'{SITE}/{lang}/'
    sig = ''.join(
        f'<li><img src="../img/{s}.webp" alt="{html.escape(name_of(s, lang))}" width="480" height="480" loading="lazy">'
        f'<div><h4>{html.escape(name_of(s, lang))} <span class="ko" lang="ko">{ALL[s][0]}</span></h4>'
        f'<p>{SIGD[s][i]}</p><b>{won(ALL[s][2], lang)}</b></div></li>' for s in SIGS)
    full = ''
    for c in m.CATS:
        rows = ''.join(f'<tr><td>{html.escape(name_of(it[0], lang))}<span class="ko" lang="ko">{it[2]}</span></td><td>{won(it[4], lang)}</td></tr>' for it in c[3])
        full += f'<h4>{CATN[c[0]][i]}</h4><table>{rows}</table>'
    facts = ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in D['facts'])
    way = ''.join(f'<li>{w}</li>' for w in D['way'])
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in D['faq'])
    links = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{t}</a>' for t, u in D['links'])
    sw = ' · '.join([f'<a href="../" lang="ko" hreflang="ko">한국어</a>'] + [
        (f'<b>{n}</b>' if l == lang else f'<a href="../{l}/" lang="{L[l]["htmllang"]}" hreflang="{L[l]["htmllang"]}">{n}</a>')
        for l, n in [('en', 'English'), ('ja', '日本語'), ('zh', '中文')]])
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Restaurant", "@id": SITE + "/#restaurant", "name": "탄토탄토", "alternateName": ["TantoTanto", "Tanto Tanto", "タントタント"],
         "description": D['desc'], "url": SITE + "/", "logo": SITE + "/icon-512.png",
         "image": [SITE + "/img/steak-cream-pasta.webp", SITE + "/img/space-sofa.webp"],
         "telephone": "+82-2-2039-2915", "servesCuisine": ["Italian", "Pasta", "Steak"], "priceRange": "₩10,000~₩30,000",
         "address": {"@type": "PostalAddress", "streetAddress": "2F, 49 Achasan-ro 33-gil", "addressLocality": "Gwangjin-gu", "addressRegion": "Seoul", "postalCode": "05016", "addressCountry": "KR"},
         "menu": SITE + "/menu/", "acceptsReservations": True,
         "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "11:00", "closes": "15:00"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "17:00", "closes": "22:00"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Saturday", "Sunday"], "opens": "11:00", "closes": "15:00"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Saturday", "Sunday"], "opens": "16:00", "closes": "22:00"}],
         "sameAs": [IG, CT, NV, GMAP]},
        {"@type": "WebPage", "url": url, "name": D['title'], "inLanguage": D['htmllang'], "about": {"@id": SITE + "/#restaurant"}, "dateModified": TODAY,
         "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "/img/steak-cream-pasta.webp", "width": 960, "height": 960}},
        {"@type": "FAQPage", "inLanguage": D['htmllang'], "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in D['faq']]},
    ]}
    return f'''<!doctype html>
<html lang="{D['htmllang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{D['title']}</title>
<meta name="description" content="{html.escape(D['desc'])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
{alt_links()}<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#FFB700">
<meta property="og:type" content="website">
<meta property="og:locale" content="{D['ogl']}">
<meta property="og:site_name" content="TantoTanto 탄토탄토">
<meta property="og:title" content="{html.escape(D['title'])}">
<meta property="og:description" content="{html.escape(D['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="../fonts/pretendard.css">
<link rel="stylesheet" href="../intl.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
<body>
<header class="top"><a class="home" href="../" aria-label="TantoTanto">{LOGO}</a><nav class="sw">{sw}</nav></header>
<main>
<section class="hero">
<img src="../img/space-sofa.webp" alt="TantoTanto dining room" width="1280" height="854">
<div class="hc"><h1>{D['h1']} <span lang="ko">탄토탄토</span></h1><p class="sub">{D['sub']}</p>
<p class="lead">{D['lead']}</p>
<div class="cta"><a class="btn" href="{CT}" target="_blank" rel="noopener">{D['book']}</a><a class="btn ghost" href="{GMAP}" target="_blank" rel="noopener">Google Maps</a></div></div>
</section>
<section><h2>{D['facts_t']}</h2><dl class="facts">{facts}</dl></section>
<section><h2>{D['way_t']}</h2><ol class="way">{way}</ol></section>
<section><h2>{D['menu_t']}</h2><p class="note">{D['menu_note']}</p><h3>{D['sig_t']}</h3><ul class="sig">{sig}</ul><h3>{D['full_t']}</h3><div class="full">{full}</div></section>
<section><h2>{D['faq_t']}</h2>{faq}</section>
<section><h2>{D['links_t']}</h2><p class="links">{links}<a href="../">{D['ko']} (tantotanto.store)</a></p></section>
</main>
<footer><p>TantoTanto 탄토탄토 · 2F, 49 Achasan-ro 33-gil, Gwangjin-gu, Seoul · +82-2-2039-2915</p></footer>
</body>
</html>
'''

CSS = '''*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:#FFFAF0;color:#15110E;font-family:"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","PingFang SC","Microsoft YaHei","Noto Sans SC","Apple SD Gothic Neo",sans-serif;line-height:1.65;font-size:16px}
a{color:inherit}
.top{position:sticky;top:0;z-index:5;display:flex;justify-content:space-between;align-items:center;padding:12px 20px;background:#F6C61A}
.mk{width:54px;height:auto;fill:#15110E;display:block}
.sw{font-size:14px}.sw a{text-decoration:none;opacity:.75}.sw a:hover{opacity:1;text-decoration:underline}.sw b{font-weight:700}
main{max-width:860px;margin:0 auto;padding:0 20px 48px}
.hero{display:grid;gap:20px;margin:24px 0 8px}
.hero img{width:100%;height:auto;border-radius:14px;display:block}
h1{font-size:clamp(32px,6vw,48px);line-height:1.1;margin:0;letter-spacing:-.01em}
h1 span{white-space:nowrap;display:inline-block;font-size:.5em;font-weight:600;color:rgba(21,17,14,.6);margin-left:.3em}
.sub{margin:6px 0 0;font-weight:600;color:#F0841A}
.lead{margin:14px 0 0;max-width:66ch}
.cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.btn{display:inline-block;padding:12px 22px;border-radius:999px;background:#15110E;color:#FFFDF8;text-decoration:none;font-weight:700}
.btn.ghost{background:transparent;color:#15110E;box-shadow:inset 0 0 0 1.5px #15110E}
.btn:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #F0841A;outline-offset:2px}
section{padding-top:36px}
h2{font-size:24px;margin:0 0 14px;padding-bottom:8px;border-bottom:2px solid #15110E}
h3{font-size:18px;margin:24px 0 10px}
h4{font-size:16px;margin:0 0 4px}
.facts{display:grid;grid-template-columns:150px 1fr;gap:10px 16px;margin:0}
.facts dt{font-weight:700}.facts dd{margin:0}
.ko{display:block;font-size:13px;color:rgba(21,17,14,.6)}
h4 .ko{display:inline;margin-left:6px;font-weight:500}
.way{padding-left:1.3em;margin:0}.way li{margin:0 0 8px}
.note{font-size:14px;color:rgba(21,17,14,.7);margin:0}
.sig{list-style:none;padding:0;margin:0;display:grid;gap:14px}
.sig li{display:grid;grid-template-columns:110px 1fr;gap:14px;align-items:start;background:#FFFDF8;border:1px solid rgba(21,17,14,.12);border-radius:12px;padding:10px}
.sig img{width:110px;height:110px;object-fit:cover;border-radius:8px}
.sig p{margin:2px 0 6px;font-size:14px}
.full h4{margin-top:18px}
table{width:100%;border-collapse:collapse;font-size:15px}
td{padding:8px 0;border-bottom:1px solid rgba(21,17,14,.12);vertical-align:top}
td:last-child{text-align:right;white-space:nowrap;padding-left:12px;font-weight:600}
details{border-bottom:1px solid rgba(21,17,14,.15);padding:12px 0}
summary{cursor:pointer;font-weight:700}
details p{margin:8px 0 0}
.links{display:flex;flex-wrap:wrap;gap:10px}
.links a{padding:8px 14px;border-radius:999px;background:#FFFDF8;border:1px solid rgba(21,17,14,.2);text-decoration:none;font-size:14px}
footer{text-align:center;font-size:13px;color:rgba(21,17,14,.6);padding:24px 20px 40px}
@media (min-width:760px){.hero{grid-template-columns:1.1fr 1fr;align-items:center}}
@media (max-width:520px){.facts{grid-template-columns:1fr}.facts dt{margin-top:6px}}
'''

open(os.path.join(OUT, 'intl.css'), 'w', encoding='utf-8').write(CSS)
for lang in LANGS:
    d = os.path.join(OUT, lang); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page(lang))
    print('wrote', lang)

# 한국어 첫 페이지에 hreflang, sitemap에 외국어 페이지 추가
hp = os.path.join(OUT, 'index.html'); h = open(hp, encoding='utf-8').read()
if 'hreflang="en"' not in h:
    h = h.replace('<link rel="canonical" href="https://tantotanto.store/">\n', '<link rel="canonical" href="https://tantotanto.store/">\n' + alt_links(), 1)
    open(hp, 'w', encoding='utf-8').write(h)
sp = os.path.join(OUT, 'sitemap.xml'); s = open(sp).read()
if '/en/' not in s:
    add = ''.join(f' <url><loc>{SITE}/{l}/</loc><lastmod>{TODAY}</lastmod></url>\n' for l in LANGS)
    s = s.replace('</urlset>', add + '</urlset>'); open(sp, 'w').write(s)
print('hreflang', 'hreflang="en"' in open(hp).read(), 'sitemap', '/en/' in open(sp).read())
