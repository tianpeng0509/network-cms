import os, sys, shutil, re
sys.path.insert(0, os.path.dirname(__file__))
from app import app, Page, Case, NavItem

OUT = os.path.join(os.path.dirname(__file__), 'static_site')

def page_file(page):
    return 'page_%d_%s.html' % (page.id, page.title.replace(' ', '_'))

def to_static(html, pages):
    html = html.replace('href="/static/', 'href="./static/')
    html = html.replace('src="/static/', 'src="./static/')
    html = html.replace('href="/admin"', 'href="javascript:;"')
    html = html.replace("href='/admin'", "href='javascript:;'")
    html = re.sub(r'<a\s+href="javascript:;"\s+class="btn-admin">\s*\S+\s*</a>', '', html)
    html = html.replace('href="/"', 'href="./index.html"')
    html = html.replace("href='/'", "href='./index.html'")
    for p in pages:
        old = '/page/' + str(p.id)
        new = './' + page_file(p)
        if p.is_homepage:
            new = './index.html'
        html = html.replace('href="' + old + '"', 'href="' + new + '"')
        html = html.replace("href='" + old + "'", "href='" + new + "'")
    return html

static_src = os.path.join(os.path.dirname(__file__), 'static')
static_dst = os.path.join(OUT, 'static')
os.makedirs(static_dst, exist_ok=True)
if os.path.exists(static_src):
    for item in os.listdir(static_src):
        s = os.path.join(static_src, item)
        d = os.path.join(static_dst, item)
        if os.path.isdir(s):
            if os.path.exists(d):
                shutil.rmtree(d)
            shutil.copytree(s, d)
        else:
            shutil.copy2(s, d)

with app.app_context():
    nav_items = NavItem.query.filter_by(is_active=True).order_by(NavItem.sort_order).all()
    pages = Page.query.all()
    vendors = ['华为', '华三', '锐捷', '思科']
    vendor_cases = {}
    for v in vendors:
        vendor_cases[v] = Case.query.filter_by(vendor=v).order_by(Case.created_at.desc()).all()

    ctx = app.test_request_context('/')
    ctx.push()

    html = app.jinja_env.get_template('index.html').render(
        nav_items=nav_items, home_page=Page.query.filter_by(is_homepage=True).first(),
        vendor_cases=vendor_cases, vendors=vendors
    )
    html = to_static(html, pages)
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    print('  index.html')

    for page in pages:
        if page.is_homepage:
            continue
        html = app.jinja_env.get_template('page.html').render(
            nav_items=nav_items, page=page
        )
        html = to_static(html, pages)
        with open(os.path.join(OUT, page_file(page)), 'w', encoding='utf-8') as f:
            f.write(html)
        print('  ' + page_file(page))

    all_cases = Case.query.all()
    case_html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>案例中心</title>
<link rel="stylesheet" href="./static/css/style.css">
</head>
<body>
<header class="header">
<div class="container header-inner">
<a href="./index.html" class="logo">NetOps</a>
<nav class="nav">\n'''
    for n in nav_items:
        url = './' + page_file(n.page) if n.page and not n.page.is_homepage else './index.html'
        case_html += '<a href="%s" class="nav-link">%s</a>\n' % (url, n.title)
    case_html += '''</nav>
</div>
</header>
<main class="main">
<div class="container">
<h2>全部案例 / 故障</h2>\n'''
    for c in all_cases:
        tag = '案例' if c.category == 'case' else '故障'
        case_html += '<div class="card" onclick="this.classList.toggle(\'active\')"><div class="card-header"><span class="tag tag-%s">%s</span><span class="vendor-tag">%s</span><strong>%s</strong></div><div class="card-body"><p>%s</p><div class="card-content">%s</div></div></div>\n' % (
            c.category, tag, c.vendor, c.title, c.summary or '', c.content or '')
    case_html += '''</div>
</main>
<script src="./static/js/main.js"></script>
</body>
</html>'''
    with open(os.path.join(OUT, 'cases.html'), 'w', encoding='utf-8') as f:
        f.write(case_html)
    print('  cases.html')

print('\nDone! 打开 ' + os.path.join(OUT, 'index.html'))
