#!/usr/bin/env python3
"""Build and mount all 64 yangmaozhushou-tagged CPS offers onto vooqqqm-root-web safely."""
from html import escape, unescape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
TEMP_DIR = ROOT.parent
BANK_OFFERS_JSON = TEMP_DIR / "bank-campaigns-web/config/cps-offers.json"
ROOT_JTK_JSON = TEMP_DIR / ".root-jtk-links.json"

ASSET_VER = "20261226-cps3"
CHANNEL = "yangmaozhushou"
REL = 'rel="sponsored nofollow noopener"'

# Travelpayouts links generated under Project source=607616 (羊毛助手主站 vooqqqm.com) with Sub ID = yangmaozhushou
TP_MAIN_LINKS = {
    "airalo-hong-kong-esim": "https://airalo.tpk.mx/3lKF0U1f",
    "klook-outbound-deals": "https://klook.tpk.mx/MnO6zqzC",
    "kkday-outbound-tours": "https://kkday.tpk.mx/VndCQ5dO",
    "airalo-global-esim": "https://airalo.tpk.mx/WqbOd0va",
    "qeeq-global-car": "https://qeeq.tpk.mx/WDEv6UxY",
    "airhelp-flight-claim": "https://airhelp.tpk.mx/qfeuzxxW",
    "klook-hk-airport-express": "https://klook.tpk.mx/IGsbwGXT",
    "klook-japan-jr-pass": "https://klook.tpk.mx/YZmmzAAW",
    "economybookings-car": "https://economybookings.tpk.mx/G9j0aP94",
    "kiwitaxi-airport-transfer": "https://kiwitaxi.tpk.mx/ZThD3EJ3",
    "klook-hk-octopus": "https://klook.tpk.mx/M0Fs4dCv",
    "klook-macau-tickets": "https://klook.tpk.mx/D5j15JnJ",
    "yesim-global-esim": "https://yesim.tpk.mx/DthqvlBG",
    "tiqets-museum-passes": "https://tiqets.tpk.mx/zdzlHhxg",
    "localrent-car-rental": "https://localrent.tpk.mx/3LyULLim",
    "getrentacar-global": "https://getrentacar.tpk.mx/UPPer41t",
    "kiwi-intl-flights": "https://kiwi.tpk.mx/f6nfwZmY",
    "saily-global-esim": "https://saily.tpk.mx/wCWm77Yn",
    "gocity-sightseeing-pass": "https://gocity.tpk.mx/cF2d4pCF",
    "klook-eu-rail-pass": "https://klook.tpk.mx/Z2fj6Tcf",
    "klook-tw-highspeed-rail": "https://klook.tpk.mx/Ypuih1m3",
    "autoeurope-car-rental": "https://autoeurope.tpk.mx/Z8p6KGKd",
    "aviasales-intl-flights": "https://aviasales.tpk.mx/PHlQvgwN",
    "gettransfer-charter": "https://gettransfer.tpk.mx/q8fcCbxj",
    "radical-storage-luggage": "https://radicalstorage.tpk.mx/5nEnJrU1",
    "wegottrip-audio-tours": "https://wegotrip.tpk.mx/5j9V186k",
}

CATEGORIES_ORDER = [
    ("outbound", "港澳及出境游（eSIM · 机场快线 · 八达通 · 国际租车）", "覆盖香港机场快线、八达通、Klook/KKday 门票、全球流量 eSIM 与国际租车，配合港卡 4%–10% 网购回赠或内地信用卡境外返现折上折。"),
    ("hotels", "酒店住宿与度假门票", "支持携程、飞猪、同程、美团酒店红包及港澳珠三角热门度假区门票比价，领券后实测核对含税总价与免费取消条款。"),
    ("flights", "机票、高铁火车与接送机", "涵盖国际特价机票、国内机票火车票抢票、站点巴士及延误索赔服务，购票前可搭配航司卡或旅行延误险信用卡支付。"),
    ("food", "餐饮外卖、咖啡茶饮与生鲜团购", "每日可领美团、饿了么、京东外卖补贴及连锁咖啡茶饮神券，收银台叠加银行微信立减金或云闪付满减。"),
    ("rides", "网约车打车、代驾与顺风车", "汇总滴滴出行、T3 出行、花小猪一口价、同程打车及代驾立减券包，通勤与往返机场车站前先领券再比价。"),
    ("life", "电商大促补贴、特惠电影票与生活寄件", "包含京东超级补贴、拼多多领券中心、美团买药、屈臣氏闪购、特价电影票、影音会员直充及 5 元起寄快递。"),
]

