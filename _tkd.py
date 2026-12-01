# -*- coding: utf-8 -*-
"""PC 站全站 TKD 优化：统一改写 title / keywords / description。
- 根目录 11 个页面用人工映射
- news 下 39 个文章页按栏目 + 文章标题 + 正文首段生成
"""
import io, os, re, json

ROOT = r"C:\Users\赵保路\Documents\GitHub\t400-cc"

ROOT_MAP = {
 "index.html": (
   "成都400电话办理_成都联通400电话申请_企业400电话-舜王通信",
   "成都400电话,400电话办理,成都400电话申请,联通400电话,企业400电话,400号段选号,400电话资费",
   "舜王通信（成都舜王科技有限公司综合业务部）提供成都400电话申请、选号、开通与售后一站式服务：联通400电话一级授权，号码现选现开，7×24小时售前咨询，20分钟内售后响应，另提供在线客服、网络传真、CRM 与呼叫中心等企业通信服务。"),
 "problem.html": (
   "400电话是什么_办理流程与资费说明-舜王通信",
   "400电话是什么,400电话办理流程,400电话资费,400电话开通,企业400电话",
   "介绍400电话业务：主叫被叫分摊付费，全国统一接入号码可转接多部固话与手机，无需加拨区号、不付长途费，适用于电商、金融、旅游、物流、招商等行业的售前售后，并说明办理条件、开通流程与资费构成。"),
 "morepay.html": (
   "成都400电话特惠套餐_充返优惠与资费档位-舜王通信",
   "400电话套餐,成都400电话资费,400电话充返,400电话优惠,企业400电话套餐",
   "成都400电话特惠套餐：8000、6000、2600、1800、1600、1000、600 元多档充返，充一年起、两年三年另有立减，办两年送一年，预存 1000 元实得 3300 元话费，分钟话费低至 6 分钱，附各档让利规则与办理入口。"),
 "number.html": (
   "400电话选号中心_联通电信移动号段在线选号-舜王通信",
   "400电话选号,400号码,4000号段,4008号段,4001号段,企业靓号",
   "舜王通信400电话选号中心：联通 4000/4006、电信 4008/4009、移动 4001/4007 三大号段在线筛选，今日限时购、本期推荐、热门人气与特级号码分类展示，价格与年费透明，号码现选现开。"),
 "client.html": (
   "客户集锦_400电话企业客户案例-舜王通信",
   "400电话客户案例,企业400电话客户,400电话合作企业",
   "舜王通信400电话服务客户集锦：覆盖电商、教育、医疗、物流、制造等行业，累计 6 万+ 企业用户在用，展示不同规模企业的号码选择与通信方案，可作选号与套餐参考。"),
 "about.html": (
   "关于我们_成都400电话授权服务商与公司资质-舜王通信",
   "舜王通信,成都舜王科技,400电话授权代理商,增值电信业务许可证",
   "成都舜王科技有限公司综合业务部（舜王通信）：联通400电话一级授权代理商，持工信部核准增值电信业务经营许可证（川B2-20240767），提供400电话办理、选号、开通、售后及企业通信配套服务，办公地址成都市青羊区顺城大街 248 号世界贸易中心 B 座。"),
 "400qa.html": (
   "400电话常见问题_办理、资费与使用答疑-舜王通信",
   "400电话常见问题,400电话答疑,400电话资费问题,400电话办理问题",
   "汇总400电话办理常见问题：需要什么资料、多久开通、号码如何选、资费怎么算、能否转接手机、发票与续费如何处理，逐条给出解答与办理指引。"),
 "chat2.html": (
   "在线咨询_400电话选号与套餐咨询-舜王通信",
   "400电话咨询,400电话在线客服,400电话办理咨询",
   "舜王通信在线咨询：选号、套餐、开通流程与售后问题在线解答，服务热线 400-999-0004，7×24 小时售前咨询，20 分钟内售后响应。"),
 "404.html": (
   "页面不存在_返回400电话首页-舜王通信",
   "400电话,成都400电话,舜王通信",
   "您访问的页面不存在或已调整，请返回舜王通信首页查看400电话办理、选号与特惠套餐，或直接拨打 400-999-0004 咨询。"),
 "Client_diqu.html": (
   "成都400电话办理_成都地区业务介绍-舜王通信",
   "成都400电话,成都400电话办理,成都企业400电话,成都联通400电话",
   "成都地区400电话业务介绍：主叫被叫分摊付费，全国统一400号码可转接多部固话与手机，无需加拨区号、不付长途费；成都企业办理可享本地选号、开通与售后支持，服务热线 400-999-0004。"),
}

