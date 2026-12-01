# -*- coding: utf-8 -*-
"""从 PC 站内容生成移动端内页：统一 header/footer 壳 + 内容重排。"""
import io, os, re, html as H
from html.parser import HTMLParser

ROOT = r"C:\Users\赵保路\Documents\GitHub\t400-cc"
MOB = os.path.join(ROOT, "mobile")
IDX = io.open(os.path.join(MOB, "index.html"), encoding="utf-8").read()

TOP = IDX[:IDX.index('<section class="hero">')]
BOT = IDX[IDX.index('<footer class="ft">'):]
BOT = re.sub(r"<script>.*?</script>", "", BOT, flags=re.S)


NAV = [("index.html", "网站首页"), ("problem.html", "了解400"), ("morepay.html", "特惠套餐"),
       ("number.html", "选号中心"), ("client.html", "客户集锦"), ("about.html", "关于我们"),
       ("news/index.html", "新闻公告")]

SKIP_CLASS = {
    "top_hy", "top_hy_c", "newnav", "banner", "bannerPic", "liucheng", "leftbox", "l_qa",
    "Bservice", "fd", "yqlink", "phone", "logo", "weixin", "wx2014", "clear",
    "bannernav", "boda400", "search", "top", "tag", "r_tag_h", "newhaomatitle", "newhaomalist",
}
SKIP_ID = {"bottom", "header", "banner", "left", "top"}
SKIP_TAG = {"script", "style", "noscript", "iframe", "form", "input", "textarea", "select", "button", "head"}

BLOCK_TAGS = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "table", "img",
              "li", "dl", "dd", "dt", "section", "article", "figure", "blockquote"}
SKIP_IMG = ("qaxdot", "dh.gif", "haoma.gif", "logo.png", "lt.png", "weixin", "youshi",
            "jiantou", "dbzxbtn", "blank", "new.png", "hot.png", "banner", "top.gif", "line",
            "liantongpic", "tc2014", "hmbanner", "hmxsgbg", "xiaoliang", "xx2014", "gift", "zs2014", "tcpm.gif")

