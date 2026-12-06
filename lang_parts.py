# Language versions: /es/, /fr/, /it/, /zh/ pages, translated <title> and meta description,
# hreflang links between the versions, and a sitemap with every language.
import re, html, json, glob, os, subprocess, datetime
from seo_parts import DOMAIN, SITE, _clean
import legal_parts as LG

LANGS = ['es', 'fr', 'it', 'zh']
LOCALE = {'en': 'en_US', 'es': 'es_ES', 'fr': 'fr_FR', 'it': 'it_IT', 'zh': 'zh_CN'}

HOME_T = {
    'en': 'Morocco Royal Trips | Private Tours &amp; Sahara Desert Trips in Morocco',
    'es': 'Morocco Royal Trips | Viajes privados y excursiones al desierto del Sáhara en Marruecos',
    'fr': 'Morocco Royal Trips | Circuits privés et excursions dans le désert du Sahara au Maroc',
    'it': 'Morocco Royal Trips | Tour privati e viaggi nel deserto del Sahara in Marocco',
    'zh': 'Morocco Royal Trips | 摩洛哥私人定制游与撒哈拉沙漠之旅',
}
# titles of the fixed pages (before " · Morocco Royal Trips")
PAGE_T = {
    'blog.html':    {'es': 'Blog de viajes', 'fr': 'Blog voyage', 'it': 'Blog di viaggio', 'zh': '旅行博客'},
    'about.html':   {'es': 'Quiénes somos', 'fr': 'Qui sommes-nous', 'it': 'Chi siamo', 'zh': '关于我们'},
    'contact.html': {'es': 'Contacto', 'fr': 'Contact', 'it': 'Contatti', 'zh': '联系我们'},
    'merzouga.html': {'es': 'Actividades en Merzouga', 'fr': 'Activités à Merzouga', 'it': 'Attività a Merzouga', 'zh': '梅尔祖卡沙漠活动'},
    'agafay.html':  {'es': 'Actividades en el desierto de Agafay', 'fr': 'Activités dans le désert d\'Agafay', 'it': 'Attività nel deserto di Agafay', 'zh': '阿加菲沙漠活动'},
    'privacy.html': {'es': 'Política de privacidad', 'fr': 'Politique de confidentialité', 'it': 'Informativa sulla privacy', 'zh': '隐私政策'},
    'terms.html':   {'es': 'Términos y condiciones', 'fr': 'Conditions générales', 'it': 'Termini e condizioni', 'zh': '条款与条件'},
    'faq.html':     {'es': 'Preguntas frecuentes · Viajes privados en Marruecos', 'fr': 'FAQ · Circuits privés au Maroc', 'it': 'Domande frequenti · Tour privati in Marocco', 'zh': '常见问题 · 摩洛哥私人定制游'},
}
FIX = {
    'index.html': {
        'es': 'Viajes privados por Marruecos con un equipo local: campamentos en el desierto de Merzouga y Erg Chigaga, ciudades imperiales, el Atlas y excursiones desde Marrakech y Fez.',
        'fr': 'Circuits privés au Maroc avec une équipe locale : camps dans le désert à Merzouga et Erg Chigaga, villes impériales, Atlas et excursions depuis Marrakech et Fès.',
        'it': 'Tour privati in Marocco con un team locale: campi nel deserto di Merzouga ed Erg Chigaga, città imperiali, Atlante ed escursioni da Marrakech e Fès.',
        'zh': '由本地团队打造的摩洛哥私人定制游：梅尔祖卡和契加加沙丘的沙漠营地、皇城、阿特拉斯山，以及从马拉喀什和非斯出发的一日游。'},
    'about.html': {
        'es': 'Conozca MoroccoRoyalTrips, un operador turístico local marroquí que crea viajes privados y a medida por todo Marruecos.',
        'fr': 'Découvrez MoroccoRoyalTrips, un voyagiste marocain local qui crée des voyages privés et sur mesure dans tout le Maroc.',
        'it': 'Scoprite MoroccoRoyalTrips, un tour operator marocchino locale che crea viaggi privati e su misura in tutto il Marocco.',
        'zh': '认识 MoroccoRoyalTrips：一家摩洛哥本地旅行社，为您打造遍及摩洛哥的私人定制旅程。'},
    'contact.html': {
        'es': 'Organice su viaje privado por Marruecos. Envíenos sus fechas y deseos y le responderemos personalmente con un itinerario y presupuesto a medida, gratis.',
        'fr': 'Préparez votre circuit privé au Maroc. Envoyez-nous vos dates et vos envies : nous répondons personnellement avec un itinéraire et un devis sur mesure gratuits.',
        'it': 'Organizzate il vostro tour privato in Marocco. Inviateci date e desideri: rispondiamo personalmente con un itinerario e un preventivo su misura gratuiti.',
        'zh': '规划您的摩洛哥私人之旅。告诉我们您的日期和想法，我们会亲自回复，免费为您定制行程和报价。'},
    'blog.html': {
        'es': 'Guías de viaje de Marruecos escritas por nuestro equipo local: el Sáhara, Marrakech, Fez, Chefchaouen, gastronomía, costumbres, viajes en familia y consejos prácticos.',
        'fr': 'Guides de voyage au Maroc écrits par notre équipe locale : le Sahara, Marrakech, Fès, Chefchaouen, la cuisine, les coutumes, les voyages en famille et des conseils pratiques.',
        'it': 'Guide di viaggio sul Marocco scritte dal nostro team locale: il Sahara, Marrakech, Fès, Chefchaouen, la cucina, le usanze, i viaggi in famiglia e consigli pratici.',
        'zh': '由我们本地团队撰写的摩洛哥旅行指南：撒哈拉、马拉喀什、非斯、舍夫沙万、美食、习俗、亲子游和实用贴士。'},
    'faq.html': {
        'es': 'Respuestas a las preguntas más frecuentes sobre reservar un viaje privado en Marruecos: depósito, pago, qué incluye, campamentos en el desierto, visados y más.',
        'fr': 'Réponses aux questions les plus fréquentes sur la réservation d\'un circuit privé au Maroc : acompte, paiement, ce qui est inclus, camps du désert, visas et plus.',
        'it': 'Risposte alle domande più frequenti per prenotare un tour privato in Marocco: acconto, pagamento, cosa è incluso, campi nel deserto, visti e altro.',
        'zh': '关于预订摩洛哥私人游的常见问题解答：定金、付款、费用包含内容、沙漠营地、签证等。'},
    'privacy.html': {
        'es': 'Cómo MoroccoRoyalTrips recoge, utiliza y protege sus datos personales cuando nos contacta o reserva un viaje privado en Marruecos.',
        'fr': 'Comment MoroccoRoyalTrips collecte, utilise et protège vos données personnelles lorsque vous nous contactez ou réservez un circuit privé au Maroc.',
        'it': 'Come MoroccoRoyalTrips raccoglie, utilizza e protegge i vostri dati personali quando ci contattate o prenotate un tour privato in Marocco.',
        'zh': 'MoroccoRoyalTrips 在您联系我们或预订摩洛哥私人游时，如何收集、使用和保护您的个人信息。'},
    'terms.html': {
        'es': 'Condiciones de reserva de los viajes privados de MoroccoRoyalTrips en Marruecos: presupuestos, depósito, pago a la llegada, qué incluye el precio y cambios.',
        'fr': 'Conditions de réservation des circuits privés MoroccoRoyalTrips au Maroc : devis, acompte, paiement à l\'arrivée, ce que comprend le prix et modifications.',
        'it': 'Condizioni di prenotazione dei tour privati MoroccoRoyalTrips in Marocco: preventivi, acconto, pagamento all\'arrivo, cosa include il prezzo e modifiche.',
        'zh': 'MoroccoRoyalTrips 摩洛哥私人游的预订条款：报价、定金、抵达后付款、价格包含内容以及行程变更。'},
    'merzouga.html': {
        'es': 'Actividades en el desierto de Merzouga: paseos en camello, quad y buggy, excursiones en 4x4, sandboard y observación de estrellas en las dunas del Erg Chebbi.',
        'fr': 'Activités dans le désert à Merzouga : balades à dos de dromadaire, quad et buggy, excursions en 4x4, sandboard et observation des étoiles dans les dunes de l\'Erg Chebbi.',
        'it': 'Attività nel deserto a Merzouga: giri in dromedario, quad e buggy, escursioni in 4x4, sandboard e osservazione delle stelle tra le dune dell\'Erg Chebbi.',
        'zh': '梅尔祖卡沙漠活动：骑骆驼、沙滩摩托和越野车、四驱车游、滑沙，以及在切比沙丘观星。'},
    'agafay.html': {
        'es': 'Actividades en el desierto de Agafay cerca de Marrakech: paseos en camello, quad y buggy y cenas al atardecer en un campamento del desierto.',
        'fr': 'Activités dans le désert d\'Agafay près de Marrakech : balades à dos de dromadaire, quad et buggy, et dîners au coucher du soleil dans un camp du désert.',
        'it': 'Attività nel deserto di Agafay vicino a Marrakech: giri in dromedario, quad e buggy e cene al tramonto in un campo nel deserto.',
        'zh': '马拉喀什附近的阿加菲沙漠活动：骑骆驼、沙滩摩托和越野车，以及在沙漠营地享用日落晚餐。'},
}