CATS = {
 "cjwt": ("常见问题", "400电话常见问题,400电话办理疑问"),
 "gsdt": ("公司动态", "舜王通信公司动态,400电话服务动态"),
 "xhbz": ("行业标准", "400电话行业标准,通信行业规范"),
 "xwgg": ("新闻公告", "400电话新闻,通信行业资讯"),
}

BAD = ("ICP备", "公网安备", "Copyright", "新手帮助", "快速通道", "关注微信", "管理平台", "司综合业务部", "chinaz", "网站地图")
def ok(t):
    return len(t) >= 40 and not any(b in t for b in BAD)

def clean(t):
    t = re.sub(r"<[^>]+>", "", t)
    for a, b in (("&ldquo;", "“"), ("&rdquo;", "”"), ("&lsquo;", "‘"), ("&rsquo;", "’"), ("&quot;", '"'), ("&#39;", "'"), ("&nbsp;", " "), ("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&mdash;", "—")):
        t = t.replace(a, b)
    t = t.replace("\u3000", " ").replace("\xa0", " ")
    t = re.sub(r"\s+", " ", t).strip()
    return t

def first_para(html):
    # 取正文容器（新闻页为 .newstext），找不到就取全文最长的段落
    for cls in ["newstext", "news_con", "article", "content"]:
        i = html.find('class="')
        m = re.search(r'<div[^>]*class="[^"]*%s[^"]*"[^>]*>' % cls, html)
        if m:
            seg = html[m.end():m.end() + 12000]
            for marker in ['<div class="clear"', '<div id="bottom"', '<div id="bottom"', 'class="bottomC"']:
                j = seg.find(marker)
                if j > 0:
                    seg = seg[:j]
            best = ""
            for p in re.findall(r"<p[^>]*>(.*?)</p>", seg, re.S) + re.findall(r"<div[^>]*>(.*?)</div>", seg, re.S):
                t = clean(p)
                if ok(t) and len(t) > len(best):
                    best = t
            if ok(best):
                return best
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S)
    ri = body.find('id="right"')
    if ri > 0:
        body = body[ri:]
        cl = body.find('<div class="clear"')
        if cl > 0:
            body = body[:cl]
    best = ""
    for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S) + re.findall(r"<div[^>]*>(.*?)</div>", body, re.S):
        t = clean(p)
        if ok(t) and len(t) > len(best):
            best = t
    return best

def scrub(t):
    for a, b in (("鸿扬科技增值业务部", "舜王通信"), ("鸿扬科技", "舜王通信"), ("鸿扬", "舜王通信")):
        t = t.replace(a, b)
    return t

def build_desc(text, limit=118):
    t = text.replace("　", " ")
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    for sep in ["。", "；", "！", "？"]:
        i = cut.rfind(sep)
        if i >= 60:
            return cut[:i + 1]
    return cut.rstrip("，、 ") + "……"

def set_tkd(html, title, keywords, desc):
    title_tag = "<title>%s</title>" % title
    kw_tag = '<meta name="keywords" content="%s" />' % keywords
    ds_tag = '<meta name="description" content="%s" />' % desc
    if re.search(r"<title>.*?</title>", html, re.S):
        html = re.sub(r"<title>.*?</title>", title_tag, html, count=1, flags=re.S)
    else:
        html = html.replace("<head>", "<head>\n" + title_tag, 1)
    if re.search(r'<meta\s+name="keywords"[^>]*>', html, re.I):
        html = re.sub(r'<meta\s+name="keywords"[^>]*>', kw_tag, html, count=1, flags=re.I)
    else:
        html = html.replace("</head>", kw_tag + "\n</head>", 1)
    if re.search(r'<meta\s+name="description"[^>]*>', html, re.I):
        html = re.sub(r'<meta\s+name="description"[^>]*>', ds_tag, html, count=1, flags=re.I)
    else:
        html = html.replace("</head>", ds_tag + "\n</head>", 1)
    return html