VOID = {"img", "br", "meta", "link", "input", "hr", "source"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.children = []
        self.parent = parent


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(text):
    p = Parser()
    p.feed(text)
    return p.root


def skipped(node):
    cls = (node.attrs.get("class") or "").lower().split()
    if any(c in SKIP_CLASS for c in cls):
        return True
    if (node.attrs.get("id") or "").lower() in SKIP_ID:
        return True
    return node.tag in SKIP_TAG


def img_skip(node):
    src = (node.attrs.get("src") or "").lower()
    if any(k in src for k in SKIP_IMG):
        return True
    for a in ("width", "height"):
        v = node.attrs.get(a)
        if v and v.isdigit() and int(v) < 55:
            return True
    return False


def link_target(u, p):
    """把 PC 站/分站链接落到手机站内部页；分站无手机版时返回空串（降级为纯文本）。"""
    m = re.match(r"https?://([a-z0-9]+\.)?t400\.cc(/.*)?$", u or "", re.I)
    if not m:
        return None
    sub, path = m.group(1) or "", (m.group(2) or "/")
    if sub.startswith("4008."):
        return u
    if sub:
        return ""
    if path in ("/", ""):
        return p + "index.html"
    return fix(path.lstrip("/"), p)


def fix(u, p):
    if not u:
        return ""
    u = u.strip()
    if u.startswith(("tel:", "mailto:", "javascript:", "#", "data:")):
        return u
    u = u.replace("http://www.t400.cc/", "").replace("https://www.t400.cc/", "")
    if u.startswith("http") or u.startswith("//"):
        return u
    if u.startswith("/skcms"):
        return u
    if u.startswith("/mobile"):
        return u
    if u.startswith("/"):
        return p + u[1:]
    if u.startswith("../"):
        return p + u[3:]
    return p + u


def fix_links(text, p):
    def rep(m):
        a, u = m.group(1), m.group(2)
        return '%s="%s"' % (a, fix(u, p))
    return re.sub(r'(href|src)="([^"]+)"', rep, text)


def squeeze(s):
    s = s.replace("\u3000", " ").replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def inline(node, p):
    parts = []
    for ch in node.children:
        if isinstance(ch, str):
            t = squeeze(ch)
            if t:
                parts.append(H.escape(t) if parts and parts[-1].endswith(" ") else H.escape(t))
        elif ch.tag == "br":
            parts.append(" ")
        elif ch.tag == "img":
            if img_skip(ch):
                continue
            src = fix(ch.attrs.get("src", ""), p)
            alt = H.escape(ch.attrs.get("alt", ""))
            parts.append('<img class="minline" src="%s" alt="%s" loading="lazy">' % (src, alt))
        elif ch.tag in ("script", "style"):
            continue
        elif ch.tag == "a":
            inner = inline(ch, p)
            raw = ch.attrs.get("href", "")
            lt = link_target(raw, p)
            h = fix(raw, p) if lt is None else lt
            parts.append('<a href="%s">%s</a>' % (H.escape(h), inner) if h and inner.strip() else inner)
        else:
            parts.append(inline(ch, p))
    return "".join(parts)


def txt(node):
    if isinstance(node, str):
        return node
    if node.tag in ("script", "style"):
        return ""
    return "".join(txt(c) for c in node.children)


def has_img(node):
    if isinstance(node, str):
        return False
    if node.tag == "img":
        return not img_skip(node)
    return any(has_img(c) for c in node.children)


def blocks(node, p):
    out = []
    for ch in node.children:
        if isinstance(ch, str):
            t = squeeze(ch)
            if t and t not in ("回到顶部", "返回顶部", "TOP"):
                out.append('<p class="mp">%s</p>' % H.escape(t))
            continue
        if skipped(ch):
            continue
        tag = ch.tag
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            t = squeeze(txt(ch))
            if t and t not in ("回到顶部", "返回顶部"):
                out.append('<h2 class="mh">%s</h2>' % H.escape(t))
        elif tag == "img":
            if img_skip(ch):
                continue
            src = fix(ch.attrs.get("src", ""), p)
            alt = H.escape(ch.attrs.get("alt", ""))
            out.append('<figure class="mfig"><img src="%s" alt="%s" loading="lazy"></figure>' % (src, alt))
        elif tag in ("ul", "ol"):
            feats = []
            for li in ch.children:
                if isinstance(li, str):
                    continue
                for x in li.children:
                    if not isinstance(x, str) and "gnpr" in cls_of(x):
                        f = feature_card(x, p)
                        if f:
                            feats.append(f)
            if feats:
                out.extend(feats)
                continue
            if any(not isinstance(li, str) and any("kehu_logo" in cls_of(x) for x in li.children if not isinstance(x, str)) for li in ch.children):
                cc = customer_cards(ch, p)
                if cc:
                    out.append(cc)
                continue
            items = []
            for li in ch.children:
                if isinstance(li, str):
                    continue
                if li.tag != "li":
                    # 嵌套结构也当条目处理
                    inner = squeeze(txt(li))
                    if inner:
                        items.append(inner)
                    continue
                if has_img(li) and "appPic" in (li.attrs.get("class") or ""):
                    continue
                inner = inline(li, p)
                if squeeze(re.sub(r"<[^>]+>", "", inner)):
                    items.append(inner)
            if items:
                plain = [squeeze(re.sub(r"<[^>]+>", "", i)) for i in items]
                if len(items) >= 4 and all(len(t) <= 10 for t in plain):
                    out.append('<div class="mchips">%s</div>' % "".join(
                        "<span>%s</span>" % H.escape(t) for t in plain))
                else:
                    out.append('<ul class="mlist">%s</ul>' % "".join('<li>%s</li>' % i for i in items))
        elif tag == "table":
            out.append(render_table(ch, p))
        elif tag == "p":
            inner = inline(ch, p)
            if not squeeze(re.sub(r"<[^>]+>", "", inner)) and not has_img(ch):
                continue
            out.append('<p class="mp">%s</p>' % inner)
        elif tag in ("div", "span", "td", "section", "article", "dl", "dd", "dt", "center", "tbody", "tr"):
            cl = cls_of(ch)
            if "fuwu" in cl:
                sc = service_cards(ch, p)
                if sc:
                    out.append(sc)
                    continue
            if "gnpr" in cl:
                fc = feature_card(ch, p)
                if fc:
                    out.append(fc)
                    continue
            if "qalist" in cl:
                qa = qa_items(ch, p)
                if qa:
                    out.append(qa)
                    continue
            if "sjian" in cl:
                tl = timeline_item(ch, p)
                if tl:
                    out.append(tl)
                    continue
            if "newhaomalist" in cl:
                nr = number_rows(ch, p)
                if nr:
                    out.append(nr)
                    continue
            nested = [c for c in ch.children if not isinstance(c, str) and c.tag in BLOCK_TAGS]
            if nested:
                out.extend(blocks(ch, p))
            else:
                inner = inline(ch, p)
                if squeeze(re.sub(r"<[^>]+>", "", inner)) or has_img(ch):
                    out.append('<p class="mp">%s</p>' % inner)
        elif tag == "a":
            inner = inline(ch, p)
            raw = ch.attrs.get("href", "")
            lt = link_target(raw, p)
            h = fix(raw, p) if lt is None else lt
            if h:
                inner = '<a href="%s">%s</a>' % (H.escape(h), inner)
            elif lt == "":
                inner = re.sub(r"<[^>]+>", "", inner)
            if squeeze(re.sub(r"<[^>]+>", "", inner)) not in ("", "回到顶部", "返回顶部", "TOP"):
                out.append('<p class="mp">%s</p>' % inner)
        elif tag in ("html", "body"):
            out.extend(blocks(ch, p))
    return out


def number_rows(node, p):
    nums = []
    for h4 in node.children:
        pass
    def walk(n):
        for c in n.children:
            if isinstance(c, str):
                continue
            if c.tag == "h4":
                t = squeeze(txt(c))
                m = re.search(r"(4\d{2}-\d{3}-\d{4})", t)
                if m:
                    nums.append(m.group(1))
            walk(c)
    walk(node)
    seen, out = set(), []
    for n in nums:
        if n in seen:
            continue
        seen.add(n)
        out.append('<a class="mnum" href="tel:4009990004"><b>%s</b><span>限时特价</span><i>咨询 ›</i></a>' % n)
    if not out:
        return ""
    return '<div class="mnums">%s</div>' % "".join(out)


def prune(items):
    """去掉紧邻下一个标题或结尾的空标题，避免只有标题没有正文的小节。"""
    out = []
    for i, b in enumerate(items):
        if b.startswith('<h2 class="mh">'):
            nxt = items[i + 1] if i + 1 < len(items) else ""
            if not nxt or nxt.startswith('<h2 class="mh">'):
                continue
        out.append(b)
    return out


def table_rows(node):
    rows = []
    for tr in node.children:
        if isinstance(tr, str) or tr.tag != "tr":
            continue
        tds = [td for td in tr.children if not isinstance(td, str) and td.tag in ("td", "th")]
        cells = [squeeze(txt(td)) for td in tds]
        if any(cells):
            rows.append((cells, tds))
    return rows


def render_table(node, p):
    rows = table_rows(node)
    if not rows:
        return ""
    head = rows[0][0]
    ncol = max(len(r) for r, _ in rows)
    is_head = len(rows) > 1 and ncol >= 3 and not any(re.match(r"\d", c) for c in head)
    body_rows = rows[1:] if is_head else rows
    if is_head:
        drop = [i for i, c in enumerate(head) if len(c) > 18]
        if drop:
            fixed = []
            for cells, tds in rows:
                cells = [c for i, c in enumerate(cells) if i not in drop]
                fixed.append((cells, tds))
            rows = fixed
            head = rows[0][0]
            body_rows = rows[1:]
    if ncol <= 2:
        body_rows = rows[1:] if is_head else rows
        out = []
        for cells, tds in body_rows:
            k = H.escape(cells[0]) if cells else ""
            v = " ".join(H.escape(c) for c in cells[1:])
            if k and v:
                out.append('<div class="mrow"><b>%s</b><span>%s</span></div>' % (k, v))
            elif k or v:
                out.append('<div class="mrow"><span>%s</span></div>' % (k or v))
        return '<div class="mtb2">%s</div>' % "".join(out)
    if ncol >= 3 and is_head:
        labels = head
        cards = []
        for cells, tds in body_rows:
            if len(cells) == 1:
                # 跨列详情行：接在上一个卡片里
                detail = [blocks(td, p) for td in tds]
                flat = [x for sub in detail for x in sub]
                if cards:
                    cards[-1] += '<div class="mdetail">%s</div>' % "".join(flat)
                else:
                    cards.append('<div class="mtcard">%s</div>' % "".join(flat))
                continue
            kv = []
            for i, c in enumerate(cells):
                if not c:
                    continue
                lab = labels[i] if i < len(labels) else ""
                if i == 0:
                    kv.append('<div class="tk">%s</div>' % H.escape(c))
                else:
                    kv.append('<div class="tr"><i>%s</i><span>%s</span></div>' % (H.escape(lab), H.escape(c)))
            cards.append('<div class="mtcard">%s</div>' % "".join(kv))
        return '<div class="mtcards">%s</div>' % "".join(cards)
    body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % H.escape(c) for c in r) for r, _ in rows)
    return '<div class="mtbwrap"><table class="mtb">%s</table></div>' % body


def cls_of(node):
    return (node.attrs.get("class") or "").lower().split()