SCENE_RULES = [
    (re.compile(r"aliyun-tencent-cloud-server-ai-agent", re.I), [
        "aliyun-cloud-deals", "aliyun-openclaw-agent", "tencent-lighthouse-cn",
        "tencent-intl-lighthouse", "aliyun-bailian-aigc", "tencent-cloudbase-ai",
    ]),
    (re.compile(r"worldfirst-cross-border-multi-currency", re.I), [
        "worldfirst-developer-account", "worldfirst-ecommerce-account", "worldfirst-hk-overseas-account",
        "tencent-intl-lighthouse", "aliyun-ai-website", "ctrip-forex-exchange",
    ]),
    (re.compile(r"cross-border-payment-connect|swift|icbc-singapore|hk-bank-account-maintenance|hk-fps", re.I), [
        "worldfirst-developer-account", "worldfirst-hk-overseas-account", "worldfirst-ecommerce-account",
        "ctrip-forex-exchange", "tencent-intl-lighthouse", "airalo-hong-kong-esim",
    ]),
    (re.compile(r"subscription-auto-renewal|tools-literacy", re.I), [
        "aliyun-openclaw-agent", "tencent-intl-lighthouse", "aliyun-bailian-aigc",
        "worldfirst-developer-account", "aliyun-cloud-deals", "member-cards",
    ]),
    (re.compile(r"hk-mainland-outbound-pc-flight-rail-car", re.I), [
        "ctrip-international-flight", "klook-eu-rail-pass", "autoeurope-car-rental",
        "ctrip-japan-hotel", "ctrip-cruise", "aviasales-intl-flights",
    ]),
    (re.compile(r"pc-jd-3c-appliances-subsidy", re.I), [
        "jd-mall-subsidy", "jd-miaosha", "pdd-coupon-center",
        "fliggy-88vip-hotel", "parcel-shipping", "member-cards",
    ]),
    (re.compile(r"macau|澳门|澳門", re.I), [
        "ctrip-macau-hotel", "klook-macau-tickets", "tongcheng-outbound-hotel",
        "klook-outbound-deals", "airalo-global-esim", "ctrip-forex-exchange",
    ]),
    (re.compile(r"japan|日本|suica|icoca|西瓜卡", re.I), [
        "ctrip-japan-hotel", "klook-japan-jr-pass", "ctrip-international-flight",
        "airalo-global-esim", "radical-storage-luggage", "yesim-global-esim",
    ]),
    (re.compile(r"europe|schengen|欧洲|申根|global-blue", re.I), [
        "klook-eu-rail-pass", "autoeurope-car-rental", "tiqets-museum-passes",
        "wegottrip-audio-tours", "airalo-global-esim", "airhelp-flight-claim",
    ]),
    (re.compile(r"korea|韩国|首尔|济州", re.I), [
        "ctrip-korea-hotel", "ctrip-international-flight", "klook-outbound-deals",
        "airalo-global-esim", "ctrip-cruise", "saily-global-esim",
    ]),
    (re.compile(r"singapore|malaysia|新加坡|马来西亚|樟宜", re.I), [
        "ctrip-singapore-hotel", "tongcheng-global-hotel-early", "gocity-sightseeing-pass",
        "klook-outbound-deals", "airalo-global-esim", "ctrip-international-flight",
    ]),
    (re.compile(r"hk-airport|guangzhou-shenzhen-to-hk|香港国际机场|香港機場|离境税|離境稅", re.I), [
        "klook-hk-airport-express", "ctrip-international-flight", "ctrip-airport-transfer",
        "ctrip-hk-hotel", "airalo-hong-kong-esim", "klook-hk-octopus",
    ]),
    (re.compile(r"flight-delay|airport-lounge|航班延误|贵宾厅|龙腾", re.I), [
        "ctrip-international-flight", "aviasales-intl-flights", "airhelp-flight-claim",
        "ctrip-airport-transfer", "meituan-flight", "fliggy-miles-hotel",
    ]),
    (re.compile(r"car-rental|租车|预授权|押金", re.I), [
        "autoeurope-car-rental", "qeeq-global-car", "economybookings-car",
        "localrent-car-rental", "ctrip-car-rental", "fliggy-hotel-pass",
    ]),
    (re.compile(r"trip-com|agoda|订房|訂房|annual-fee-waiver", re.I), [
        "ctrip-hk-hotel", "ctrip-japan-hotel", "fliggy-88vip-hotel",
        "fliggy-hotel-pass", "tongcheng-global-hotel-early", "ctrip-international-flight",
    ]),
    (re.compile(r"boc-go-card|北上|12306", re.I), [
        "ctrip-train", "meituan-delivery", "didi-ride",
        "meituan-tuangou", "ctrip-guangzhou-hotel", "klook-hk-octopus",
    ]),
    (re.compile(r"apple-store|iphone|macbook|jd-presale|京东|拼多多|pdd|black-friday|海淘", re.I), [
        "jd-mall-subsidy", "jd-miaosha", "pdd-coupon-center",
        "meituan-shangou", "parcel-shipping", "jd-delivery",
    ]),
    (re.compile(r"hk-travel-payment|八达通|赴港", re.I), [
        "klook-hk-octopus", "klook-hk-airport-express", "ctrip-hk-hotel",
        "ctrip-hk-disneyland", "ctrip-hk-ocean-park", "airalo-hong-kong-esim",
    ]),
    (re.compile(r"chill-card|motion|hsbc-red|bea-goal|aeon|hangseng|hk-unionpay|hk-multicurrency|boc-dual|hk-card-rebate|hk-cards|香港信用卡|港卡|扣賬卡|扣账卡", re.I), [
        "ctrip-hk-hotel", "klook-hk-airport-express", "klook-hk-octopus",
        "airalo-hong-kong-esim", "klook-outbound-deals", "ctrip-hk-disneyland",
    ]),
    (re.compile(r"dcc|fx-rates|overseas-credit-card|overseas-atm|prevent-card-block|card-networks-fx|swift|cross-border|icbc-singapore|外汇|外币|境外", re.I), [
        "ctrip-forex-exchange", "ctrip-global-hotel", "airalo-global-esim",
        "klook-outbound-deals", "kiwi-intl-flights", "qeeq-global-car",
    ]),
    (re.compile(r"wechat-lijianjin|alipay-100x|major-banks|risk-control|payment-limit|popular-cobranded|unionpay-62|gift-cards", re.I), [
        "meituan-delivery", "jd-mall-subsidy", "pdd-coupon-center",
        "eleme-delivery", "jd-delivery", "didi-ride",
    ]),
    (re.compile(r"subscription|member|流媒体|订阅", re.I), [
        "member-cards", "movie-tickets", "jd-mall-subsidy",
        "meituan-drinks-cafe", "meituan-delivery", "airalo-global-esim",
    ]),
]

DEFAULT_DOMESTIC = [
    "meituan-delivery", "jd-mall-subsidy", "didi-ride",
    "fliggy-hotel", "pdd-coupon-center", "meituan-tuangou",
]

COOKIE_HTML = (
    '  <div class="cookie-bar" id="cookieBar" role="region" aria-label="Cookie 与隐私提示">\n'
    '    <div style="flex:1;min-width:260px;">\n'
    '      本站使用必要本地存储以记住您的浏览偏好；站内部分商户领券入口含官方联盟推广合作（采用隔离跳转，不增加您任何额外支付成本）。详见 <a href="/privacy" style="color:#5eead4;text-decoration:underline;">《隐私政策》</a> 与 <a href="/disclaimer" style="color:#5eead4;text-decoration:underline;">《免责声明》</a>。\n'
    '    </div>\n'
    '    <div class="cookie-actions">\n'
    '      <button type="button" class="cookie-necessary" id="cookieNecessaryBtn">仅必要功能</button>\n'
    '      <button type="button" class="cookie-accept" id="cookieAcceptBtn">知悉并继续</button>\n'
    '    </div>\n'
    '  </div>'
)


def load_offers():
    catalog = json.loads(BANK_OFFERS_JSON.read_text(encoding="utf-8"))
    jtk_links = json.loads(ROOT_JTK_JSON.read_text(encoding="utf-8"))
    offers = []
    routes = {}
    for raw in catalog["offers"]:
        oid = raw["offer_id"]
        provider = raw.get("active_provider")
        if not provider:
            continue
        if provider == "jutuike":
            url = jtk_links[oid]
        elif provider == "travelpayouts":
            url = TP_MAIN_LINKS[oid]
        elif provider == "ctrip":
            url = raw["ctrip_rate_and_url"]["url"]
        elif provider == "yunzhan":
            url = raw["yunzhan_rate_and_url"]["url"]
        elif provider == "aliyun":
            url = raw["aliyun_rate_and_url"]["url"]
        elif provider == "tencent":
            url = raw["tencent_rate_and_url"]["url"]
        elif provider == "worldfirst":
            url = raw["worldfirst_rate_and_url"]["url"]
        else:
            raise ValueError(f"Unknown provider {provider} for {oid}")

        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError(f"Invalid HTTPS destination for {oid}: {url}")
        if parsed.hostname in {"ot.jfshou.cn", "www.qipiao.net", "qipiao.net", "bank.vooqqqm.com", "www.vooqqqm.com"}:
            raise ValueError(f"Disallowed destination host for {oid}: {url}")

        item = {
            "offer_id": oid,
            "category": raw["category"],
            "region_scope": raw["region_scope"],
            "title": raw["title"],
            "discount": raw["discount"],
            "audience": raw["audience"],
            "summary": raw["coupon_rule_summary"],
            "stacking": raw["stacking"],
            "action": raw.get("action") or "领券",
            "checked": "2026-12-26",
            "provider": provider,
            "keywords": raw.get("match_keywords") or [],
            "url": url,
        }
        offers.append(item)
        routes[oid] = url

    if len(offers) != 93 or len(routes) != 93:
        raise AssertionError(f"Expected 93 offers, got {len(offers)}")
    return offers, routes