changed, skipped, empty_fallback = [], [], []

LIST_MAP = {
 "cjwt": ("400电话常见问题_办理答疑列表-舜王通信",
          "400电话常见问题,400电话办理答疑,400电话资费问题",
          "舜王通信400电话常见问题列表：汇总办理条件、所需资料、开通时长、资费计算、号码转接与售后处理等企业关心的问答，逐条给出解答与办理指引。"),
 "gsdt": ("公司动态_400电话服务资讯列表-舜王通信",
          "舜王通信公司动态,400电话服务动态",
          "舜王通信公司动态列表：发布服务升级、办理活动、售后保障与团队动态，方便企业了解最新的400电话办理政策与服务变化。"),
 "xhbz": ("400电话行业标准_通信规范与选号知识-舜王通信",
          "400电话行业标准,通信行业规范,400电话选号知识",
          "400电话行业标准与选号知识列表：整理号段规范、实名与资质要求、号码资源分配与使用注意，帮助企业在合规前提下选到合适号码。"),
 "xwgg": ("新闻公告_400电话行业资讯列表-舜王通信",
          "400电话新闻,400电话行业动态,通信行业资讯",
          "舜王通信新闻公告列表：400电话行业动态、政策与资费变化、办理与使用知识、公司服务通知，帮助企业及时了解通信行业变化。"),
}

NEWS_LIST = [
 ("news/index.html", "新闻公告_400电话行业动态与办理知识-舜王通信",
  "400电话新闻,400电话行业动态,400电话办理知识",
  "舜王通信新闻中心首页：汇集400电话行业动态、政策与资费变化、办理与使用知识、公司服务通知与常见问题解答，按栏目分类浏览。"),
 ("news/index_2.html", "新闻公告第2页_400电话行业资讯-舜王通信",
  "400电话新闻,400电话行业动态,通信行业资讯",
  "舜王通信新闻公告第2页：继续浏览400电话行业动态、办理知识与公司服务通知等历史文章，可按栏目分类查看更多内容。"),
]

for rel, t, k, d in NEWS_LIST:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        skipped.append(rel); continue
    html = io.open(p, encoding="utf-8").read()
    io.open(p, "w", encoding="utf-8").write(set_tkd(html, t, k, d))
    changed.append(rel)

for name, (t, k, d) in ROOT_MAP.items():
    p = os.path.join(ROOT, name)
    if not os.path.exists(p):
        skipped.append(name); continue
    html = io.open(p, encoding="utf-8").read()
    io.open(p, "w", encoding="utf-8").write(set_tkd(html, t, k, d))
    changed.append(name)

for cat, (cname, ckw) in CATS.items():
    folder = os.path.join(ROOT, "news", cat)
    if not os.path.isdir(folder): continue
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".html"): continue
        p = os.path.join(folder, fn)
        html = io.open(p, encoding="utf-8").read()
        if fn == "index.html":
            t, k, d = LIST_MAP[cat]
            io.open(p, "w", encoding="utf-8").write(set_tkd(html, t, k, d))
            changed.append("news/%s/%s" % (cat, fn))
            continue
        m = re.search(r"<title>(.*?)</title>", html, re.S)
        old = clean(m.group(1)) if m else ""
        art = re.split(r"\s*[-_|]\s*", old)[0].strip() or cname
        title = "%s_%s_舜王通信" % (art, cname) if art != cname else "%s_400电话_舜王通信" % cname
        if len(title) > 42:
            title = title[:40].rstrip("_") + "…"
        kw = "400电话,400电话办理,企业400电话," + ckw
        desc = scrub(build_desc(first_para(html)))
        if len(desc) < 40:
            art2 = art.rstrip("？?！!。：: ")
            desc = "%s：舜王通信%s，提供400电话办理、选号、开通与售后支持，具体流程与资费可致电 400-999-0004 咨询。" % (art2, cname)
            empty_fallback.append("news/%s/%s" % (cat, fn))
        io.open(p, "w", encoding="utf-8").write(set_tkd(html, title, kw, desc))
        changed.append("news/%s/%s" % (cat, fn))

print("changed:", len(changed))
print("skipped:", skipped)
print("empty-body fallback:", len(empty_fallback), empty_fallback[:8])
for f in changed[:5]:
    print(" -", f)