def service_cards(node, p):
    out = []
    lis = node.children
    for ch in node.children:
        if not isinstance(ch, str) and ch.tag == "ul":
            lis = ch.children
    for li in lis:
        if isinstance(li, str) or li.tag != "li":
            continue
        icon, title, desc = "", "", ""
        for ch in li.children:
            if isinstance(ch, str):
                continue
            if ch.tag == "img":
                if not img_skip(ch):
                    icon = fix(ch.attrs.get("src", ""), p)
            elif ch.tag == "b":
                title = squeeze(txt(ch))
            elif ch.tag == "p":
                if has_img(ch) and not squeeze(txt(ch)):
                    for c in ch.children:
                        if not isinstance(c, str) and c.tag == "img" and not img_skip(c):
                            icon = fix(c.attrs.get("src", ""), p)
                elif squeeze(txt(ch)):
                    desc = squeeze(txt(ch)) if not desc else desc + squeeze(txt(ch))
        if icon or title:
            out.append('<div class="msvc">%s<b>%s</b><p>%s</p></div>' % (
                ('<div class="msvc-i"><img src="%s" alt="%s" loading="lazy"></div>' % (icon, H.escape(title))) if icon else "",
                H.escape(title), H.escape(desc)))
    return '<div class="msvcs">%s</div>' % "".join(out)


def feature_card(node, p):
    name = price = desc = icon = ""
    for ch in node.children:
        if isinstance(ch, str):
            continue
        if "gntop" in cls_of(ch):
            for c in ch.children:
                if isinstance(c, str):
                    continue
                if c.tag == "img" and not img_skip(c):
                    icon = fix(c.attrs.get("src", ""), p)
                elif "gnimg" in cls_of(c):
                    for cc in c.children:
                        if not isinstance(cc, str) and cc.tag == "img" and not img_skip(cc):
                            icon = fix(cc.attrs.get("src", ""), p)
                elif "gnright" in cls_of(c):
                    for cc in c.children:
                        if isinstance(cc, str):
                            continue
                        if cc.tag == "b":
                            name = squeeze(txt(cc))
                        elif cc.tag == "span":
                            if not price:
                                price = squeeze(txt(cc))
                        elif cc.tag == "p":
                            price = squeeze(txt(cc))
        elif "gntext" in cls_of(ch):
            ps = [squeeze(txt(x)) for x in ch.children if not isinstance(x, str) and x.tag == "p"]
            desc = " ".join(t for t in ps if t)
    if not name:
        return ""
    return ('<div class="mfeat"><div class="mfeat-hd">%s<b>%s</b>%s</div>'
            '<p>%s</p></div>') % (
        ('<img src="%s" alt="%s" loading="lazy">' % (icon, H.escape(name))) if icon else "",
        H.escape(name), ('<span>%s</span>' % H.escape(price)) if price else "", H.escape(desc))


def timeline_item(node, p):
    year, body = "", []
    for ch in node.children:
        if isinstance(ch, str):
            continue
        if ch.tag == "h3":
            year = squeeze(txt(ch))
        elif ch.tag == "p":
            t = squeeze(txt(ch))
            if t:
                body.append(t)
        elif ch.tag == "span":
            continue
    if not year and not body:
        return ""
    return '<div class="mtl"><div class="mtl-y">%s</div><p>%s</p></div>' % (
        H.escape(year), H.escape(" ".join(body)))


def qa_items(node, p):
    out = []
    q = ""
    for ch in node.children:
        if isinstance(ch, str):
            continue
        if ch.tag == "a":
            continue
        if ch.tag in ("h4", "h3", "h5"):
            q = squeeze(txt(ch))
        elif ch.tag == "p" and q:
            inner = inline(ch, p)
            if squeeze(re.sub(r"<[^>]+>", "", inner)) or has_img(ch):
                out.append('<details class="mqa"><summary>%s</summary><div class="mqa-b">%s</div></details>' % (
                    H.escape(q), inner))
                q = ""
    return '<div class="mqas">%s</div>' % "".join(out)


def customer_cards(node, p):
    out = []
    for li in node.children:
        if isinstance(li, str) or li.tag != "li":
            continue
        logo, title, desc = "", "", ""
        for ch in li.children:
            if isinstance(ch, str):
                continue
            if "kehu_logo" in cls_of(ch):
                for c in ch.children:
                    if not isinstance(c, str) and c.tag == "img" and not img_skip(c):
                        logo = fix(c.attrs.get("src", ""), p)
            elif "kehu_text" in cls_of(ch):
                for c in ch.children:
                    if isinstance(c, str):
                        continue
                    if c.tag in ("h4", "h3"):
                        title = squeeze(txt(c))
                    elif c.tag == "p":
                        desc = squeeze(txt(c))
        if title or desc or logo:
            out.append('<div class="mcust">%s<h3>%s</h3><p>%s</p></div>' % (
                ('<div class="mcust-l"><img src="%s" alt="%s" loading="lazy"></div>' % (logo, H.escape(title))) if logo else "",
                H.escape(title), H.escape(desc)))
    return '<div class="mcusts">%s</div>' % "".join(out)


def meta_of(pc_html):
    t = re.search(r"<title>(.*?)</title>", pc_html, re.S)
    k = re.search(r'name="keywords" content="(.*?)"', pc_html, re.S)
    d = re.search(r'name="description" content="(.*?)"', pc_html, re.S)
    return (squeeze(t.group(1)) if t else "", squeeze(k.group(1)) if k else "",
            squeeze(d.group(1)) if d else "")


def build_nav(p, active):
    items = []
    for f, name in NAV:
        also = (f == "news/index.html" and active.startswith("news"))
        on = " on" if (f == active or also) else ""
        items.append('<a href="%s%s" class="%s">%s</a>' % (p, f, "on" if on else "", name))
    return '<nav class="drawer-nav">%s</nav>' % "".join(items)


def shell(p, title, kw, ds, active, head_html, body_html, tail=""):
    top = re.sub(r"<title>.*?</title>", "<title>%s</title>" % H.escape(title), TOP, count=1, flags=re.S)
    top = re.sub(r'<meta name="keywords" content="[^"]*">', '<meta name="keywords" content="%s">' % H.escape(kw, True), top, count=1)
    top = re.sub(r'<meta name="description" content="[^"]*">',
                 '<meta name="description" content="%s">' % H.escape(ds, True), top, count=1)
    top = re.sub(r'<nav class="drawer-nav">.*?</nav>', build_nav(p, active), top, flags=re.S)
    top = re.sub(r'<script[^>]*src="[^"]*js/(?:mobile|home)\.js"[^>]*></script>', '', top)
    top = top.replace('</head>', '<script src="js/mobile.js" defer></script>\n</head>', 1)
    top = fix_links(top, p)
    bottom = fix_links(BOT, p).replace("http://www.t400.cc/chat2.html", p + "chat2.html")
    return top + head_html + body_html + tail + "\n" + bottom