def write_cps_routes_js(routes):
    lines = [
        '// Auto-generated by scripts/build_root_cps.py — Channel: yangmaozhushou (93 verified offers)',
        f'export const CHANNEL = "{CHANNEL}";',
        'export const CPS_ROUTES = {',
    ]
    for slug, url in routes.items():
        lines.append(f'  "{slug}": "{url}",')
    lines.append('};')
    lines.append('')
    (ROOT / "functions/cps-routes.js").write_text("\n".join(lines), encoding="utf-8")


def pick_offers(slug_and_text, by_id, count=6):
    chosen = []
    for pattern, oids in SCENE_RULES:
        if pattern.search(slug_and_text):
            for oid in oids:
                if oid in by_id and oid not in chosen:
                    chosen.append(oid)
                    if len(chosen) >= count:
                        return [by_id[x] for x in chosen]
    # Secondary keyword match
    lowered = slug_and_text.lower()
    for oid, offer in by_id.items():
        if oid in chosen:
            continue
        if any(kw.lower() in lowered for kw in offer["keywords"]):
            chosen.append(oid)
            if len(chosen) >= count:
                return [by_id[x] for x in chosen]
    for oid in DEFAULT_DOMESTIC:
        if oid not in chosen:
            chosen.append(oid)
            if len(chosen) >= count:
                break
    return [by_id[x] for x in chosen[:count]]


def render_inline_cps_box(matched, heading="配套优惠券与官方预订入口（先领券再刷卡享双重省钱）", cols3=False):
    grid_cls = "root-cps-grid cols-3" if cols3 else "root-cps-grid"
    cards = []
    for item in matched:
        oid = escape(item["offer_id"])
        title = escape(item["title"])
        disc = escape(item["discount"])
        tip = escape(item["stacking"])
        act = escape(item["action"])
        cards.append(
            f'          <a class="root-cps-item" href="/go/{oid}" target="_blank" {REL}>'
            f'<span class="root-cps-meta">'
            f'<span class="root-cps-name-row"><span class="root-cps-name">{title}</span><span class="root-cps-disc">{disc}</span></span>'
            f'<span class="root-cps-tip">{tip}</span>'
            f'</span>'
            f'<span class="root-cps-go">{act} ↗</span></a>'
        )
    return (
        '        <aside class="root-cps-box" id="sec-coupons" data-nosnippet aria-label="配套优惠券与预订入口">\n'
        '          <div class="root-cps-head">\n'
        '            <div class="root-cps-title-wrap">\n'
        '              <span class="root-cps-badge">叠加领券</span>\n'
        f'              <h3>{escape(heading)}</h3>\n'
        '            </div>\n'
        '            <a class="root-cps-all" href="/coupons">查看全部 93 项领券入口 →</a>\n'
        '          </div>\n'
        f'          <div class="{grid_cls}">\n'
        + "\n".join(cards) + "\n"
        '          </div>\n'
        '          <p class="root-cps-note">提示：先领取上方平台优惠券或红包，结账收银台再选高回赠信用卡、微信立减金或云闪付支付（含推广合作链接，不增加任何额外支付成本，具体抵扣以商户结算页为准）。</p>\n'
        '        </aside>'
    )


def render_sidebar_cps(matched):
    top3 = matched[:3]
    links = "\n".join(
        f'            <a class="root-side-cps-link" href="/go/{escape(it["offer_id"])}" target="_blank" {REL}>'
        f'<span>{escape(it["title"])}</span><span>{escape(it["action"])} ↗</span></a>'
        for it in top3
    )
    return (
        '        <div class="sidebar-card root-side-cps" data-nosnippet>\n'
        '          <h3>本页配套领券捷径</h3>\n'
        '          <div class="root-side-cps-list">\n'
        f'{links}\n'
        '          </div>\n'
        '          <a class="panel-btn" href="/coupons">全部 93 项领券比价中心 →</a>\n'
        '        </div>'
    )


def render_hub_section(matched, title, subtitle):
    box = render_inline_cps_box(matched, heading=title, cols3=True)
    return (
        '    <section class="section root-hub-cps" style="padding-top:8px;" data-nosnippet aria-label="热门领券与出行预订入口">\n'
        '      <div class="section-head">\n'
        '        <div>\n'
        f'          <h2>{escape(title)}</h2>\n'
        f'          <p>{escape(subtitle)}</p>\n'
        '        </div>\n'
        '        <a href="/coupons">进入 93 项领券中心 →</a>\n'
        '      </div>\n'
        f'{box}\n'
        '    </section>'
    )


def patch_common_chrome(html, active_coupons=False):
    # 1. Bump CSS & JS cache-busting query string
    html = re.sub(r'/assets/root-style\.css(?:\?v=[^"]*)?', f'/assets/root-style.css?v={ASSET_VER}', html)
    html = re.sub(r'/assets/root-app\.js(?:\?v=[^"]*)?', f'/assets/root-app.js?v={ASSET_VER}', html)

    # 2. Clean prior injected CPS blocks so reruns are 100% idempotent
    html = re.sub(r'\s*<a class="nav-link nav-coupon(?:\s+active)?" href="/coupons">[^<]*</a>', '', html)
    html = re.sub(r'\s*<li><a href="/coupons">(?:64|81|93) 项出行外卖领券中心</a></li>', '', html)
    html = re.sub(r'\s*<aside class="root-cps-box"[^>]*>.*?</aside>', '', html, flags=re.S)
    html = re.sub(r'\s*<div class="sidebar-card root-side-cps"[^>]*>.*?</div>\s*</div>', '', html, flags=re.S)
    # Careful cleanup for root-side-cps
    html = re.sub(
        r'\s*<div class="sidebar-card root-side-cps" data-nosnippet>\s*<h3>本页配套领券捷径</h3>\s*<div class="root-side-cps-list">.*?</div>\s*<a class="panel-btn" href="/coupons">[^<]*</a>\s*</div>',
        '',
        html,
        flags=re.S,
    )
    html = re.sub(r'\s*<section class="section root-hub-cps"[^>]*>.*?</section>', '', html, flags=re.S)

    # 3. Add /coupons link inside #mainNav right before nav-cta
    coupon_cls = "nav-link nav-coupon active" if active_coupons else "nav-link nav-coupon"
    html = html.replace(
        '<a class="nav-cta" href="https://bank.vooqqqm.com/">',
        f'<a class="{coupon_cls}" href="/coupons">领券中心</a>\n        <a class="nav-cta" href="https://bank.vooqqqm.com/">',
    )

    # 4. Add /coupons to footer quick links & update Privacy link label
    html = html.replace(
        '隐私政策（含广告 Cookie 说明）',
        '隐私政策与推广披露',
    )
    html = html.replace(
        '<li><a href="/tools/hk-card-rebate-calculator">',
        '<li><a href="/coupons">93 项出行外卖领券中心</a></li>\n            <li><a href="/tools/hk-card-rebate-calculator">',
    )

    # 5. Update Cookie bar text (remove obsolete AdSense reference)
    html = re.sub(
        r'\s*<div class="cookie-bar" id="cookieBar".*?</div>\s*</div>\s*(?=<script)',
        "\n" + COOKIE_HTML + "\n  ",
        html,
        flags=re.S,
    )
    return html


