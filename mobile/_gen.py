# -*- coding: utf-8 -*-
"""舜王通信 · 移动端首页生成器（v6：幻灯 + 广告位 + 浅色栏目标题 + 新页脚）"""
import io, json, re, html as H

ROOT = r"C:\Users\赵保路\Documents\GitHub\t400-cc"
D = json.load(io.open(ROOT + r"\mobile\data.json", encoding="utf-8"))

PC = io.open(ROOT + r"\index.html", encoding="utf-8").read()
seg = PC[PC.find('class="khlbx"'): PC.find('class="cztc"')]
scarce = re.findall(r"<p>(4\d{2}-\d{3}-\d{4})</p>", seg)[:6]

NAV = [("网站首页", "index.html"),
       ("了解400", "problem.html"),
       ("特惠套餐", "morepay.html"),
       ("选号中心", "number.html"),
       ("客户集锦", "client.html"),
       ("关于我们", "about.html"),
       ("新闻公告", "news/index.html")]

E = []
def add(s): E.append(s)

# 广告位：标题 / 副文案 / 链接 / 配色序号
ADS = [
    ("15 项企业级功能", "来电弹屏、录音、报表一站开通", "../problem.html", 1),
    ("靓号先到先得", "联通 / 电信 / 移动三大号段在线筛选", "../number.html", 2),
    ("今日限时特价", "推荐号码 365 元/年 起，每日更新", "../number.html", 3),
    ("按需开通 费用透明", "18 项增值功能在线开通，不用加硬件", "chat2.html", 4),
    ("来电即见客户资料", "智能弹屏 + 多账号管理，办公提速", "../client.html", 5),
    ("团体账号 可谈", "多号码统一管理、话费共享，支持面议", "../morepay.html", 6),
    ("办理只要 4 步", "选号 → 套餐 → 资料 → 开通，流程全程有人跟", "chat2.html", 9),
    ("400 电话怎么选", "号段、资费、开通流程 3 分钟看懂", "../problem.html", 7),
    ("7×24 小时全年无休", "20 分钟内响应，售前售后同一个团队", "chat2.html", 8),
]
_ad_i = [0]
def ad():
    t, s, href, n = ADS[_ad_i[0]]
    _ad_i[0] += 1
    add('<section class="ad"><div class="ad-in a%d">'
        '<div class="ad-t"><b>%s</b><span>%s</span></div>'
        '<a class="ad-go" href="%s">去看看</a></div></section>' % (n, t, s, href))