def phead(crumb, h1, sub="", kick=""):
    s = '<p class="phero-s">%s</p>' % H.escape(sub) if sub else ""
    k = '<span class="phero-k">%s</span>' % H.escape(kick) if kick and kick != h1 else ""
    return ('<main class="mpage"><section class="phero"><div class="phero-in">'
            '<nav class="crumb">%s</nav>%s<h1>%s</h1>%s'
            '</div></section>' % (crumb, k, H.escape(h1), s))


def crumb_html(p, name, href=None):
    home = '<a href="%sindex.html">首页</a>' % p
    if href:
        return '%s<i>/</i><a href="%s%s">%s</a>' % (home, p, href, H.escape(name))
    return '%s<i>/</i><span>%s</span>' % (home, H.escape(name))


ROOT_PAGES = [
    # 文件名, PC 源, 栏目名, 栏目链接（用于面包屑）
    ("problem.html", "problem.html", "了解400"),
    ("morepay.html", "morepay.html", "特惠套餐"),
    ("number.html", "number.html", "选号中心"),
    ("client.html", "client.html", "客户集锦"),
    ("about.html", "about.html", "关于我们"),
    ("400qa.html", "400qa.html", "常见问题"),
    ("chat2.html", "chat2.html", "在线咨询"),
    ("Client_diqu.html", "Client_diqu.html", "成都地区"),
]

CATS = [("cjwt", "常见问题"), ("gsdt", "公司动态"), ("xhbz", "行业标准"), ("xwgg", "新闻公告")]


def first_seg(t):
    return re.split(r"\s*[_|]\s*", t)[0].strip()


TABS = [("s1", "公司简介"), ("s2", "公司资质"), ("s3", "联系我们")]

LABELS = ("公司地址", "联系电话", "传真", "e-mail", "交通路线")


def contact_rows(html):
    m = re.search(r'<ul class="mlist">(.*?)</ul>', html, re.S)
    if not m:
        return html
    rows = []
    for li in re.findall(r"<li>(.*?)</li>", m.group(1), re.S):
        txt = re.sub(r"<[^>]+>", "", li).strip()
        lab, val = "", txt
        for L in LABELS:
            if txt.startswith(L):
                lab, val = L, txt[len(L):].strip()
                break
        rows.append('<div class="mci"><i>%s</i><b>%s</b></div>' % (H.escape(lab), H.escape(val)))
    ul = '<div class="mcinfo">%s</div>' % "".join(rows)
    return html[:m.start()] + ul + html[m.end():]


def intro_fix(html):
    # 去掉装饰用的仪表盘图 + 时间线的分组标签
    html = re.sub(r'<figure class="mfig"><img src="[^"]*network-clock[^"]*"[^>]*></figure>', "", html)
    html = re.sub(r'<div class="mtl"><div class="mtl-y">[^<]*发展历程</div><p>[^<]*发展篇[^<]*</p></div>', "", html)
    # 首段改为导语样式
    html = html.replace('<p class="mp">', '<p class="ab-lead">', 1)
    # 简介头部：16:9 主图 + 名称蒙层 + 三个关键数字
    # 简介配图：复用站内现有照片，一行两张
    hero = ('<div class="ab-gallery">'
            '<div class="ab-shot" style="background-image:url(/skcms/images/a_pic.jpg);background-size:206% 118%;background-position:0% 50%"></div>'
            '<div class="ab-shot" style="background-image:url(/skcms/images/a_pic.jpg);background-size:206% 118%;background-position:100% 50%"></div>'
            '<div class="ab-shot" style="background-image:url(/skcms/images/aboutimg1.jpg);background-size:306% 120%;background-position:0% 50%"></div>'
            '<div class="ab-shot" style="background-image:url(/skcms/images/aboutimg1.jpg);background-size:306% 120%;background-position:100% 50%"></div>'
            '</div>'
            '<div class="ab-stats">'
            '<div><b>2015</b><span>成立年份</span></div>'
            '<div><b>6 万+</b><span>企业用户</span></div>'
            '<div><b>20+</b><span>覆盖行业</span></div></div>')
    html = html.replace('<p class="ab-lead">', hero + '<p class="ab-lead">', 1)
    # 主图已移到开头，删掉正文里重复的配图
    html = re.sub(r'<figure class="mfig[^"]*"><img src="/skcms/images/a_pic\.jpg"[\s\S]*?</figure>\s*',
                  "", html, count=1)
    # 发展历程前加一个小标题（只加一次）
    html = html.replace('<div class="mtl">', '<h2 class="mh ab-sub">发展历程</h2>\n<div class="mtl">', 1)
    # 三枚图标横向一排，放在“务实篇”上方
    for nm in ("folder.png", "community.png", "internet(1).png"):
        html = re.sub(r'<figure class="mfig"><img src="/skcms/images/%s"[^>]*></figure>\s*' % re.escape(nm), "", html)
    icons = ('<div class="ab-icons">'
             '<div class="ab-ico"><img src="/skcms/images/folder.png" alt="" loading="lazy"><span>务实</span></div>'
             '<div class="ab-ico"><img src="/skcms/images/community.png" alt="" loading="lazy"><span>幸福</span></div>'
             '<div class="ab-ico"><img src="/skcms/images/internet(1).png" alt="" loading="lazy"><span>未来</span></div>'
             '</div>')
    html = html.replace('<h2 class="mh">舜王&quot;务实篇&quot;</h2>', icons + '<h2 class="mh">舜王&quot;务实篇&quot;</h2>', 1)
    return html


def build_about(pc):
    tree = parse(pc)
    found = {}

    def walk(n, depth=0):
        for c in n.children:
            if isinstance(c, str):
                continue
            cl = cls_of(c)
            for key, _ in TABS:
                if key in cl and key not in found:
                    found[key] = c
            walk(c, depth + 1)
    walk(tree)
    btns, panes = [], []
    for i, (key, label) in enumerate(TABS):
        on = " on" if i == 0 else ""
        div = found.get(key)
        body = prune([b for b in blocks(div, "")]) if div is not None else ["<p>暂无内容</p>"]
        if key == "s3":
            body = [contact_rows("".join(body))]
        elif key == "s1":
            body = [intro_fix("\n".join(body))]
        btns.append('<button type="button" class="yt%s" data-tab="%s">%s</button>' % (on, key, label))
        panes.append('<div class="ypane%s" id="p-%s">%s</div>' % (on, key, "\n".join(body)))
    tabs = ('<div class="mytab"><div class="ytabs">%s</div><div class="ypanes">%s</div></div>'
            % ("".join(btns), "".join(panes)))
    return tabs