def update_compliance_pages():
    # Update disclaimer.html with transparent affiliate disclosure
    disc_path = PUBLIC / "disclaimer.html"
    disc = disc_path.read_text(encoding="utf-8")
    disc = re.sub(r"<h2>四、官方联盟推广合作与独立评测披露</h2>.*", "</article>\n    </div>\n  </div>" + disc.split("</article>\n    </div>\n  </div>")[1], disc, flags=re.S) if "<h2>四、官方联盟推广合作与独立评测披露</h2>" in disc else disc
    disc = disc.replace("最近更新日期：2026-12-16", "最近更新日期：2026-12-26")
    disclosure_sec = (
        '        <h2>四、官方联盟推广合作与独立评测披露</h2>\n'
        '        <p>为支撑网站的服务器开销与持续免费提供纯前端计算工具、深度规则核验内容，本站部分页面及 <a href="/coupons">领券中心（/coupons）</a> 挂载有经人工核验的第三方电商、出行、酒店 OTA 及全球流量卡优惠入口（采用 <code>/go/*</code> 隔离跳转并严格标注 <code>rel="sponsored nofollow"</code>）。当读者通过上述合作链接领取优惠券并完成有效订单时，合作平台可能会向本站结算少量推广佣金，<strong>但绝不会提高您的商品单价或影响您享受平台原有的红包、满减与银行卡返现权益</strong>。本站所有信用卡测评与支付限额指南均保持独立客观，不接受任何付费篡改费率或回赠上限测算结论。</p>\n'
    )
    disc = disc.replace("\n      </article>", "\n" + disclosure_sec + "\n      </article>", 1)
    disc = patch_common_chrome(disc)
    disc_path.write_text(disc, encoding="utf-8")

    # Update privacy.html to remove obsolete AdSense claim and disclose affiliate redirect & local storage accurately
    priv_path = PUBLIC / "privacy.html"
    priv = priv_path.read_text(encoding="utf-8")
    priv = priv.replace(
        "隐私政策：访问日志、Cookie 管理与 Google AdSense 广告披露｜羊毛助手指南站",
        "隐私政策：访问日志、本地存储与联盟合作链接说明｜羊毛助手指南站",
    )
    priv = priv.replace(
        "阅读羊毛助手指南站（vooqqqm.com）隐私政策，了解浏览日志、本地计算器隐私保护、Google AdSense 第三方广告 Cookie 机制及个性化广告退订方式。",
        "阅读羊毛助手指南站（vooqqqm.com）隐私政策，了解浏览日志、本地计算器零上传隐私保护、第一方匿名统计及外部合作商户跳转边界。",
    )
    priv = priv.replace("最近更新日期：2026-12-16", "最近更新日期：2026-12-26")
    priv = re.sub(
        r"<h2>二、Google AdSense 广告服务与第三方 Cookie 说明</h2>.*?<h2>三、Cookie 偏好管理与外部链接边界</h2>",
        (
            "<h2>二、本地存储、匿名访问统计与联盟推广跳转说明</h2>\n"
            "        <p>本站未接入任何弹窗广告或个性化重定向广告网络，仅在以下最小必要范围内使用浏览器本地存储与外部合作跳转：</p>\n"
            "        <ul>\n"
            "          <li><strong>本地偏好存储（localStorage）</strong>：仅用于在您的设备本地记住底栏隐私提示的确认状态，不包含任何跨站追踪标识符。</li>\n"
            "          <li><strong>第一方轻量匿名访问统计</strong>：本站使用自托管于同主域下的轻量统计脚本（<code>yunmai.vooqqqm.com</code>）统计页面整体浏览量与来源引荐域名，不采集个人身份信息，亦不向第三方出售数据。</li>\n"
            "          <li><strong>官方联盟合作领券跳转（<code>/go/*</code>）</strong>：当您主动点击本站标注为“叠加领券 / 领券中心”的合作优惠入口时，浏览器将通过 HTTP 302 跳转至对应目标商户（如美团、京东、携程、飞猪、滴滴、Klook、Airalo 等官方页面）。跳转后目标商户可能会依据其自身隐私政策使用归因参数或 Cookie 以确认优惠券发放及订单结算，该过程不会向本站回传您的姓名、手机号或支付账户信息。</li>\n"
            "        </ul>\n"
            "        <h2>三、Cookie 偏好管理与外部链接边界</h2>"
        ),
        priv,
        flags=re.S,
    )
    priv = patch_common_chrome(priv)
    priv_path.write_text(priv, encoding="utf-8")