def _tm():
    tm = {}
    for f in sorted(glob.glob('zh_tm/*.json')):
        tm.update(json.load(open(f, encoding='utf8')))
    return tm

def _url(l, f):
    p = '' if f == 'index.html' else f
    return DOMAIN + '/' + (p if l == 'en' else l + '/' + p)

def run(files, tours, acts, arts):
    tm = _tm()
    def zh(v): return tm.get(v, v)
    # title and description of every page in every language
    meta = {}
    for t in tours: meta[t['id'] + '.html'] = (t['t'], t.get('s'))
    for a in acts: meta[a['id'] + '.html'] = (a['t'], a.get('s'))
    for a in arts: meta[a['id'] + '.html'] = (a['t'], a['x'])
    def title(f, l, en_title):
        if f == 'index.html': return HOME_T[l]
        if f in PAGE_T: return PAGE_T[f][l] + ' · ' + SITE
        if f in meta:
            d = meta[f][0]
            v = d.get(l) or (zh(d['en']) if l == 'zh' else d['en'])
            return html.escape(v, quote=False) + ' · ' + SITE
        return en_title
    def desc(f, l):
        if f in FIX: return FIX[f][l]
        if f in meta and isinstance(meta[f][1], dict):
            d = meta[f][1]
            return _clean(d.get(l) or (zh(d['en']) if l == 'zh' else d['en']))
        return FIX['index.html'][l]

    # 1. write /es/ /fr/ /it/ /zh/ pages (text of the language already in the HTML), then fix the root pages
    for l in LANGS + ['en']:
        r = subprocess.run(['node', 'lang_pages.js', l] + files, capture_output=True, text=True)
        print(r.stdout.strip(), r.stderr.strip())
        if r.returncode: raise SystemExit('lang_pages.js failed')

    # 2. head of every page: title, description, canonical, Open Graph, hreflang
    e = lambda x: html.escape(x, quote=True)
    for l in ['en'] + LANGS:
        for f in files:
            p = f if l == 'en' else os.path.join(l, f)
            if not os.path.exists(p): continue
            s = open(p, encoding='utf8').read()
            u = _url(l, f)
            if l != 'en':
                en_title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
                t = title(f, l, en_title); d = desc(f, l)
                s = re.sub(r'<title>.*?</title>', lambda m: '<title>' + t + '</title>', s, count=1, flags=re.S)
                s = re.sub(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{e(d)}">', s, count=1)
                s = re.sub(r'<meta property="og:description" content="[^"]*">', lambda m: f'<meta property="og:description" content="{e(d)}">', s, count=1)
                s = re.sub(r'<meta property="og:title" content="[^"]*">', lambda m: f'<meta property="og:title" content="{e(html.unescape(t))}">', s, count=1)
                s = re.sub(r'<link rel="canonical" href="[^"]*">', lambda m: f'<link rel="canonical" href="{u}">', s, count=1)
                s = re.sub(r'<meta property="og:url" content="[^"]*">', lambda m: f'<meta property="og:url" content="{u}">', s, count=1)
                # structured data in the language of the page
                s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "(Article|FAQPage)".*?</script>', '', s, flags=re.S)
                ld = None
                a = next((x for x in arts if x['id'] + '.html' == f), None)
                if a:
                    img = re.search(r'<meta property="og:image" content="([^"]*)">', s).group(1)
                    hl = a['t'].get(l) or zh(a['t']['en']); ds = a['x'].get(l) or zh(a['x']['en'])
                    ld = {"@context": "https://schema.org", "@type": "Article", "headline": hl, "description": ds, "image": img, "datePublished": a['date'], "inLanguage": l,
                          "author": {"@type": "Organization", "name": SITE}, "publisher": {"@type": "Organization", "name": SITE}}
                if f == 'faq.html' and l in LG.FQ:
                    ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": l, "mainEntity": [{"@type": "Question", "name": html.unescape(re.sub(r'<[^>]+>', '', q)), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r'<[^>]+>', '', an))}} for q, an in LG.FQ[l]]}
                if ld:
                    j = s.index('<!--/seo-->'); s = s[:j] + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>' + s[j:]
            s = re.sub(r'\n?<!--hl-->.*?<!--/hl-->', '', s, flags=re.S)
            alt = [f'<link rel="alternate" hreflang="{x}" href="{_url(x, f)}">' for x in ['en'] + LANGS]
            alt.append(f'<link rel="alternate" hreflang="x-default" href="{_url("en", f)}">')
            alt.append(f'<meta property="og:locale" content="{LOCALE[l]}">')
            blk = '\n<!--hl-->' + ''.join(alt) + '<!--/hl-->'
            i = s.index('<!--/seo-->') + len('<!--/seo-->')
            s = s[:i] + blk + s[i:]
            open(p, 'w', encoding='utf8').write(s)

    # 3. sitemap with every language and the links between them
    today = datetime.date.today().isoformat()
    def pr(f): return '1.0' if f == 'index.html' else '0.8' if f.startswith(('tour-', 'daytrip-')) else '0.6'
    rows = []
    for f in sorted(files, key=lambda f: (-float(pr(f)), f)):
        links = ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{_url(x, f)}"/>' for x in ['en'] + LANGS) + \
                f'<xhtml:link rel="alternate" hreflang="x-default" href="{_url("en", f)}"/>'
        for l in ['en'] + LANGS:
            rows.append(f'  <url><loc>{_url(l, f)}</loc><lastmod>{today}</lastmod><priority>{pr(f)}</priority>{links}</url>\n')
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(rows) + '</urlset>\n'
    open('sitemap.xml', 'w', encoding='utf8').write(sm)
    print('languages:', ', '.join(LANGS), '-', len(files), 'pages each; sitemap', len(rows), 'urls')