SUBS = {
    "problem.html": "业务定义、资费构成与 18 项增值功能，一次看懂",
    "morepay.html": "充返优惠 8 档、18 项增值功能，按需组合",
    "number.html": "联通 / 电信 / 移动 6 个号段，在线筛选",
    "client.html": "6 万+ 企业客户，覆盖 20 多个行业",
    "about.html": "2015 年成立，专注企业通信服务",
    "400qa.html": "办理、资费、选号与售后的常见疑问",
    "chat2.html": "售前 7×24 小时在线，20 分钟内响应",
    "Client_diqu.html": "成都地区 400 电话办理与业务说明",
    "404.html": "链接可能已失效，或页面已调整",
}


def gn4_block(datas, cols=3):
    """首页同款增值功能瓦片 + 底部弹层说明。datas: [[name, price, desc, img], ...]"""
    tiles = "".join(
        '<button class="g4" type="button" data-i="%d" data-n="%s" data-p="%s" data-d="%s">'
        '<img src="%s" alt="%s" loading="lazy"><b>%s</b><em>%s</em></button>'
        % (i, H.escape(d[0], True), H.escape(d[1], True), H.escape(d[2], True),
           d[3], H.escape(d[0], True), H.escape(d[0]), H.escape(d[1]))
        for i, d in enumerate(datas))
    return ('<div class="gn4 gn4-%d" id="gnGrid">%s</div>'
            '<div class="gsheet-wrap" id="gPanel" hidden><div class="gsheet-mask" id="gpMask"></div>'
            '<div class="gsheet"><div class="gp-hd"><b id="gpN"></b>'
            '<span id="gpP"></span></div><p id="gpD"></p>'
            '<div class="gp-ft"><a class="btnp" href="chat2.html">咨询开通</a>'
            '<button type="button" class="gp-x" id="gpX">收起</button></div></div></div>'
            '<script src="js/pricing.js" defer></script>'
            % (cols, tiles))


def home_features():
    """从首页 gn4 提取 18 项增值功能：名称 / 价格 / 说明 / 图标。"""
    DATA = []
    for m in re.finditer(r'<button class="g4"[^>]*?data-n="([^"]*)"[^>]*?data-p="([^"]*)"'
                         r'[^>]*?data-d="([^"]*)"[^>]*?>[\s\S]*?<img src="([^"]+)"', IDX):
        nm, pr, desc, img = (H.unescape(x) for x in m.groups())
        DATA.append((nm, pr, desc, img))
    return DATA


def home_promo():
    """从首页「促销套餐」栏取同款套餐卡，保证内页与首页一致。"""
    m = re.search(r'<div class="promo">([\s\S]*?)</div>\s*</section>', IDX)
    return m.group(1).strip() if m else ""


def problem_fix(inner):
    # 他们正在使用：客户 logo 墙更宽
    inner = inner.replace('<figure class="mfig"><img src="/skcms/images/images2014/logoanli.jpg"',
                          '<figure class="mfig mfig-logo"><img src="/skcms/images/images2014/logoanli.jpg"')
    # 快捷入口：一行三个入口块（编号 + 标题 + 副标题）
    inner = inner.replace(
        '<ul class="mlist"><li><a href="morepay.html">特惠套餐</a></li>'
        '<li><a href="number.html">选号中心</a></li>'
        '<li><a href="number.html?type=2">选号技巧</a></li></ul>',
        '<div class="mlinks3"><a href="morepay.html"><em>01</em><b>特惠套餐</b><i>8 档充返</i></a>'
        '<a href="number.html"><em>02</em><b>选号中心</b><i>6 个号段</i></a>'
        '<a href="number.html#tips"><em>03</em><b>选号技巧</b><i>怎么挑号</i></a></div>')
    # 业务定义：长段落改为「定义卡 + 三个要点 + 行业标签」
    m = re.search(r'(<h2 class="mh">业务定义</h2>)\s*<p class="mp">.*?</p>', inner, re.S)
    if m:
        DEF = ('<div class="mdef"><span class="mdef-tag">一句话说清</span>'
               '<p class="mdef-quote">400 电话是电信运营商提供的<b>全国统一接入号码</b>，'
               '来电可按事先设定转接至企业的固话、手机或呼叫中心系统。</p>'
               '<p class="mdef-sub">正式名称：主叫、被叫分摊付费业务。</p>'
               '<ul class="mdef-pts">'
               '<li><em>01</em><div><b>全国统一</b><p>全国范围内拨打 400 号码，不需要加拨区号</p></div></li>'
               '<li><em>02</em><div><b>免长途费</b><p>客户拨打无需支付长途费用</p></div></li>'
               '<li><em>03</em><div><b>多端转接</b><p>可转接国内多部固话和手机，按企业设定的目的号码接听</p></div></li>'
               '</ul>'
               '<div class="mdef-tags"><span>电商</span><span>金融</span><span>旅游</span>'
               '<span>物流</span><span>招商</span><span>售前售后</span></div></div>')
        inner = inner[:m.start()] + m.group(1) + DEF + inner[m.end():]
    # 19 大附加功能 → 首页增值功能（gn4 瓦片）
    m = re.search(r'<h2 class="mh">19大附加功能.*?</h2>\s*<div class="mchips">.*?</div>', inner, re.S)
    if m:
        feats = home_features()
        inner = inner[:m.start()] + '<h2 class="mh">增值功能</h2>\n' + gn4_block(feats, 3) + inner[m.end():]
    return inner