def build_coupons_page(offers):
    by_cat = {cat: [] for cat, _, _ in CATEGORIES_ORDER}
    for offer in offers:
        by_cat[offer["category"]].append(offer)

    tabs_html = [f'<button type="button" class="coupon-tab active" data-coupon-tab="all">全部优惠 ({len(offers)})</button>']
    for cat, label, _ in CATEGORIES_ORDER:
        short_label = label.split("（")[0]
        tabs_html.append(
            f'<button type="button" class="coupon-tab" data-coupon-tab="{cat}">{escape(short_label)} ({len(by_cat[cat])})</button>'
        )

    sections_html = []
    for cat, label, desc in CATEGORIES_ORDER:
        cards = []
        for it in by_cat[cat]:
            is_out = it["region_scope"] != "domestic"
            region_label = "香港/港澳适用" if it["region_scope"] == "hong-kong" else ("全球/出境适用" if is_out else "内地通用")
            region_cls = "coupon-region-pill outbound" if is_out else "coupon-region-pill"
            search_blob = " ".join([it["title"], it["discount"], it["audience"], it["summary"], it["stacking"], " ".join(it["keywords"])])
            cards.append(
                f'          <article class="coupon-offer-card" data-coupon-card="1" data-cat="{escape(cat)}" data-search="{escape(search_blob)}">\n'
                f'            <div>\n'
                f'              <div class="coupon-offer-top">\n'
                f'                <h3>{escape(it["title"])}</h3>\n'
                f'                <span class="{region_cls}">{region_label}</span>\n'
                f'              </div>\n'
                f'              <span class="coupon-offer-disc">{escape(it["discount"])}</span>\n'
                f'              <p class="coupon-offer-desc">{escape(it["summary"])}</p>\n'
                f'              <p class="coupon-offer-stack"><strong>刷卡叠加建议：</strong>{escape(it["stacking"])}</p>\n'
                f'            </div>\n'
                f'            <div class="coupon-offer-foot">\n'
                f'              <span class="coupon-offer-check">适用：{escape(it["audience"])}</span>\n'
                f'              <a class="coupon-offer-btn" href="/go/{escape(it["offer_id"])}" target="_blank" {REL}>立即{escape(it["action"])} ↗</a>\n'
                f'            </div>\n'
                f'          </article>'
            )
        sections_html.append(
            f'      <section class="coupon-cat-block" id="cat-{cat}" data-coupon-section="{cat}">\n'
            f'        <div class="section-head">\n'
            f'          <div>\n'
            f'            <h2>{escape(label)}</h2>\n'
            f'            <p>{escape(desc)}</p>\n'
            f'          </div>\n'
            f'        </div>\n'
            f'        <div class="coupon-card-grid">\n'
            + "\n".join(cards) + "\n"
            f'        </div>\n'
            f'      </section>'
        )

    ld_graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": "出境游、云服务器AI算力、跨境收款与外卖打车领券中心（93项官方合作入口）｜羊毛助手指南站",
                "url": "https://www.vooqqqm.com/coupons",
                "description": "汇总 93 项经人工核验的阿里云/腾讯云服务器与 OpenClaw AI 算力特惠、腾讯云国际站香港免备案主机、万里汇多币种跨境收款开户、国际机酒租车及外卖打车电脑数码补贴入口。",
                "inLanguage": "zh-CN",
                "isPartOf": {"@type": "WebSite", "name": "羊毛助手指南站", "url": "https://www.vooqqqm.com/"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "首页", "item": "https://www.vooqqqm.com/"},
                    {"@type": "ListItem", "position": 2, "name": "领券比价中心", "item": "https://www.vooqqqm.com/coupons"},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "平台优惠券/红包能和香港信用卡回赠或微信立减金同时叠加吗？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "可以。平台红包属于商户侧订单直减，而香港信用卡网购回赠（如 HSBC Red 4%、信银 Motion 6%、中银 Chill Card 5%-10%）或内地银行微信立减金、云闪付满减属于支付通道侧结算优惠，先领平台券再用对应卡付款即可按折后实付金额叠加返现。",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "通过本站领券入口下单会比我自己打开 App 更贵吗？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "不会。所有入口均直跳品牌官方活动页或小程序领券会场，不仅不会加价，部分专属渠道券包反而比普通搜索进店多一层补贴；建议领券后与常规页面对比应付总价择优下单。",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "预订港澳或海外酒店、eSIM 时选什么币种最划算？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "若刷香港本地信用卡（如 HSBC Red / Motion）在香港站 OTA 预订，建议选港币（HKD）结算避免 1.95% 外币手续费并稳拿本地网购回赠；若刷内地免货币转换费的全币种卡或香港 0% 外币费银联/多币种扣账卡，则选择酒店当地原币种结算避免 DCC 汇损。",
                        },
                    },
                ],
            },
        ],
    }

    page_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>出境游、云服务器AI算力、跨境收款与外卖打车领券中心（93项官方合作入口）｜羊毛助手指南站</title>
  <meta name="description" content="汇总 93 项经人工核验的阿里云/腾讯云服务器与 OpenClaw AI 算力特惠、腾讯云国际站香港免备案主机、万里汇多币种跨境收款开户、国际机酒租车及外卖打车电脑数码补贴入口。">
  <meta name="keywords" content="香港旅游优惠券,出境游eSIM优惠,机场快线优惠,八达通优惠,酒店领券叠加信用卡,外卖打车红包,羊毛助手">
  <meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
  <meta name="msvalidate.01" content="C09F13C155CD1821058CACBCDCA96FDE">
  <meta name="baidu-site-verification" content="codeva-kqUywIIgbA">
  <meta name="bytedance-verification-code" content="Bq5Hrskc45uNG2MJx6BP">
  <meta name="sogou_site_verification" content="qZrEeAMFD5">
  <meta name="yandex-verification" content="935616f118358990">
  <link rel="alternate" hreflang="zh-CN" href="https://www.vooqqqm.com/coupons">
  <link rel="alternate" hreflang="zh-HK" href="https://www.vooqqqm.com/coupons">
  <link rel="alternate" hreflang="zh-Hant" href="https://www.vooqqqm.com/coupons">
  <link rel="alternate" hreflang="x-default" href="https://www.vooqqqm.com/coupons">
  <link rel="canonical" href="https://www.vooqqqm.com/coupons">
  <meta property="og:locale" content="zh_CN">
  <meta property="og:type" content="website">
  <meta property="og:title" content="出境游、云服务器AI算力、跨境收款与外卖打车领券中心（93项官方合作入口）｜羊毛助手指南站">
  <meta property="og:description" content="汇总 93 项经人工核验的阿里云/腾讯云服务器与 OpenClaw AI 算力特惠、腾讯云国际站香港免备案主机、万里汇多币种跨境收款开户、国际机酒租车及外卖打车电脑数码补贴入口。">
  <meta property="og:url" content="https://www.vooqqqm.com/coupons">
  <meta property="og:site_name" content="羊毛助手指南站">
  <meta property="og:image" content="https://www.vooqqqm.com/assets/logo-lijianjin.png">
  <link rel="icon" type="image/png" href="/assets/logo-lijianjin.png">
  <link rel="stylesheet" href="/assets/root-style.css?v={ASSET_VER}">
  <script type="application/ld+json">{json.dumps(ld_graph, ensure_ascii=False)}</script>
  <script defer src="https://yunmai.vooqqqm.com/s.js"></script>