# ============ head ============
add("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="format-detection" content="telephone=no">
<title>成都400电话办理_成都联通400电话申请_企业400电话-舜王通信</title>
<meta name="keywords" content="成都400电话,400电话办理,成都400电话申请,联通400电话,企业400电话,400号段选号,400电话资费">
<meta name="description" content="舜王通信（成都舜王科技有限公司综合业务部）提供成都400电话申请、选号、开通与售后一站式服务：联通400电话一级授权，号码现选现开，7×24小时售前咨询，20分钟内售后响应，另提供在线客服、网络传真、CRM 与呼叫中心等企业通信服务。">
<script src="/mobile/js/pagemode.js" type="text/javascript"></script>
<link rel="stylesheet" href="css/mobile.css">
<script src="js/mobile.js" defer></script>
<script src="js/home.js" defer></script>
</head>
<body>

<header class="hd">
  <div class="hd-in">
    <a class="logo" href="index.html">
      <img class="lg" src="/skcms/images/logo.png" alt="舜王通信 400电话">
      <i class="sep" aria-hidden="true"></i>
      <span class="lt-wrap"><img class="lt" src="/skcms/images/lt.png" alt="中国移动 中国电信 中国联通 授权代理商"></span>
    </a>
    <i class="hd-sep" aria-hidden="true"></i>
    <div class="hd-act"><a class="hd-tel" href="tel:4009990004">400-999-0004</a><button class="burger" type="button" data-drawer aria-label="打开导航"><i></i><i></i><i></i></button>
    </div>
  </div>
</header>

<div class="hd-fix" id="hdFix">
  <div class="hd-in">
    <a class="logo" href="index.html">
      <img class="lg" src="/skcms/images/logo.png" alt="舜王通信">
      <i class="sep" aria-hidden="true"></i>
      <span class="lt-wrap"><img class="lt" src="/skcms/images/lt.png" alt=""></span>
    </a>
    <i class="hd-sep" aria-hidden="true"></i>
    <div class="hd-act"><a class="hd-tel" href="tel:4009990004">400-999-0004</a><button class="burger" type="button" data-drawer aria-label="打开导航"><i></i><i></i><i></i></button>
    </div>
  </div>
</div>

<div class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer-mask" data-close></div>
  <aside class="drawer-panel">
    <div class="drawer-hd">
      <b>导航</b>
      <button class="drawer-x" type="button" data-close aria-label="关闭">×</button>
    </div>
    <nav class="drawer-nav">
""")
for i, (t, h) in enumerate(NAV):
    add('      <a href="%s"%s>%s</a>' % (h, ' class="on"' if i == 0 else "", t))
add("""    </nav>
    <div class="drawer-ft">
      <a class="dbtn dbtn-tel" href="tel:4009990004">拨打 400-999-0004</a>
      <a class="dbtn dbtn-chat" href="chat2.html">在线咨询</a>
    </div>
  </aside>
</div>
""")

# ============ hero 幻灯 ============
add('<section class="hero"><div class="stage">')
for i, s in enumerate(D["slides"]):
    cls = "slide s%d on" % (i + 1) if i == 0 else "slide s%d" % (i + 1)
    add('<article class="%s"><div class="slide-txt"><h2>%s</h2>%s</div>'
        '<div class="slide-pic"><img src="%s" alt="%s"></div></article>'
        % (cls, s["title"], "".join("<p>%s</p>" % l for l in s["lines"]), s["img"], s["title"]))
add('</div><div class="dots">')
for i in range(len(D["slides"])):
    add('<button type="button" class="%s" data-i="%d" aria-label="第%d张"></button>'
        % ("dot on" if i == 0 else "dot", i, i + 1))
add("</div></section>")

# ============ 查号 ============
add("""
<section class="block query">
  <h2>查询 400 号码</h2>
  <p class="sub">输入想要的号码，或进入号码库按号段筛选</p>
  <form action="http://cha.t400.com.cn/" method="get" target="_blank">
    <div class="cells">
      <span class="c400">4</span>
      <span class="c400">0</span>
      <span class="c400">0</span>
      <input type="tel" inputmode="numeric" maxlength="1" name="n1">
      <input type="tel" inputmode="numeric" maxlength="1" name="n2">
      <input type="tel" inputmode="numeric" maxlength="1" name="n3">
      <input type="tel" inputmode="numeric" maxlength="1" name="n4">
      <input type="tel" inputmode="numeric" maxlength="1" name="n5">
      <input type="tel" inputmode="numeric" maxlength="1" name="n6">
      <input type="tel" inputmode="numeric" maxlength="1" name="n7">
    </div>
    <button class="btn btn-main" type="submit">查 询</button>
  </form>
</section>

<section class="trust">
  <div><b>联通授权</b><span>一级代理商</span></div>
  <div><b>资质齐全</b><span>增值电信许可</span></div>
  <div><b>6 万+</b><span>企业用户</span></div>
  <div><b>20 分钟</b><span>售后响应</span></div>
</section>
""")

# ============ 400 特色功能 ============
ad()
add('<section class="sec"><div class="sec-hd"><h2>400 特色功能</h2><span>15 项能力</span></div>'
    '<div class="g3">')
for f in D["features"]:
    add('<div class="cell"><img src="%s" alt=""><p>%s</p></div>' % (f["img"], f["name"]))
add('</div><a class="rowlink" href="problem.html">查看功能详情<i>›</i></a></section>')

# ============ 号码推荐 ============
BRAND = ["中国联通 4000 / 4006 号段", "中国电信 4008 / 4009 号段", "中国移动 4001 / 4007 号段"]
# 第三组每页签原为 3 条，按同号段补足第 4 条（沿用邻近号码的价位与原价）
EXTRA = {
    2: {0: {"num": "400-188-9928", "price": "600", "origin": "¥1200/年"},
        1: {"num": "400-135-6636", "price": "500", "origin": "¥960/年"},
        2: {"num": "400-111-6608", "price": "18000", "origin": "¥36000/年"},
        3: {"num": "400-111-5165", "price": "18000", "origin": "¥36000/年"}}
}
ad()
add('<section class="sec"><div class="sec-hd"><h2>号码推荐</h2><a class="hd-link" href="number.html">全部号码</a></div>')
for gi, r in enumerate(D["ranges"][:3]):
    its, tabs = r["items"], r["tabs"]
    per = max(1, len(its) // len(tabs))
    add('<div class="numbox"><h3>%s</h3><div class="tabs" data-g="%d">' % (BRAND[gi], gi))
    for ti, t in enumerate(tabs):
        add('<button class="tab%s" type="button" data-t="%d">%s</button>' % (" on" if ti == 0 else "", ti, t))
    add("</div>")
    for ti in range(len(tabs)):
        grp = its[ti * per:(ti + 1) * per]
        extra = EXTRA.get(gi, {}).get(ti)
        if extra:
            grp = grp + [extra]
        add('<ul class="nlist"%s>' % ("" if ti == 0 else " hidden"))
        for it in grp:
            price = '<em>¥%s/年</em>' % it["price"] if it["price"] else ""
            origin = '<s>%s</s>' % it["origin"] if it["origin"] else ""
            add('<li class="nli"><b>%s</b><div class="nrow"><span class="np">%s%s</span>'
                '<a class="ask" href="chat2.html">咨询</a></div></li>' % (it["num"], price, origin))
        add("</ul>")
    add("</div>")
add("</section>")

# ============ 超值套餐 ============
add("""
<section class="plan">
  <span class="tag">超值套餐</span>
  <h2>办两年送一年</h2>
  <p class="plan-line">预存 <b>1000</b> 元，实得 <b>3300</b> 元话费</p>
  <p class="plan-note">每分钟话费低至 6 分钱，另送 200 元功能礼包；免费体验手机客户端，随时随地管理客户信息。</p>
  <div class="plan-btns">
    <a class="btn btn-white" href="morepay.html">套餐详情</a>
    <a class="btn btn-line" href="chat2.html">在线咨询</a>
  </div>
</section>
""")

# ============ 今日推荐 + 稀缺 ============
ad()
add('<section class="sec"><div class="sec-hd"><h2>今日推荐号码</h2><span>限时特价</span></div><div class="daily">')
for group in D["daily"][:3]:
    for it in group[:3]:
        add('<div class="dcard"><b>%s</b><span>%s 元/年</span></div>' % (it["num"], it["price"] or "咨询"))
# 第 10 个（原 9 个为 3 组各 3 条，补 1 条凑满两列）
add('<div class="dcard"><b>400-066-0777</b><span>365 元/年</span></div>')
add("</div>")
if scarce:
    add('<div class="scarce"><div class="sc-hd"><h3>稀缺靓号</h3><span>限时抢购 · 手慢无</span></div><div class="sc-grid">')
    for n in scarce:
        add('<a class="scell" href="chat2.html"><b>%s</b><span>立即抢购 <em>›</em></span></a>' % n)
    add("</div></div>")
add("</section>")

# ============ 增值功能（前 16 项展示，其余折叠） ============
ad()
gns = D["gn"]
def g4(g):
    add('<button class="g4" type="button" data-n="%s" data-p="%s" data-d="%s">'
        '<img src="%s" alt=""><b>%s</b><em>%s</em></button>'
        % (H.escape(g["name"], quote=True), H.escape(g["price"].replace("原价",""), quote=True),
           H.escape(g["desc"], quote=True), g["img"], g["name"], g["price"].replace("原价","")))
add('<section class="sec"><div class="sec-hd"><h2>增值功能</h2><span>%d 项 · 点选看说明</span></div><div class="gn4">' % len(gns))
for g in gns[:16]:
    g4(g)
add("</div>")
if len(gns) > 16:
    add('<div class="gn4 more" id="gnMore" hidden>')
    for g in gns[16:]:
        g4(g)
    add("</div>")
    add('<button class="gn-toggle" type="button" id="gnToggle">'
        '展开另外 %d 项<i>▾</i></button>' % (len(gns) - 16))
add("</section>")

# ============ 智能服务（原行业特色服务） ============
ad()
add('<section class="sec"><div class="sec-hd"><h2>智能服务</h2><span>场景化办公</span></div>')
for s in D["services"]:
    add('<div class="svc"><img src="%s" alt=""><div class="svc-t"><b>%s</b><p>%s</p></div></div>'
        % (s["img"], s["title"], s["desc"]))
add("</section>")

# ============ 促销套餐（v7 重设：深蓝金额头 + 三行让利） ============
ad()
add("""
<section class="sec"><div class="sec-hd"><h2>促销套餐</h2><a class="hd-link" href="morepay.html">全部套餐</a></div>
<div class="promo">
""")
rows = [("8000", "充一年 8000 元 / 两年立减 4000 元 / 三年立减 8000 元", "热销"),
        ("6000", "充一年 6000 元 / 两年立减 3000 元 / 三年立减 6000 元", ""),
        ("2600", "充一年 2600 元 / 两年立减 1300 元 / 三年立减 2600 元", "热销"),
        ("1800", "充一年 1800 元 / 两年立减 900 元 / 三年立减 1800 元", "推荐"),
        ("1600", "充一年 1600 元 / 两年立减 800 元 / 三年立减 1600 元", ""),
        ("1000", "充一年 1000 元 / 两年立减 500 元 / 三年立减 1000 元", ""),
        ("600", "充一年 600 元", "")]
for amt, txt, flag in rows:
    parts = txt.split(" / ")
    parts[0] = parts[0].replace("充一年 ", "充 ")
    if len(parts) > 1:
        parts[1] = parts[1].replace("两年立减 ", "立减 ")
    if len(parts) > 2:
        parts[2] = parts[2].replace("三年立减 ", "立减 ")
    labs = ["1 年", "2 年", "3 年"]
    lines = "".join('<span><i>%s</i>%s</span>' % (labs[i], p) for i, p in enumerate(
        [__import__("re").sub(r"(\d+)", r"<b>\1</b>", x) for x in parts]))
    add('<div class="pcard%s"><div class="ph"><b>%s<i>元</i></b>%s</div><div class="pl">%s</div></div>'
        % (" hot" if flag else "", amt,
           '<em>%s</em>' % flag if flag else "", lines))
add('<div class="pcard neg"><div class="ph"><b class="neg">面议</b></div>'
    '<div class="pl"><span><i>团体</i>多号码统一管理</span><span><i>方案</i>电话咨询专属报价</span></div></div>')
add("""
</div>
<p class="note">以上为套餐档位与让利规则，具体资费与号码类型请咨询客服确认。</p>
</section>
""")

# ============ 办理流程 + 所需材料 ============
ad()
add("""
<section class="sec"><div class="sec-hd"><h2>办理流程</h2><span>4 步即可开通</span></div>
<div class="flow">
  <div class="fstep"><i>1</i><div class="fbody"><b>选择号码</b><p>咨询客服选择，根据您喜欢的数字组合选择优质号码。</p></div></div>
  <div class="fstep"><i>2</i><div class="fbody"><b>选择套餐</b><p>专业客服根据您的话务量及业务需求，制定适合您的优惠套餐。</p></div></div>
  <div class="fstep"><i>3</i><div class="fbody"><b>提交资料</b><p>办理时需要提交营业执照、绑定号码凭证、法人身份证、业务受理单。</p></div></div>
  <div class="fstep"><i>4</i><div class="fbody"><b>开通服务</b><p>审核资料无误，确认付款后，我们将快速为您开通使用。</p></div></div>
</div>
<div class="mats"><h3>所需材料</h3><div class="mat-row">
  <span class="mat">营业执照</span>
  <span class="mat">绑定号码凭证</span>
  <span class="mat">法人身份证</span>
  <span class="mat">业务受理单</span>
</div></div>
</section>
""")

# ============ 新闻 ============
ad()
add('<section class="sec"><div class="sec-hd"><h2>新闻公告</h2><a class="hd-link" href="news/index.html">更多</a></div><div class="news">')
for n in D["news"][:5]:
    add('<a href="/%s">%s</a>' % (n["href"].lstrip("/"), n["title"]))
add("</div></section>")

# ============ 客服 ============
ad()
add("""
<section class="sec"><div class="sec-hd"><h2>客服中心</h2><span>售前售后同一团队</span></div>
  <div class="kf">
    <div><span>售前咨询 7×24</span><b>400-999-0004</b></div>
    <div><span>售后服务 7×24</span><b>028-84721238</b></div>
    <div><span>传真</span><b>028-67005181</b></div>
    <div><span>邮箱</span><b class="sm">chengdu@shunking.cn</b></div>
  </div>
</section>
""")

# ============ 友情链接 ============
add('<section class="links"><h3>友情链接</h3><div class="link-row">')
for l in D["links"]:
    add('<a href="%s" target="_blank">%s</a>' % (l["href"], l["name"]))
add("</div></section>")

# ============ 页脚（v6） ============
add("""
<footer class="ft">
  <div class="ft-top">
    <div class="ft-top-in">
      <div class="ft-tel">
        
        <a href="tel:4009990004">400-999-0004</a>
      </div>
      <a class="ft-chat" href="chat2.html">在线咨询</a>
    </div>
  </div>
  <div class="ft-body">
    <div class="ft-card">
      <div class="ft-logo">
        <img class="lg" src="/skcms/images/logo.png" alt="舜王通信">
        <img class="lt" src="/skcms/images/lt.png" alt="">
      </div>
      <b class="ft-name">成都舜王科技有限公司综合业务部</b>
      <p class="ft-slog">联通 400 电话一级授权代理商 · 工信部核准增值电信业务经营</p>
      <div class="ft-line"></div>
      <div class="ft-addr">
        <span class="pin">◎</span>
        <div>
          <b>公司地址</b>
          <p>成都市青羊区顺城大街248号世界贸易中心B座</p>
        </div>
      </div>
    </div>

    <div class="ft-grid">
      <a href="number.html"><b>选号中心</b><span>三大号段在线筛选</span></a>
      <a href="morepay.html"><b>特惠套餐</b><span>充返优惠 8 档可选</span></a>
      <a href="client.html"><b>客户集锦</b><span>6 万+ 企业用户</span></a>
      <a href="news/index.html"><b>新闻公告</b><span>行业动态与政策</span></a>
    </div>

    <div class="ft-kf">
      <div><span>办理热线</span><b><a href="tel:4009990004">400-999-0004</a></b></div>
      <div><span>售后服务</span><b><a href="tel:02884721238">028-84721238</a></b></div>
      <div><span>传真号码</span><b>028-67005181</b></div>
      <div><span>电子邮箱</span><b class="sm">chengdu@shunking.cn</b></div>
    </div>

    <div class="ft-legal">
      <p class="rows"><span>蜀ICP备16023211号</span><span>苏ICP备14043129号</span><span>川公网安备 51010802000011号</span></p>
      <p class="rows">增值电信业务经营许可证：川B2-20240767号</p>
      <p class="tip">400 电话、联通 400 电话、企业 400 电话、在线电话、企业 CRM 等</p>
      <p class="cr">Copyright &copy; 2015-2026 成都舜王科技有限公司综合业务部 / 徐州鸿扬网络信息技术有限公司</p>
    </div>
  </div>
</footer>

<div class="sheet" id="sheet" aria-hidden="true">
  <div class="sheet-mask" data-sclose></div>
  <div class="sheet-box">
    <h3 id="shN"></h3>
    <p class="sh-p" id="shP"></p>
    <p class="sh-d" id="shD"></p>
    <button class="sheet-ok" type="button" data-sclose>知道了</button>
  </div>
</div>

<div class="bar" id="bar">
  <a class="bar-tel" href="tel:4009990004">400-999-0004</a>
  <a class="bar-chat" href="chat2.html">在线咨询</a>
</div>


</body>
</html>
""")

HTML_OUT = "".join(E)
HTML_OUT = HTML_OUT.replace('href="../', 'href="')
HTML_OUT = HTML_OUT.replace('href="/news/', 'href="news/')
HTML_OUT = HTML_OUT.replace('href="http://www.t400.cc/chat2.html"', 'href="chat2.html"')
io.open(ROOT + r"\mobile\index.html", "w", encoding="utf-8").write(HTML_OUT)
print("written chars:", sum(len(x) for x in E))