def morepay_fix(inner, nums=""):
    # 01 金牌服务商条幅：加圆角边框，避免白底图直接贴在页面
    inner = re.sub(
        r'<p class="mp"><img class="minline" src="(/skcms/images/images2014/jpfw2014\.gif)"[^>]*></p>',
        r'<div class="mcert"><img src="\1" alt="联通一级授权服务商 · 增值电信业务许可证 · 7×24 小时服务" loading="lazy"></div>',
        inner, count=1)
    # 02 三列
    inner = inner.replace('<div class="msvcs">', '<div class="msvcs msvcs-3c">', 1)

    # 03 今日推荐号码（PC 页签结构，手机端直接平铺）
    a04 = inner.index('<h2 class="mh">04')
    if "今日推荐" not in inner[:a04]:
        inner = (inner[:a04] + '<h2 class="mh">03 今日推荐号码</h2>\n'
                 '<p class="mnote">价格与号码以实时号码库为准，可致电 400-999-0004 确认。</p>\n'
                 + nums + "\n" + inner[a04:])

    # 04 本期推荐套餐：改为主推大卡
    a = inner.index('<h2 class="mh">04')
    b = inner.index('<h2 class="mh">05')
    seg = inner[a:b]
    price = re.search(r'<div class="tk">([^<]*)</div>', seg)
    price = price.group(1) if price else "3600元"
    fig = re.sub(r"[^\d]", "", price) or "3600"
    rows = re.findall(r'<div class="tr"><i>(.*?)</i><span>(.*?)</span></div>', seg)
    bullets = [re.sub(r"<[^>]+>", "", x) for x in re.findall(r"<li>(.*?)</li>", seg)]
    grid = "".join('<div class="pb-i"><i>%s</i><b>%s</b></div>' % (k, v) for k, v in rows)
    lst = "".join("<li>%s</li>" % x for x in bullets if x.strip())
    plan = ('<div class="planbig"><div class="pb-h"><span>本期主推</span><b>%s<em>元</em></b>'
            '<i>办两年送一年</i></div><div class="pb-g">%s</div>%s'
            '<div class="pb-cta"><a class="btnp" href="tel:4009990004">咨询办理</a>'
            '<a class="btnp ghost" href="chat2.html">在线咨询</a></div></div>'
            % (fig, grid, '<ul class="pb-l">%s</ul>' % lst if lst else ""))
    inner = inner[:a] + '<h2 class="mh">04 本期推荐套餐</h2>\n' + plan + "\n" + inner[b:]

    # 05 促销套餐：直接复用首页「促销套餐」同款卡片
    a = inner.index('<h2 class="mh">05')
    b = inner.index('<h2 class="mh">06')
    plan05 = '<div class="promo">%s</div>' % home_promo()
    inner = inner[:a] + '<h2 class="mh">05 促销套餐</h2>\n' + plan05 + "\n" + inner[b:]

    # 06 特色功能：首页 gn4 瓦片（价格沿用 PC 现行优惠价）
    a = inner.index('<h2 class="mh">06')
    b = inner.index('<h2 class="mh">07')
    seg = inner[a:b]
    datas = []

    def on_feat(m):
        img, alt, nm, pr, desc = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        pr = re.sub(r"^优惠价\s*[:：]\s*", "", pr).strip()
        pr = re.sub(r"([0-9]+)\s*/\s*年", r"\1元/年", pr)
        datas.append((nm, pr, re.sub(r"<[^>]+>", "", desc).strip(), img))
        return ""
    re.sub(r'<div class="mfeat"><div class="mfeat-hd"><img src="([^"]+)" alt="([^"]*)"[^>]*>'
           r'<b>([^<]+)</b><span>([^<]*)</span></div><p>(.*?)</p></div>', on_feat, seg, flags=re.S)
    inner = inner[:a] + '<h2 class="mh">06 特色功能</h2>\n' + gn4_block(datas, 3) + "\n" + inner[b:]

    # 07 办理流程 + 08 所需材料：首页同款
    a = inner.index('<h2 class="mh">07')
    b = inner.index('<h2 class="mh">08')
    flow = ('<div class="flow">'
            '<div class="fstep"><i>1</i><div class="fbody"><b>选择号码</b><p>咨询客服选择，根据您喜欢的数字组合选择优质号码。</p></div></div>'
            '<div class="fstep"><i>2</i><div class="fbody"><b>选择套餐</b><p>专业客服根据您的话务量及业务需求，制定适合您的优惠套餐。</p></div></div>'
            '<div class="fstep"><i>3</i><div class="fbody"><b>提交资料</b><p>办理时需要提交营业执照、绑定号码凭证、法人身份证、业务受理单。</p></div></div>'
            '<div class="fstep"><i>4</i><div class="fbody"><b>开通服务</b><p>审核资料无误，确认付款后，我们将快速为您开通使用。</p></div></div>'
            "</div>")
    mats = ('<div class="mats"><div class="mat-row">'
            '<span class="mat">营业执照</span><span class="mat">绑定号码凭证</span>'
            '<span class="mat">法人身份证</span><span class="mat">业务受理单</span></div></div>')
    inner = (inner[:a] + '<h2 class="mh">07 办理流程</h2>\n' + flow + "\n"
             + '<h2 class="mh">08 所需材料</h2>\n' + mats)
    return inner


def make_root_page(fn, src, cat):
    pc = io.open(os.path.join(ROOT, src), encoding="utf-8").read()
    title, kw, ds = meta_of(pc)
    h1 = first_seg(title) or cat
    tree = parse(pc)
    body = prune([b for b in blocks(tree, "") if b.strip()])
    inner = "\n".join(body)
    if fn == "about.html":
        inner = build_about(pc)
    if fn == "problem.html" or fn == "Client_diqu.html":
        inner = problem_fix(inner)
    if fn == "morepay.html":
        D = __import__("json").load(io.open(os.path.join(MOB, "data.json"), encoding="utf-8"))
        nums = ['<div class="daily mnums2">']
        for group in D["daily"][:3]:
            for it in group[:3]:
                nums.append('<div class="dcard"><b>%s</b><span>%s 元/年</span></div>' % (it["num"], it["price"] or "咨询"))
        nums.append('<div class="dcard"><b>400-066-0777</b><span>365 元/年</span></div></div>')
        inner = morepay_fix(inner, "".join(nums))
    if fn == "client.html":
        inner += ('<div class="mcta"><p>共 6 万+ 企业客户，可按地区查看。</p>'
                  '<div class="mcta-btns"><a class="btnp" href="Client_diqu.html">按地区查看客户</a></div></div>')
    html = shell("", title, kw, ds, fn,
                 phead(crumb_html("", cat), h1, SUBS.get(fn, ""), cat),
                 inner + "</main>")
    if fn == "morepay.html":
        html = html.replace('<main class="mpage">', '<main class="mpage mp-pay">', 1)
    io.open(os.path.join(MOB, fn), "w", encoding="utf-8").write(html)
    return len(body)