</head>
<body>
  <div class="top-notice">
    <div class="container top-notice-inner">
      <span>羊毛助手指南站 · 先领平台红包与预订神券，再刷高回赠信用卡或微信立减金享双重省钱（官方合作直达，零加价）</span>
    </div>
  </div>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">
        <img src="/assets/logo-lijianjin.png" alt="羊毛助手指南站" width="40" height="40">
        <span class="brand-text">
          <strong>羊毛助手指南站</strong>
          <small>香港及內地信用卡回贈 · 支付限額設置 · 跨境退稅與計算工具</small>
        </span>
      </a>
      <button type="button" class="mobile-toggle" id="mobileNavToggle" aria-expanded="false" aria-controls="mainNav">菜单</button>
      <nav class="main-nav" id="mainNav" aria-label="主导航">
        <a class="nav-link" href="/">首页</a>
        <a class="nav-link" href="/categories/hk-cards">香港卡回贈</a>
        <a class="nav-link" href="/categories/cards">信用卡与限额</a>
        <a class="nav-link" href="/categories/cross-border">港澳跨境</a>
        <a class="nav-link" href="/categories/travel">旅行退税</a>
        <a class="nav-link" href="/tools/">计算工具</a>
        <a class="nav-link" href="/guides/">全部指南</a>
        <a class="nav-link nav-coupon active" href="/coupons">领券中心</a>
        <a class="nav-cta" href="https://bank.vooqqqm.com/">实时活动库 ↗</a>
      </nav>
    </div>
  </header>

  <div class="container">
    <nav class="breadcrumb" aria-label="面包屑导航"><a href="/">首页</a> / <span>领券比价中心（93 项）</span></nav>

    <section class="section" style="padding-top:10px;padding-bottom:12px;">
      <div class="article-main" style="padding:26px 28px;">
        <span class="card-tag hk">官方合作直达 · PC大屏与手机双端核验</span>
        <h1 style="margin:6px 0 12px;">出境游、云服务器AI算力、跨境收款与日常领券比价中心</h1>
        <p style="margin-bottom:14px;">很多读者算清了信用卡的 4%～10% 签账回赠，却漏掉了<strong>下单前先领一层商户平台券</strong>。本站集中整理 <strong>93 项</strong>覆盖开发者与跨境办公（阿里云/腾讯云 68–99 元新客服务器、OpenClaw AI 智能体主机、腾讯云国际站 $1.68/月香港免备案主机、万里汇多币种收款免费开户）、港澳及全球自由行（国际机票、日韩新马泰酒店、欧铁通票、英欧租车、豪华邮轮、eSIM）及内地电脑数码外卖打车补贴的官方合作入口。</p>
        <div class="table-wrap" style="margin:14px 0 8px;">
          <table class="guide-table">
            <thead>
              <tr>
                <th>消费场景</th>
                <th>第一步：先领平台优惠入口</th>
                <th>第二步：收银台最优支付卡 / 立减搭配</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>赴港交通、门票与全球 eSIM</strong></td>
                <td>先领 Klook 机场快线/八达通、Airalo / Yesim / Saily eSIM 折扣</td>
                <td>刷 <a href="/guides/hsbc-red-card-apple-pay-rewardcash-guide">HSBC Red（首万 4% 网购）</a>、<a href="/guides/boc-chill-card-cashback-guide">中银 Chill Card（5%–10%）</a> 或免转费全币卡选原币种结算</td>
              </tr>
              <tr>
                <td><strong>港澳及海外度假酒店、国际租车</strong></td>
                <td>对比携程港澳/海外酒店大额券、同程国际酒店红包及 QEEQ 租车券</td>
                <td>入住酒店/取车押金刷带额度的实体信用卡做预授权；付款前用 <a href="/tools/fx-dcc-calculator">DCC 汇损计算器</a> 避开动态货币转换加点</td>
              </tr>
              <tr>
                <td><strong>内地餐饮外卖、网约车与电商大促</strong></td>
                <td>每日先领美团/京东/饿了么外卖红包、滴滴/T3 打车券、京东/拼多多补贴</td>
                <td>收银台勾选银行 <a href="/guides/wechat-lijianjin-stacking-and-refund-guide">微信立减金</a>、<a href="/guides/alipay-100x-discount-mybank-welfare-gold-guide">支付宝百次立减</a> 或港人北上 <a href="/guides/boc-go-card-mainland-travel-guide">中银 Go 卡（高达 5%）</a></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="coupon-filter-bar" role="region" aria-label="优惠分类与搜索筛选">
        <div class="coupon-tabs">
          {" ".join(tabs_html)}
        </div>
        <input type="search" class="coupon-search-input" id="couponSearchInput" placeholder="搜关键词：香港、八达通、eSIM、澳门、外卖、打车、京东…" aria-label="搜索优惠券">
      </div>
      <p id="couponFilterHint" style="margin:0 0 14px;font-size:13.5px;color:var(--primary-dark);font-weight:700;"></p>

      <div data-nosnippet>
{chr(10).join(sections_html)}
      </div>

      <article class="article-main" style="margin-top:16px;padding:24px 28px;">
        <section class="faq-box" id="sec-faq" style="margin-top:0;padding-top:0;border-top:none;">
          <h2 style="margin-top:0;">领券与信用卡叠加常见问题（FAQ）</h2>
          <div class="faq-item">
            <strong>Q：平台优惠券/红包能和香港信用卡回赠或微信立减金同时叠加吗？</strong>
            <p>A：可以。平台红包属于商户侧订单直减，而香港信用卡网购回赠（如 HSBC Red 4%、信银 Motion 6%、中银 Chill Card 5%-10%）或内地银行微信立减金、云闪付满减属于支付通道侧结算优惠，先领平台券再用对应卡付款即可按折后实付金额叠加返现。</p>
          </div>
          <div class="faq-item">
            <strong>Q：通过本站领券入口下单会比我自己打开 App 更贵吗？</strong>
            <p>A：不会。所有入口均直跳品牌官方活动页或小程序领券会场，不仅不会加价，部分专属渠道券包反而比普通搜索进店多一层补贴；建议领券后与常规页面对比应付总价择优下单。</p>
          </div>
          <div class="faq-item">
            <strong>Q：预订港澳或海外酒店、eSIM 时选什么币种最划算？</strong>
            <p>A：若刷香港本地信用卡（如 HSBC Red / Motion）在香港站 OTA 预订，建议选港币（HKD）结算避免 1.95% 外币手续费并稳拿本地网购回赠；若刷内地免货币转换费的全币种卡或香港 0% 外币费银联/多币种扣账卡，则选择酒店当地原币种结算避免 DCC 汇损。</p>
          </div>
        </section>
        <div class="notice-disclaimer">
          <strong>合作披露与使用提示：</strong>本页收录的 93 项跳转链接均采用 <code>rel="sponsored nofollow"</code> 规范标记，部分商户在您领券成交后可能向本站提供推广佣金支持（不增加您任何支付成本）。具体红包面额、适用城市、房型库存及退改条款均以目标平台结算页实时展示为准。详见 <a href="/disclaimer">《免责声明》</a>。
        </div>
      </article>
    </section>
  </div>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <h4>羊毛助手指南站 (vooqqqm.com)</h4>
          <p style="color:#94a3b8;line-height:1.7;margin:0 0 12px;">本站为「羊毛助手」原创图文指南与纯前端计算工具站，提供香港及内地信用卡回赠测评、快捷支付限额风控排障、港澳跨境支付及离境退税实操科普，专注于规则解析与实用工具服务。</p>
          <p style="color:#64748b;font-size:12.5px;margin:0;">联系邮箱：<a href="mailto:Johnny.mashuya@outlook.com" style="color:#cbd5e1;">Johnny.mashuya@outlook.com</a></p>
        </div>
        <div>
          <h4>五大核心栏目</h4>
          <ul>
            <li><a href="/categories/hk-cards">香港信用卡與回贈攻略</a></li>
            <li><a href="/categories/cards">信用卡与支付限额设置</a></li>
            <li><a href="/categories/cross-border">港澳与跨境支付科普</a></li>
            <li><a href="/categories/travel">出境旅行与机场退税</a></li>
            <li><a href="/categories/tools-literacy">消费规划与防坑知识</a></li>
            <li><a href="/tools/">5 款在线储蓄与回赠计算器</a></li>
          </ul>
        </div>
        <div>
          <h4>合规与网站信息</h4>
          <ul>
            <li><a href="/about">关于我们</a></li>
            <li><a href="/editorial-policy">编辑与核验规范</a></li>
            <li><a href="/privacy">隐私政策与推广披露</a></li>
            <li><a href="/disclaimer">免责声明</a></li>
            <li><a href="/terms">使用条款</a></li>
            <li><a href="/contact">联系方式</a></li>
            <li><a href="#" id="openCookieSettings">Cookie 偏好设置</a></li>
          </ul>
        </div>
        <div>
          <h4>热门工具与站内入口</h4>
          <ul>
            <li><a href="/coupons">93 项出行外卖领券中心</a></li>
            <li><a href="/tools/hk-card-rebate-calculator">香港信用卡回贈計算器</a></li>
            <li><a href="/tools/payment-limit-checker">銀行支付限額速查器</a></li>
            <li><a href="/tools/compound-calculator">定投複利計算器</a></li>
            <li><a href="/tools/simple-interest-calculator">銀行存款單利計算器</a></li>
            <li><a href="/guides/boc-chill-card-cashback-guide">中銀 Chill Card 2026 攻略</a></li>
            <li><a href="/sitemap.xml">XML 站点地图</a> · <a href="/rss.xml">RSS 订阅</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2026 羊毛助手指南站 (vooqqqm.com) · 原创消费金融科普与工具指南，不构成任何投资或开户建议。</span>
        <span>关联活动库：<code>bank.vooqqqm.com</code></span>
      </div>
    </div>
  </footer>