def make_number():
    pc = io.open(os.path.join(ROOT, "number.html"), encoding="utf-8").read()
    title, kw, ds = meta_of(pc)
    D = __import__("json").load(io.open(os.path.join(MOB, "data.json"), encoding="utf-8"))
    LIB = "http://cha.t400.com.cn/"
    def money(v):
        try:
            return "{:,}".format(int(str(v).replace(",", "")))
        except Exception:
            return v
    BRAND = [("中国联通", "4000 / 4006"), ("中国电信", "4008 / 4009"), ("中国移动", "4001 / 4007")]
    out = ['<div class="nlead"><div class="nlead-hd"><span class="nlead-tag">实时选号</span>'
           '<b>6 个号段 · 3 大运营商</b></div>'
           '<p>按运营商号段浏览，或直接进入实时号码库按价位筛选；选号技巧与常见问题整理在本页。</p>'
           '<div class="nlead-nums"><div><b>6</b><span>个号段</span></div>'
           '<div><b>3</b><span>家运营商</span></div>'
           '<div><b>7×24</b><span>售后响应</span></div></div>'
           '<a class="btnp" href="%s" rel="noopener">进入实时号码库</a>'
           '<p class="mnote">号码库为实时选号系统，号码与价格以库内展示为准。</p></div>' % LIB]
    out.append('<h2 class="mh">按号段选号</h2><div class="nops">')
    for gi, r in enumerate(D["ranges"][:3]):
        nums = r["items"][:2]
        cells = "".join('<span><b>%s</b><i>%s 元/年</i></span>' % (x["num"], money(x["price"]) or "咨询")
                        for x in nums)
        out.append(
            '<a class="nop op%d" href="%s" rel="noopener">'
            '<div class="nop-hd"><i class="nb-i">%s</i>'
            '<div class="nop-t"><b>%s</b><span>%s 号段</span></div><em class="nop-go">›</em></div>'
            '<div class="nop-nums">%s</div>'
            '<div class="nop-ft">查看%s全部号码</div></a>'
            % (gi + 1, LIB, ["联", "电", "移"][gi], BRAND[gi][0], BRAND[gi][1], cells, BRAND[gi][0][2:]))
    out.append("</div>")
    out.append('<a class="nad" href="morepay.html"><span class="nad-k">限时充返</span>'
               '<b>充返套餐 8 档，按需组合</b>'
               '<i>含 18 项增值功能，开通即用</i>'
               '<em>查看特惠套餐 ›</em></a>')
    out.append('<h2 class="mh">今日推荐号码</h2><p class="mnote">今日特价，可直接致电 400-999-0004 锁号。</p>'
               '<div class="nrec-grid">')
    for group in D["daily"][:3]:
        for it in group[:3]:
            out.append('<a class="nrec" href="%s" rel="noopener"><b>%s</b><span>%s<em>元/年</em></span><i>›</i></a>'
                       % (LIB, it["num"], money(it["price"]) or "咨询"))
    out.append('<a class="nrec" href="%s" rel="noopener"><b>400-066-0777</b><span>365<em>元/年</em></span><i>›</i></a></div>' % LIB)
    scarce = re.findall(r"<p>(4\d{2}-\d{3}-\d{4})</p>", pc)[:6]
    if scarce:
        out.append('<h2 class="mh">稀缺靓号</h2><div class="nscarce">')
        for n in scarce:
            out.append('<a class="scell" href="tel:4009990004"><b>%s</b><span>立即抢购</span></a>' % n)
        out.append("</div>")
    tree = parse(pc)
    tips = []
    def find_tips(n):
        for c in n.children:
            if isinstance(c, str):
                continue
            if "jiqiao" in cls_of(c):
                tips.extend(blocks(c, ""))
                return True
            if find_tips(c):
                return True
        return False
    find_tips(tree)
    tips = prune([t for t in tips if t.strip()])
    if tips:
        tiphtml = "\n".join(tips)
        tiphtml = tiphtml.replace("哦！", "。").replace("哦!", "。").replace("如:", "如：").replace("如： ", "如：")
        out.append('<h2 class="mh" id="tips">选号技巧</h2><div class="mtips">' + tiphtml + "</div>")
    helps = re.findall(r'href="/news/xhbz/(\d+)\.html"[^>]*>(.*?)</a>', pc)
    if helps:
        out.append('<a class="nad nad-alt" href="problem.html"><span class="nad-k">免费体验</span>'
                   '<b>来电弹屏 · 通话录音 · 坐席绑定</b>'
                   '<i>企业级功能，先试用再开通</i>'
                   '<em>了解增值功能 ›</em></a>')
        out.append('<h2 class="mh">选号帮助</h2><div class="ncards">')
        for h, t in helps[:8]:
            out.append('<a class="ncard" href="news/xhbz/%s.html"><b>%s</b><i>›</i></a>' % (h, squeeze(re.sub(r"<[^>]+>", "", t))))
        out.append("</div>")
    body = "".join(out)
    html = shell("", title, kw, ds, "number.html",
                 phead(crumb_html("", "选号中心"), "400电话选号中心", SUBS["number.html"], "选号中心"), body + "</main>")
    html = html.replace('<section class="phero">', '<section class="phero phero-num">', 1)
    html = html.replace('<main class="mpage">', '<main class="mpage mp-num">', 1)
    io.open(os.path.join(MOB, "number.html"), "w", encoding="utf-8").write(html)
    return 1


def make_chat2():
    pc = io.open(os.path.join(ROOT, "chat2.html"), encoding="utf-8").read()
    title, kw, ds = meta_of(pc)
    body = """
<div class="mlead"><p>选号、套餐、开通流程、售后问题，都可以直接联系我们。售前 7×24 小时在线，售后 20 分钟内响应。</p></div>
<a class="mcall" href="tel:4009990004"><span>全国服务热线（7×24）</span><b>400-999-0004</b></a>
<div class="kf">
  <div><span>售前咨询 7×24</span><b>400-999-0004</b></div>
  <div><span>售后服务 7×24</span><b>028-84721238</b></div>
  <div><span>传真</span><b>028-67005181</b></div>
  <div><span>邮箱</span><b class="sm">chengdu@shunking.cn</b></div>
</div>
<div class="mcinfo">
  <div class="mci"><i>公司地址</i><b>成都市青羊区顺城大街248号（世界贸易中心B座150）</b></div>
</div>
<div class="p404-btns"><a class="btnp" href="number.html">立即选号</a><a class="btnp ghost" href="morepay.html">查看套餐</a></div>
<h2 class="mh">常见问题</h2>
<div class="ncards">
  <a class="ncard" href="problem.html"><b>400电话是什么，能给企业带来什么？</b><i>›</i></a>
  <a class="ncard" href="news/cjwt/25.html"><b>怎么开通400电话？</b><i>›</i></a>
  <a class="ncard" href="news/cjwt/20.html"><b>申请需要什么资料？</b><i>›</i></a>
  <a class="ncard" href="400qa.html"><b>更多常见问题</b><i>›</i></a>
</div>
"""
    html = shell("", title, kw, ds, "chat2.html",
                 phead(crumb_html("", "在线咨询"), "在线咨询", SUBS["chat2.html"], "在线咨询"), body + "</main>")
    io.open(os.path.join(MOB, "chat2.html"), "w", encoding="utf-8").write(html)
    return 1


def make_404():
    pc = io.open(os.path.join(ROOT, "404.html"), encoding="utf-8").read()
    title, kw, ds = meta_of(pc)
    body = ('<div class="p404">'
            '<b>404</b><h1>页面不存在或已调整</h1>'
            '<p>链接可能已失效。你可以返回首页，或直接浏览选号中心与特惠套餐。</p>'
            '<div class="p404-btns"><a class="btnp" href="index.html">返回首页</a>'
            '<a class="btnp ghost" href="number.html">去选号</a></div>'
            '<a class="p404-tel" href="tel:4009990004">或致电 400-999-0004</a>'
            "</div></main>")
    html = shell("", title, kw, ds, "404.html",
                 phead(crumb_html("", "404"), "页面不存在", SUBS["404.html"], "404"), body)
    io.open(os.path.join(MOB, "404.html"), "w", encoding="utf-8").write(html)


def article_body(pc, p):
    m = re.search(r'<div class="newstext">(.*?)</div>\s*</div>', pc, re.S)
    seg = m.group(1) if m else pc
    # 已失效的兄弟站外链降级为纯文本，避免死链
    seg = re.sub(r'<a[^>]+href="https?://(?:www\.)?(?:xzys\.com\.cn|xzhy\.net\.cn)[^"]*"[^>]*>(.*?)</a>', r'\1', seg, flags=re.S)
    out = blocks(parse(seg), p)
    return "\n".join(out)


def article_dates():
    d = {}
    for f in ("index.html", "index_2.html"):
        txt = io.open(os.path.join(ROOT, "news", f), encoding="utf-8").read()
        for cat, num, date in re.findall(
                r'/news/([a-z]+)/(\d+)\.html"[^>]*>[\s\S]*?</div>\s*<span class="time">[\s\S]*?(\d{4}-\d{2}-\d{2})',
                txt):
            d[(cat, num + ".html")] = date
    return d


def article_head(crumb, title, date, cname):
    meta = [x for x in (date, cname, "舜王通信") if x]
    return ('<main class="mpage"><section class="artbanner">'
            '<img src="/skcms/images/mobile/news-banner.jpg" alt="舜王通信新闻公告">'
            '<nav class="crumb">%s</nav></section>'
            '<section class="arthead"><h1>%s</h1><div class="ameta">%s</div></section>'
            % (crumb, H.escape(title),
               '<i>·</i>'.join('<span>%s</span>' % H.escape(x) for x in meta)))


def list_page(fn, p, title, kw, ds, items, crumb_name, page_nav="", total=None):
    cards = []
    for href, art, cat in items:
        cards.append('<a class="ncard" href="%s">'
                     '<span class="ncat">%s</span><b>%s</b><i>›</i></a>' % (href, cat, H.escape(art)))
    if crumb_name not in ("新闻公告",):
        page_nav += '<div class="pager"><a href="../index.html">‹ 返回新闻中心</a></div>'
    body = ('<main class="mpage">' + phead(crumb_html(p, crumb_name), crumb_name.replace("_", " "),
                                            "共 %d 篇，按时间倒序排列" % (total or len(items)), crumb_name)
            + '<div class="ncards">' + "".join(cards) + "</div>" + page_nav + "</main>")
    html = shell(p, title, kw, ds, "news/index.html", "", body)
    io.open(os.path.join(fn), "w", encoding="utf-8").write(html)


def build_news():
    arts = []
    for cat, cname in CATS:
        folder = os.path.join(ROOT, "news", cat)
        for fn in os.listdir(folder):
            if not fn.endswith(".html") or fn == "index.html":
                continue
            pc = io.open(os.path.join(folder, fn), encoding="utf-8").read()
            title, kw, ds = meta_of(pc)
            art = first_seg(title)
            key = int(re.sub(r"\D", "", fn) or 0)
            arts.append((cat, cname, fn, art, title, kw, ds, key))
    arts.sort(key=lambda a: (a[7], a[0]), reverse=True)

    # 文章页
    made = 0
    DATES = article_dates()
    for cat, cname, fn, art, title, kw, ds, key in arts:
        pc = io.open(os.path.join(ROOT, "news", cat, fn), encoding="utf-8").read()
        p = "../../"
        outdir = os.path.join(MOB, "news", cat)
        os.makedirs(outdir, exist_ok=True)
        body = article_body(pc, p)
        sisters = [a for a in arts if a[0] == cat]
        k = [i for i, a in enumerate(sisters) if a[2] == fn][0]
        newer = sisters[k - 1] if k > 0 else None
        older = sisters[k + 1] if k + 1 < len(sisters) else None
        nav = ['<div class="artnav">']
        if newer:
            nav.append('<a href="%s"><i>上一篇</i><b>%s</b></a>' % (newer[2], H.escape(newer[3])))
        if older:
            nav.append('<a href="%s"><i>下一篇</i><b>%s</b></a>' % (older[2], H.escape(older[3])))
        nav.append('<a class="back" href="index.html"><i>返回</i><b>%s列表</b></a>' % cname)
        nav.append("</div>")
        head = article_head(crumb_html(p, cname, "news/%s/index.html" % cat) + "<i>/</i><span>正文</span>",
                            art, DATES.get((cat, fn), ""), cname)
        html = shell(p, title, kw, ds, "news/index.html", "", head + body + "".join(nav) + "</main>")
        io.open(os.path.join(outdir, fn), "w", encoding="utf-8").write(html)
        made += 1

    # 栏目列表页
    for cat, cname in CATS:
        items = [(a[2], a[3], cname) for a in arts if a[0] == cat]
        p = "../../"
        t = "%s列表_%s-舜王通信" % (cname, "400电话")
        k = "400电话,400电话办理,企业400电话,%s" % cname
        d = "舜王通信%s列表：共 %d 篇，涵盖办理、资费、选号与使用中的实际问题，按时间倒序排列。" % (cname, len(items))
        list_page(os.path.join(MOB, "news", cat, "index.html"), p, t, k, d,
                  [(h, art, cname) for h, art, _ in items], cname)

    # 新闻首页 + 第二页
    all_items = [("%s/%s" % (a[0], a[2]), a[3], a[1]) for a in arts]
    page1, page2 = all_items[:20], all_items[20:]
    pc = io.open(os.path.join(ROOT, "news", "index.html"), encoding="utf-8").read()
    t1, k1, d1 = meta_of(pc)
    nav1 = '<div class="pager"><span>第 1 页 / 共 2 页</span><a href="index_2.html">下一页 ›</a></div>'
    list_page(os.path.join(MOB, "news", "index.html"), "../", t1, k1, d1, page1, "新闻公告", nav1, len(all_items))

    pc2 = io.open(os.path.join(ROOT, "news", "index_2.html"), encoding="utf-8").read()
    t2, k2, d2 = meta_of(pc2)
    nav2 = '<div class="pager"><a href="index.html">‹ 上一页</a><span>第 2 页 / 共 2 页</span></div>'
    list_page(os.path.join(MOB, "news", "index_2.html"), "../", t2, k2, d2, page2, "新闻公告", nav2, len(all_items))
    return made, len(all_items)


def main():
    cnt = 0
    for fn, src, cat in ROOT_PAGES:
        if fn == "number.html":
            make_number()
        elif fn == "chat2.html":
            make_chat2()
        else:
            make_root_page(fn, src, cat)
        cnt += 1
    make_404()

    made, total = build_news()
    print("root pages:", cnt + 2, "news articles:", made, "total news items:", total)


if __name__ == "__main__":
    main()