{COOKIE_HTML}
  <script defer src="/assets/root-app.js?v={ASSET_VER}"></script>
</body>
</html>
"""
    (PUBLIC / "coupons.html").write_text(page_html, encoding="utf-8")


def update_sitemap_and_llms():
    sm_path = PUBLIC / "sitemap.xml"
    sm = sm_path.read_text(encoding="utf-8")
    new_urls = [
        ("https://www.vooqqqm.com/coupons", "0.9"),
        ("https://www.vooqqqm.com/guides/pc-jd-3c-appliances-subsidy-credit-card-installment-guide", "0.86"),
        ("https://www.vooqqqm.com/guides/hk-mainland-outbound-pc-flight-rail-car-hotel-comparison-guide", "0.86"),
        ("https://www.vooqqqm.com/guides/aliyun-tencent-cloud-server-ai-agent-new-user-deals-2026", "0.88"),
        ("https://www.vooqqqm.com/guides/worldfirst-cross-border-multi-currency-account-setup-guide", "0.88"),
    ]
    for loc, prio in new_urls:
        if f"<loc>{loc}</loc>" not in sm:
            entry = (
                "  <url>\n"
                f"    <loc>{loc}</loc>\n"
                "    <lastmod>2026-12-26</lastmod>\n"
                "    <changefreq>weekly</changefreq>\n"
                f"    <priority>{prio}</priority>\n"
                "  </url>\n"
            )
            sm = sm.replace("  <url>\n    <loc>https://www.vooqqqm.com/guides/</loc>", entry + "  <url>\n    <loc>https://www.vooqqqm.com/guides/</loc>", 1)
    sm = sm.replace("<loc>https://www.vooqqqm.com/</loc>\n    <lastmod>2026-12-16</lastmod>", "<loc>https://www.vooqqqm.com/</loc>\n    <lastmod>2026-12-26</lastmod>")
    sm_path.write_text(sm, encoding="utf-8")

    # Ensure both new PC guides are surfaced in index.html, guides/index.html, categories/cards.html, categories/travel.html
    card_3c = '''
      <article class="article-card" data-guide-card="1" data-search="2026 电脑数码与大家电「国补」叠加京东银联满减、24期免息 PC 端凑单攻略 详解在电脑（PC端）选购笔记本电脑、显示器、NAS 硬盘、手机与大家电时，如何按顺序叠加国家以旧换新补贴（最高20%）、京东超级补贴券、云闪付银行卡满减与24期免息分期。 电脑国补怎么领,京东电脑数码满减,买电脑信用卡24期免息,京东国补叠加银联优惠 信用卡与支付攻略">
        <div>
          <span class="card-tag">信用卡与支付攻略</span>
          <h3><a href="/guides/pc-jd-3c-appliances-subsidy-credit-card-installment-guide">2026 电脑数码与大家电「国补」叠加京东银联满减、24期免息 PC 端凑单攻略</a></h3>
          <p>详解在电脑（PC端）选购笔记本电脑、显示器、NAS 硬盘、手机与大家电时，如何按顺序叠加国家以旧换新补贴（最高20%）、京东超级补贴券、云闪付银行卡满减与24期免息分期。</p>
        </div>
        <div class="card-foot">
          <span>更新于 2026-12-26</span>
          <span>阅读约 7 分钟</span>
        </div>
      </article>'''
    card_outbound_pc = '''
      <article class="article-card" data-guide-card="1" data-search="2026 香港及内地出境游 PC 大屏比价攻略：国际机票、日欧铁路通票、英欧租车与高回赠信用卡搭配 专为习惯在电脑端（PC）规划全家出境自由行的香港与内地旅客整理：涵盖国际联程机票、Klook 欧洲铁路通票 Eurail 与台湾高铁85折、AutoEurope 英国欧洲租车、邮轮选舱及高回赠信用卡结算策略。 欧洲铁路通票Eurail香港,英国租车比价信用卡,日本酒店比价信用卡回赠,台湾高铁85折Klook,国际机票比价攻略,邮轮阳台房选舱攻略 出境旅行与退税 香港信用卡與回贈">
        <div>
          <span class="card-tag hk">出境旅行与大屏比价</span>
          <h3><a href="/guides/hk-mainland-outbound-pc-flight-rail-car-hotel-comparison-guide">2026 香港及内地出境游 PC 大屏比价攻略：国际机票、日欧铁路通票、英欧租车与高回赠信用卡搭配</a></h3>
          <p>专为习惯在电脑端（PC）规划全家出境自由行的香港与内地旅客整理：涵盖国际联程机票、Klook 欧洲铁路通票 Eurail 与台湾高铁85折、AutoEurope 英国欧洲租车、邮轮选舱及高回赠信用卡结算策略。</p>
        </div>
        <div class="card-foot">
          <span>更新于 2026-12-26</span>
          <span>阅读约 8 分钟</span>
        </div>
      </article>'''

    card_cloud = '''
      <article class="article-card" data-guide-card="1" data-search="2026 阿里云与腾讯云服务器新客羊毛汇总：68/99元轻量主机、香港免备案节点与 OpenClaw / AI 大模型算力包对比 汇总 2026 年阿里云云小站、腾讯云国内站与腾讯云国际站（香港/新加坡/东京免备案 $1.68/月起）新客首购特惠：对比轻量应用服务器、一键部署 OpenClaw AI 智能体、百炼大模型 TokenPlan 与 CloudBase 半年卡。 阿里云新客优惠,腾讯云轻量服务器优惠,香港免备案云服务器推荐,OpenClaw云服务器部署,阿里云百炼TokenPlan,腾讯云国际站绑什么卡 消费规划与计算工具">
        <div>
          <span class="card-tag hk">PC 开发者与建站羊毛</span>
          <h3><a href="/guides/aliyun-tencent-cloud-server-ai-agent-new-user-deals-2026">2026 阿里云与腾讯云服务器新客羊毛汇总：68/99元轻量主机、香港免备案节点与 OpenClaw / AI 大模型算力包对比</a></h3>
          <p>汇总阿里云云小站、腾讯云国内站与腾讯云国际站（香港/新加坡/东京免备案 $1.68/月起）新客首购特惠，对比轻量主机、一键部署 OpenClaw AI 智能体与百炼算力包。</p>
        </div>
        <div class="card-foot">
          <span>更新于 2026-12-26</span>
          <span>阅读约 8 分钟</span>
        </div>
      </article>'''
    card_wf = '''
      <article class="article-card" data-guide-card="1" data-search="2026 万里汇（WorldFirst）开户避坑指南：数娱出海开发者 vs 跨境电商账号怎么选？附海外美金港币结汇提现支付宝教程 详解蚂蚁集团旗下万里汇（WorldFirst）注册时跨境电商、外贸B2B、数娱出海开发者、海外主体四大账户类型的真实区别，免赴港开卡收取海外广告联盟与电商美金港币并秒提个人支付宝。 万里汇注册选哪个,万里汇数娱出海开发者账号,万里汇个人身份证开户,海外广告联盟怎么收美金,WorldFirst提现支付宝 港澳与跨境支付">
        <div>
          <span class="card-tag hk">跨境收款与出海必读</span>
          <h3><a href="/guides/worldfirst-cross-border-multi-currency-account-setup-guide">2026 万里汇（WorldFirst）开户避坑指南：数娱出海开发者 vs 跨境电商账号怎么选？附海外美金港币提现支付宝教程</a></h3>
          <p>详解万里汇注册时四大业务账户的真实区别：一张身份证限开一户怎么选不踩坑？如何免赴港开卡直接收取海外广告联盟、App 与亚马逊美金港币并提现支付宝。</p>
        </div>
        <div class="card-foot">
          <span>更新于 2026-12-26</span>
          <span>阅读约 7 分钟</span>
        </div>
      </article>'''

    for hub_rel, cards_to_prepend in [
        ("index.html", [card_cloud, card_wf, card_outbound_pc, card_3c]),
        ("guides/index.html", [card_cloud, card_wf, card_outbound_pc, card_3c]),
        ("categories/cards.html", [card_3c]),
        ("categories/travel.html", [card_outbound_pc]),
        ("categories/cross-border.html", [card_wf]),
        ("categories/tools-literacy.html", [card_cloud]),
    ]:
        hp = PUBLIC / hub_rel
        ht = hp.read_text(encoding="utf-8")
        for c in reversed(cards_to_prepend):
            slug_check = re.search(r'href="(/guides/[^"]+)"', c)[1]
            if slug_check not in ht:
                ht = ht.replace('<div class="article-grid">', '<div class="article-grid">\n' + c, 1)
        hp.write_text(ht, encoding="utf-8")

    for rel_llm in ("llms.txt", ".well-known/llms.txt"):
        lp = PUBLIC / rel_llm
        if lp.is_file():
            txt = lp.read_text(encoding="utf-8")
            txt = txt.replace("81项出境游/国际机酒租车/电脑数码/外卖打车官方优惠入口", "93项云服务器AI算力/跨境收款/国际机酒租车/外卖打车官方优惠入口")
            for slug, title in [
                ("pc-jd-3c-appliances-subsidy-credit-card-installment-guide", "2026 电脑数码与大家电「国补」叠加京东银联满减、24期免息 PC 端凑单攻略"),
                ("hk-mainland-outbound-pc-flight-rail-car-hotel-comparison-guide", "2026 香港及内地出境游 PC 大屏比价攻略：国际机票、日欧铁路通票、英欧租车与高回赠信用卡搭配"),
                ("aliyun-tencent-cloud-server-ai-agent-new-user-deals-2026", "2026 阿里云与腾讯云服务器新客羊毛汇总：68/99元轻量主机、香港免备案节点与 OpenClaw / AI 大模型算力包对比"),
                ("worldfirst-cross-border-multi-currency-account-setup-guide", "2026 万里汇（WorldFirst）开户避坑指南：数娱出海开发者 vs 跨境电商账号怎么选？附海外美金港币结汇提现支付宝教程"),
            ]:
                url = f"https://www.vooqqqm.com/guides/{slug}"
                if url not in txt:
                    txt = txt.rstrip() + f"\n- [{title}]({url})\n"
            lp.write_text(txt, encoding="utf-8")


def main():
    offers, routes = load_offers()
    by_id = {o["offer_id"]: o for o in offers}
    write_cps_routes_js(routes)
    build_coupons_page(offers)
    update_compliance_pages()

    skip_files = {"404.html", "ByteDanceVerify.html", "coupons.html", "disclaimer.html", "privacy.html"}
    guide_count = 0
    tool_count = 0
    hub_count = 0
    other_count = 0

    for html_path in sorted(PUBLIC.rglob("*.html")):
        rel = html_path.relative_to(PUBLIC).as_posix()
        if html_path.name in skip_files or html_path.name.startswith("._"):
            if html_path.name == "404.html":
                raw404 = html_path.read_text(encoding="utf-8")
                html_path.write_text(patch_common_chrome(raw404), encoding="utf-8")
            continue

        html = patch_common_chrome(html_path.read_text(encoding="utf-8"))
        title_m = re.search(r"<title>(.*?)</title>", html, re.S)
        desc_m = re.search(r'<meta name="description" content="([^"]*)"', html)
        key_m = re.search(r'<meta name="keywords" content="([^"]*)"', html)
        context_str = " ".join([
            rel,
            unescape(title_m[1]) if title_m else "",
            unescape(desc_m[1]) if desc_m else "",
            unescape(key_m[1]) if key_m else "",
        ])
        matched = pick_offers(context_str, by_id, count=6)

        if rel.startswith("guides/") and rel != "guides/index.html":
            box = render_inline_cps_box(matched, heading="本篇关联优惠券与预订入口（先领券再刷卡折上折）")
            side = render_sidebar_cps(matched)
            if '<section class="faq-box" id="sec-faq">' not in html:
                raise ValueError(f"Guide missing #sec-faq: {rel}")
            html = html.replace('<section class="faq-box" id="sec-faq">', box + '\n        <section class="faq-box" id="sec-faq">', 1)
            html = html.replace('<aside>\n', '<aside>\n' + side + '\n', 1)
            guide_count += 1

        elif rel.startswith("tools/") and rel != "tools/index.html":
            box = render_inline_cps_box(matched, heading="算完回赠顺手领：配套平台红包与官方预订优惠")
            side = render_sidebar_cps(matched)
            if '<section class="faq-box" id="sec-faq">' not in html:
                raise ValueError(f"Tool missing #sec-faq: {rel}")
            html = html.replace('<section class="faq-box" id="sec-faq">', box + '\n        <section class="faq-box" id="sec-faq">', 1)
            html = html.replace('<aside>\n', '<aside>\n' + side + '\n', 1)
            tool_count += 1

        elif rel == "index.html":
            home_offers = [by_id[x] for x in (
                "aliyun-cloud-deals", "tencent-intl-lighthouse", "worldfirst-developer-account",
                "ctrip-international-flight", "klook-eu-rail-pass", "jd-mall-subsidy",
            )]
            sec = render_hub_section(
                home_offers,
                "热门平台领券与出行预订直达（叠加信用卡回赠更省）",
                "覆盖香港酒店、机场快线、八达通、全球 eSIM 及内地外卖电商补贴，先领券再用高回赠卡支付",
            )
            # Insert right before </main>
            html = html.replace("  </main>", sec + "\n  </main>", 1)
            hub_count += 1

        elif rel in {"guides/index.html", "tools/index.html"} or rel.startswith("categories/"):
            sec = render_hub_section(
                matched,
                "本栏目配套优惠券与官方预订入口",
                "先领取商户优惠券或出行折扣，结账再配合高回赠信用卡、微信立减金或云闪付享双重省钱",
            )
            html = re.sub(
                r'(\n  </div>\s*<footer class="site-footer">)',
                "\n" + sec + r"\1",
                html,
                count=1,
            )
            hub_count += 1
        else:
            other_count += 1

        html_path.write_text(html, encoding="utf-8")

    update_sitemap_and_llms()
    print(f"Built 93 yangmaozhushou routes; patched {guide_count} guides, {tool_count} tools, {hub_count} hubs, {other_count} compliance pages.")


if __name__ == "__main__":
    main()
