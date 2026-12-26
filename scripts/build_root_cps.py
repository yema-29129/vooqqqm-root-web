#!/usr/bin/env python3
"""Build and mount all 110 yangmaozhushou-tagged CPS offers onto vooqqqm-root-web safely."""
from html import escape, unescape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
TEMP_DIR = ROOT.parent
BANK_OFFERS_JSON = TEMP_DIR / "bank-campaigns-web/config/cps-offers.json"
ROOT_JTK_JSON = TEMP_DIR / ".root-jtk-links.json"

ASSET_VER = "20261226-cps4"
CHANNEL = "yangmaozhushou"
REL = 'rel="sponsored nofollow noopener"'
EXPECTED_TOTAL = 110

TP_DRIVE_SCRIPT = """  <!-- tp-drive-start -->
  <script nowprocket data-noptimize="1" data-cfasync="false" data-wpfc-render="false" seraph-accel-crit="1" data-no-defer="1" data-cmp-ab="2">
    (function () {
        var script = document.createElement("script");
        script.async = 1;
        script.setAttribute("data-cmp-ab","2");
        script.src = 'https://emrldtp.cc/NjA3NjE2.js?t=607616';
        document.head.appendChild(script);
    })();
  </script>
  <!-- tp-drive-end -->"""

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
    # 17 newly generated high-intent overseas & inbound China offers
    "klook-china-inbound-esim": "https://klook.tpk.mx/9vb5VffW",
    "airalo-china-inbound-esim": "https://airalo.tpk.mx/RhEJrI1N",
    "yesim-china-asia-esim": "https://yesim.tpk.mx/uzJwxR8L",
    "gigsky-cruise-inflight-esim": "https://gigsky.tpk.mx/l9cO9rPU",
    "drimsim-global-roaming-esim": "https://drimsim.tpk.mx/yX9OhbiW",
    "welcome-pickups-airport-transfer": "https://tpk.mx/xUGDoaek",
    "intui-airport-hotel-transfer": "https://intui.tpk.mx/i17U94fe",
    "compensair-eu-flight-claim": "https://compensair.tpk.mx/d360YmOb",
    "klook-hk-macau-ferry": "https://klook.tpk.mx/DyGh8nwL",
    "klook-hk-peak-ngongping": "https://klook.tpk.mx/PvaZORDJ",
    "klook-japan-tokyo-skyliner": "https://klook.tpk.mx/mqcFiIk6",
    "klook-japan-usj-osaka": "https://klook.tpk.mx/X9Rtixub",
    "klook-korea-arex-tmoney": "https://klook.tpk.mx/22Y7FIRb",
    "klook-singapore-uss-gardens": "https://klook.tpk.mx/txMpuIhf",
    "klook-thailand-bangkok-bts": "https://klook.tpk.mx/saw60cw1",
    "kkday-taiwan-easycard-mrt": "https://kkday.tpk.mx/TiQr2oKJ",
    "gocity-london-paris-ny-pass": "https://gocity.tpk.mx/vWiamrIp",
}

CATEGORIES_ORDER = [
    ("outbound", "港澳、回国入境及全球出境游（5G eSIM · 港澳船票 · 机场快线 · 日韩新泰欧通票）", "覆盖海外华人回国免翻墙 5G eSIM、港澳金光飞航/喷射飞航船票、香港机场快线与八达通、东京 Skyliner/大阪 USJ、新马泰韩交通卡、邮轮 eSIM 及国际租车。"),
    ("hotels", "酒店住宿与度假门票", "支持携程、飞猪、同程、美团酒店红包及港澳珠三角热门度假区门票比价，领券后实测核对含税总价与免费取消条款。"),
    ("flights", "国际机票、专车接送机、高铁与延误索赔", "涵盖国际特价机票、欧洲东南亚英语司导接送机、高铁抢票及欧盟航班最高 €600 法定索赔服务。"),
    ("food", "餐饮外卖、咖啡茶饮与生鲜团购", "每日可领美团、饿了么、京东外卖补贴及连锁咖啡茶饮神券，收银台叠加银行微信立减金或云闪付满减。"),
    ("rides", "网约车打车、代驾与顺风车", "汇总滴滴出行、T3 出行、花小猪一口价、同程打车及代驾立减券包，通勤与往返机场车站前先领券再比价。"),
    ("life", "云服务器 AI 算力、电脑数码国补与生活权益", "包含阿里云/腾讯云轻量主机、香港免备案服务器、京东数码补贴、拼多多领券中心、特惠电影票与影音会员直充。"),
]

SCENE_RULES = [
    (re.compile(r"overseas-chinese-visit-china|boc-go-card", re.I), [
        "klook-china-inbound-esim", "airalo-china-inbound-esim", "yesim-china-asia-esim",
        "drimsim-global-roaming-esim", "ctrip-train", "ctrip-airport-transfer",
    ]),
    (re.compile(r"hk-to-macau-ferry|macau|澳门|澳門", re.I), [
        "klook-hk-macau-ferry", "klook-macau-tickets", "ctrip-macau-hotel",
        "klook-hk-airport-express", "klook-hk-octopus", "airalo-hong-kong-esim",
    ]),
    (re.compile(r"southeast-asia-thailand-singapore-korea", re.I), [
        "klook-japan-tokyo-skyliner", "klook-japan-usj-osaka", "klook-korea-arex-tmoney",
        "klook-singapore-uss-gardens", "klook-thailand-bangkok-bts", "kkday-taiwan-easycard-mrt",
    ]),
    (re.compile(r"aliyun-tencent-cloud-server-ai-agent", re.I), [
        "aliyun-cloud-deals", "tencent-intl-lighthouse", "aliyun-openclaw-agent",
        "tencent-lighthouse-cn", "aliyun-bailian-aigc", "tencent-cloudbase-ai",
    ]),
    (re.compile(r"worldfirst-cross-border-multi-currency", re.I), [
        "worldfirst-developer-account", "worldfirst-ecommerce-account", "worldfirst-hk-overseas-account",
        "tencent-intl-lighthouse", "aliyun-ai-website", "ctrip-forex-exchange",
    ]),
    (re.compile(r"fx-dcc-calculator|avoid-dcc|card-networks-fx|bank-fx-rates|overseas-atm|prevent-card-block|overseas-credit-card", re.I), [
        "airalo-global-esim", "drimsim-global-roaming-esim", "klook-china-inbound-esim",
        "ctrip-forex-exchange", "qeeq-global-car", "worldfirst-developer-account",
    ]),
    (re.compile(r"cross-border-payment-connect|swift|icbc-singapore|hk-bank-account-maintenance|hk-fps", re.I), [
        "worldfirst-developer-account", "worldfirst-hk-overseas-account", "klook-china-inbound-esim",
        "klook-hk-macau-ferry", "tencent-intl-lighthouse", "airalo-hong-kong-esim",
    ]),
    (re.compile(r"hk-mainland-outbound-pc-flight-rail-car", re.I), [
        "ctrip-international-flight", "klook-eu-rail-pass", "autoeurope-car-rental",
        "gigsky-cruise-inflight-esim", "ctrip-cruise", "gocity-london-paris-ny-pass",
    ]),
    (re.compile(r"pc-jd-3c-appliances-subsidy", re.I), [
        "jd-mall-subsidy", "jd-miaosha", "pdd-coupon-center",
        "aliyun-cloud-deals", "fliggy-88vip-hotel", "parcel-shipping",
    ]),
    (re.compile(r"japan|日本|suica|icoca|西瓜卡", re.I), [
        "klook-japan-tokyo-skyliner", "klook-japan-usj-osaka", "klook-japan-jr-pass",
        "ctrip-japan-hotel", "airalo-global-esim", "welcome-pickups-airport-transfer",
    ]),
    (re.compile(r"europe|schengen|欧洲|申根|global-blue", re.I), [
        "klook-eu-rail-pass", "gocity-london-paris-ny-pass", "autoeurope-car-rental",
        "welcome-pickups-airport-transfer", "tiqets-museum-passes", "compensair-eu-flight-claim",
    ]),
    (re.compile(r"korea|韩国|首尔|济州", re.I), [
        "klook-korea-arex-tmoney", "ctrip-korea-hotel", "ctrip-international-flight",
        "airalo-global-esim", "saily-global-esim", "welcome-pickups-airport-transfer",
    ]),
    (re.compile(r"singapore|malaysia|新加坡|马来西亚|樟宜", re.I), [
        "klook-singapore-uss-gardens", "ctrip-singapore-hotel", "gocity-sightseeing-pass",
        "klook-thailand-bangkok-bts", "airalo-global-esim", "intui-airport-hotel-transfer",
    ]),
    (re.compile(r"hk-airport|guangzhou-shenzhen-to-hk|香港国际机场|香港機場|离境税|離境稅", re.I), [
        "klook-hk-airport-express", "klook-hk-macau-ferry", "ctrip-international-flight",
        "klook-china-inbound-esim", "airalo-hong-kong-esim", "klook-hk-octopus",
    ]),
    (re.compile(r"flight-delay|airport-lounge|航班延误|贵宾厅|龙腾", re.I), [
        "compensair-eu-flight-claim", "airhelp-flight-claim", "gigsky-cruise-inflight-esim",
        "ctrip-international-flight", "welcome-pickups-airport-transfer", "aviasales-intl-flights",
    ]),
    (re.compile(r"car-rental|租车|预授权|押金", re.I), [
        "autoeurope-car-rental", "qeeq-global-car", "economybookings-car",
        "localrent-car-rental", "getrentacar-global", "welcome-pickups-airport-transfer",
    ]),
    (re.compile(r"trip-com|agoda|订房|訂房|annual-fee-waiver", re.I), [
        "ctrip-hk-hotel", "ctrip-japan-hotel", "klook-japan-usj-osaka",
        "tongcheng-global-hotel-early", "fliggy-88vip-hotel", "ctrip-international-flight",
    ]),
    (re.compile(r"hk-travel-payment|八达通|赴港", re.I), [
        "klook-hk-octopus", "klook-hk-airport-express", "klook-hk-peak-ngongping",
        "klook-hk-macau-ferry", "ctrip-hk-disneyland", "airalo-hong-kong-esim",
    ]),
    (re.compile(r"chill-card|motion|hsbc-red|bea-goal|aeon|hangseng|hk-unionpay|hk-multicurrency|boc-dual|hk-card-rebate|hk-cards|supplementary-credit-card|香港信用卡|港卡|扣賬卡|扣账卡", re.I), [
        "klook-hk-airport-express", "klook-hk-macau-ferry", "klook-hk-peak-ngongping",
        "klook-japan-usj-osaka", "kkday-taiwan-easycard-mrt", "airalo-hong-kong-esim",
    ]),
    (re.compile(r"cross-border-ecommerce|black-friday|apple-store|iphone|macbook|jd-presale", re.I), [
        "jd-mall-subsidy", "worldfirst-ecommerce-account", "tencent-intl-lighthouse",
        "jd-miaosha", "pdd-coupon-center", "drimsim-global-roaming-esim",
    ]),
    (re.compile(r"subscription-auto-renewal|tools-literacy", re.I), [
        "tencent-intl-lighthouse", "aliyun-openclaw-agent", "worldfirst-developer-account",
        "drimsim-global-roaming-esim", "aliyun-cloud-deals", "member-cards",
    ]),
    (re.compile(r"categories/cross-border", re.I), [
        "klook-china-inbound-esim", "klook-hk-macau-ferry", "klook-hk-airport-express",
        "worldfirst-developer-account", "airalo-china-inbound-esim", "klook-hk-octopus",
    ]),
    (re.compile(r"categories/travel", re.I), [
        "klook-japan-tokyo-skyliner", "klook-japan-usj-osaka", "klook-singapore-uss-gardens",
        "klook-korea-arex-tmoney", "gigsky-cruise-inflight-esim", "gocity-london-paris-ny-pass",
    ]),
    (re.compile(r"wechat-lijianjin|alipay-100x|major-banks|risk-control|payment-limit|popular-cobranded|unionpay-62|gift-cards", re.I), [
        "meituan-delivery", "jd-mall-subsidy", "pdd-coupon-center",
        "eleme-delivery", "jd-delivery", "didi-ride",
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

    if len(offers) != EXPECTED_TOTAL or len(routes) != EXPECTED_TOTAL:
        raise AssertionError(f"Expected {EXPECTED_TOTAL} offers, got {len(offers)}")
    return offers, routes


def write_cps_routes_js(routes):
    lines = [
        f'// Auto-generated by scripts/build_root_cps.py — Channel: yangmaozhushou ({EXPECTED_TOTAL} verified offers)',
        f'export const CHANNEL = "{CHANNEL}";',
        'export const CPS_ROUTES = {',
    ]
    for slug, url in routes.items():
        lines.append(f'  "{slug}": "{url}",')
    lines.append('};')
    lines.append('')
    (ROOT / "functions/cps-routes.js").write_text("\n".join(lines), encoding="utf-8")


def pick_offers(rel_slug, full_text, by_id, count=6):
    chosen = []
    # Pass 1: Match on URL path/slug first so page topic never gets hijacked by generic meta keywords
    for pattern, oids in SCENE_RULES:
        if pattern.search(rel_slug):
            for oid in oids:
                if oid in by_id and oid not in chosen:
                    chosen.append(oid)
                    if len(chosen) >= count:
                        return [by_id[x] for x in chosen]
    # Pass 2: Match on title + description
    for pattern, oids in SCENE_RULES:
        if pattern.search(full_text):
            for oid in oids:
                if oid in by_id and oid not in chosen:
                    chosen.append(oid)
                    if len(chosen) >= count:
                        return [by_id[x] for x in chosen]
    # Pass 3: Secondary keyword match
    lowered = full_text.lower()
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


def render_quick_cps_strip(matched, label="本页高频预订与领券直达（支持港卡 / 外币信用卡高回赠叠加）"):
    top3 = matched[:3]
    pills = "\n".join(
        f'            <a class="root-quick-pill" href="/go/{escape(it["offer_id"])}" target="_blank" {REL}>'
        f'<span>{escape(it["title"])}</span><b>{escape(it["action"])} ↗</b></a>'
        for it in top3
    )
    return (
        '        <!-- root-quick-cps-start -->\n'
        '        <div class="root-quick-cps" data-nosnippet role="complementary" aria-label="本页高频省钱直达">\n'
        '          <div class="root-quick-cps-head">\n'
        f'            <span>⚡ {escape(label)}</span>\n'
        f'            <a href="/coupons">全部 {EXPECTED_TOTAL} 项比价入口 →</a>\n'
        '          </div>\n'
        '          <div class="root-quick-cps-pills">\n'
        f'{pills}\n'
        '          </div>\n'
        '        </div>\n'
        '        <!-- root-quick-cps-end -->'
    )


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
        f'            <a class="root-cps-all" href="/coupons">查看全部 {EXPECTED_TOTAL} 项领券入口 →</a>\n'
        '          </div>\n'
        f'          <div class="{grid_cls}">\n'
        + "\n".join(cards) + "\n"
        '          </div>\n'
        '          <p class="root-cps-note">提示：先领取上方平台优惠券或折扣电子票，结账再选高回赠信用卡、港卡或跨境支付方式（含推广合作链接，不增加任何额外支付成本，具体抵扣以商户结算页为准）。</p>\n'
        '        </aside>'
    )


def render_sidebar_cps(matched):
    top4 = matched[:4]
    links = "\n".join(
        f'            <a class="root-side-cps-link" href="/go/{escape(it["offer_id"])}" target="_blank" {REL}>'
        f'<span>{escape(it["title"])}</span><span>{escape(it["action"])} ↗</span></a>'
        for it in top4
    )
    return (
        '        <!-- root-side-cps-start -->\n'
        '        <div class="sidebar-card root-side-cps" data-nosnippet>\n'
        '          <h3>本页配套领券捷径</h3>\n'
        '          <div class="root-side-cps-list">\n'
        f'{links}\n'
        '          </div>\n'
        f'          <a class="panel-btn" href="/coupons">全部 {EXPECTED_TOTAL} 项领券比价中心 →</a>\n'
        '        </div>\n'
        '        <!-- root-side-cps-end -->'
    )


def render_hub_section(matched, title, subtitle):
    box = render_inline_cps_box(matched, heading=title, cols3=True)
    return (
        '    <!-- root-hub-cps-start -->\n'
        '    <section class="section root-hub-cps" style="padding-top:8px;" data-nosnippet aria-label="热门领券与出行预订入口">\n'
        '      <div class="section-head">\n'
        '        <div>\n'
        f'          <h2>{escape(title)}</h2>\n'
        f'          <p>{escape(subtitle)}</p>\n'
        '        </div>\n'
        f'        <a href="/coupons">进入 {EXPECTED_TOTAL} 项领券中心 →</a>\n'
        '      </div>\n'
        f'{box}\n'
        '    </section>\n'
        '    <!-- root-hub-cps-end -->'
    )


def patch_common_chrome(html, active_coupons=False):
    html = re.sub(r'\s*<!-- tp-drive-start -->.*?<!-- tp-drive-end -->', '', html, flags=re.S)
    html = html.replace("</head>", TP_DRIVE_SCRIPT + "\n</head>", 1)

    # 1. Bump CSS & JS cache-busting query string
    html = re.sub(r'/assets/root-style\.css(?:\?v=[^"]*)?', f'/assets/root-style.css?v={ASSET_VER}', html)
    html = re.sub(r'/assets/root-app\.js(?:\?v=[^"]*)?', f'/assets/root-app.js?v={ASSET_VER}', html)

    # 2. Clean prior injected CPS blocks using comment markers & safe non-nested selectors (never touching </aside> or <footer>!)
    html = re.sub(r'\s*<a class="nav-link nav-coupon(?:\s+active)?" href="/coupons">[^<]*</a>', '', html)
    html = re.sub(r'\s*<li><a href="/coupons">\d+\s*项出行外卖领券中心</a></li>', '', html)
    html = re.sub(r'\s*<!-- root-quick-cps-start -->.*?<!-- root-quick-cps-end -->', '', html, flags=re.S)
    html = re.sub(r'\s*<!-- root-side-cps-start -->.*?<!-- root-side-cps-end -->', '', html, flags=re.S)
    html = re.sub(r'\s*<!-- root-hub-cps-start -->.*?<!-- root-hub-cps-end -->', '', html, flags=re.S)
    html = re.sub(r'\s*<aside class="root-cps-box"[^>]*>.*?</aside>', '', html, flags=re.S)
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
    html = html.replace('隐私政策（含广告 Cookie 说明）', '隐私政策与推广披露')
    html = html.replace(
        '<li><a href="/tools/hk-card-rebate-calculator">',
        f'<li><a href="/coupons">{EXPECTED_TOTAL} 项出行外卖领券中心</a></li>\n            <li><a href="/tools/hk-card-rebate-calculator">',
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
    disc_path = PUBLIC / "disclaimer.html"
    disc = disc_path.read_text(encoding="utf-8")
    if "<h2>四、官方联盟推广合作与独立评测披露</h2>" in disc:
        disc = re.sub(r"\s*<h2>四、官方联盟推广合作与独立评测披露</h2>.*?(?=\s*</article>)", "", disc, flags=re.S)
    disc = disc.replace("最近更新日期：2026-12-16", "最近更新日期：2026-12-26")
    disclosure_sec = (
        '        <h2>四、官方联盟推广合作与独立评测披露</h2>\n'
        '        <p>为支撑网站的服务器开销与持续免费提供纯前端计算工具、深度规则核验内容，本站部分页面及 <a href="/coupons">领券中心（/coupons）</a> 挂载有经人工核验的第三方电商、出行、酒店 OTA、全球流量 eSIM 及开发者云服务优惠入口（采用 <code>/go/*</code> 隔离跳转并严格标注 <code>rel="sponsored nofollow"</code>）。当读者通过上述合作链接领取优惠券并完成有效订单时，合作平台可能会向本站结算少量推广佣金，<strong>但绝不会提高您的商品单价或影响您享受平台原有的红包、满减与银行卡返现权益</strong>。本站所有信用卡测评与支付限额指南均保持独立客观，不接受任何付费篡改费率或回赠上限测算结论。</p>\n'
    )
    disc = disc.replace("\n      </article>", "\n" + disclosure_sec + "\n      </article>", 1)
    disc = patch_common_chrome(disc)
    disc_path.write_text(disc, encoding="utf-8")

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
        r"<h2>二、(?:Google AdSense 广告服务与第三方 Cookie 说明|本地存储、匿名访问统计与联盟推广跳转说明)</h2>.*?<h2>三、Cookie 偏好管理与外部链接边界</h2>",
        (
            "<h2>二、本地存储、匿名访问统计与联盟推广跳转说明</h2>\n"
            "        <p>本站未接入任何弹窗广告或个性化重定向广告网络，仅在以下最小必要范围内使用浏览器本地存储与外部合作跳转：</p>\n"
            "        <ul>\n"
            "          <li><strong>本地偏好存储（localStorage）</strong>：仅用于在您的设备本地记住底栏隐私提示的确认状态，不包含任何跨站追踪标识符。</li>\n"
            "          <li><strong>第一方轻量匿名访问统计</strong>：本站使用自托管于同主域下的轻量统计脚本（<code>yunmai.vooqqqm.com</code>）统计页面整体浏览量与来源引荐域名，不采集个人身份信息，亦不向第三方出售数据。</li>\n"
            "          <li><strong>官方联盟合作领券跳转（<code>/go/*</code>）</strong>：当您主动点击本站标注为“叠加领券 / 领券中心”的合作优惠入口时，浏览器将通过 HTTP 302 跳转至对应目标商户（如 Klook、KKday、Airalo、携程、飞猪、美团、京东、滴滴、阿里云、腾讯云、万里汇等官方页面）。跳转后目标商户可能会依据其自身隐私政策使用归因参数或 Cookie 以确认优惠券发放及订单结算，该过程不会向本站回传您的姓名、手机号或支付账户信息。</li>\n"
            "          <li><strong>Travelpayouts Drive</strong>：本站加载来自 <code>emrldtp.cc</code> 的脚本，用于智能出行推荐和合作链接识别。该脚本不采集本站用户的姓名或支付隐私信息。</li>\n"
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
            region_label = "香港/港澳适用" if it["region_scope"] == "hong-kong" else ("海外/全球适用" if is_out else "内地通用")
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
                "name": f"海外出境游、回国5G eSIM、港澳船票、云服务器与日常领券中心（{EXPECTED_TOTAL}项官方合作入口）｜羊毛助手指南站",
                "url": "https://www.vooqqqm.com/coupons",
                "description": f"汇总 {EXPECTED_TOTAL} 项经人工核验的海外华人回国免翻墙 5G eSIM、港澳金光飞航/喷射飞航船票、日韩新泰欧通票与租车、腾讯云国际免备案主机、万里汇多币种收款及外卖打车补贴入口。",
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
                        "name": "海外华人回国或外籍入境中国买哪种 eSIM 可以直接上 WhatsApp 和 Google？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "选择本页港澳及出境游分类下的 Klook 中国内地 5G 漫游 eSIM、Airalo Chinacom 或 Yesim 中国 eSIM，均采用境外运营商漫游核心网接入中国联通/移动 5G 网络，落地免实名扫码即连 WhatsApp、Gmail 与 Google Maps。",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "平台优惠券/电子票能和香港信用卡回赠或海外免外币费信用卡同时叠加吗？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "可以。平台折扣属于商户侧订单直减，而香港信用卡网购回赠（如 HSBC Red 4%、信银 Motion 6%、中银 Chill Card 5%）或海外无外币手续费旅行卡积分属于发卡行侧结算权益，先领券再选对应币种付款即可双重省钱。",
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "预订港澳或海外门票、船票、eSIM 时选什么币种最划算？",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "刷香港本地信用卡建议在平台选港币（HKD）结算避免 1.95% 外币手续费并稳拿本地网购回赠；刷欧美加澳免外币费信用卡或内地全币种卡则建议选景点当地原币种或美元结算避免平台换汇点差。",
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
  <title>海外出境游、回国5G eSIM、港澳船票、云服务器与日常领券中心（{EXPECTED_TOTAL}项官方合作入口）｜羊毛助手指南站</title>
  <meta name="description" content="汇总 {EXPECTED_TOTAL} 项经人工核验的海外华人回国免翻墙 5G eSIM、港澳金光飞航/喷射飞航船票、日韩新泰欧通票与租车、腾讯云国际免备案主机、万里汇多币种收款及外卖打车补贴入口。">
  <meta name="keywords" content="回国免翻墙eSIM,金光飞航优惠,香港机场快线优惠,八达通优惠,大阪环球影城门票,出境游eSIM优惠,酒店领券叠加信用卡,羊毛助手">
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
  <meta property="og:title" content="海外出境游、回国5G eSIM、港澳船票、云服务器与日常领券中心（{EXPECTED_TOTAL}项官方合作入口）｜羊毛助手指南站">
  <meta property="og:description" content="汇总 {EXPECTED_TOTAL} 项经人工核验的海外华人回国免翻墙 5G eSIM、港澳金光飞航/喷射飞航船票、日韩新泰欧通票与租车、腾讯云国际免备案主机、万里汇多币种收款及外卖打车补贴入口。">
  <meta property="og:url" content="https://www.vooqqqm.com/coupons">
  <meta property="og:site_name" content="羊毛助手指南站">
  <meta property="og:image" content="https://www.vooqqqm.com/assets/logo-lijianjin.png">
  <link rel="icon" type="image/png" href="/assets/logo-lijianjin.png">
  <link rel="stylesheet" href="/assets/root-style.css?v={ASSET_VER}">
  <script type="application/ld+json">{json.dumps(ld_graph, ensure_ascii=False)}</script>
  <script defer src="https://yunmai.vooqqqm.com/s.js"></script>
{TP_DRIVE_SCRIPT}
</head>
<body>
  <div class="top-notice">
    <div class="container top-notice-inner">
      <span>羊毛助手指南站 · 覆盖全球华人跨境出行、港澳交通船票、免实名漫游 eSIM 与高回赠信用卡叠加方案（官方合作直达，零加价）</span>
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
    <nav class="breadcrumb" aria-label="面包屑导航"><a href="/">首页</a> / <span>全球出行与日常领券比价中心（{EXPECTED_TOTAL} 项）</span></nav>

    <section class="section" style="padding-top:10px;padding-bottom:12px;">
      <div class="article-main" style="padding:26px 28px;">
        <span class="card-tag hk">全球华人跨境与本地通用 · 官方合作直达</span>
        <h1 style="margin:6px 0 12px;">海外出境游、回国 5G eSIM、港澳船票、云服务器与领券比价中心</h1>
        <p style="margin-bottom:14px;">本站集中核验整理 <strong>{EXPECTED_TOTAL} 项</strong>官方直达合作优惠：重点覆盖<strong>海外华人回国 / 外籍入境免翻墙 5G eSIM、港澳金光飞航与喷射飞航电子船票、香港机场快线与八达通、日本东京 Skyliner / 大阪环球影城 USJ / 韩国 AREX / 新加坡 USS / 泰国兔子卡 / 欧美通票与海上邮轮 eSIM</strong>，以及跨境开发者必备的<strong>腾讯云国际免备案主机、阿里云服务器、万里汇多币种收款</strong>和内地外卖打车数码补贴。</p>
        <div class="table-wrap" style="margin:14px 0 8px;">
          <table class="guide-table">
            <thead>
              <tr>
                <th>人群与跨境场景</th>
                <th>第一步：先领平台折扣票 / 流量卡</th>
                <th>第二步：收银台最优支付卡搭配</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>海外华人回国 &amp; 港澳双城游</strong></td>
                <td>先订 <a href="/guides/overseas-chinese-visit-china-esim-wechat-alipay-train-guide">中国内地免翻墙 5G eSIM</a>、<a href="/guides/hk-to-macau-ferry-turbojet-cotai-bridge-bus-discount-guide">港澳金光/喷射船票</a>、机场快线与八达通</td>
                <td>港卡选 HKD 刷 <a href="/guides/hsbc-red-card-apple-pay-rewardcash-guide">HSBC Red（4%）</a>/<a href="/guides/citic-in-motion-credit-card-guide">Motion（6%）</a>；外卡绑微信支付宝单笔 ≤¥200 免 3% 手续费</td>
              </tr>
              <tr>
                <td><strong>日韩新泰台 &amp; 欧美邮轮自由行</strong></td>
                <td>提前锁 <a href="/guides/southeast-asia-thailand-singapore-korea-transit-card-esim-guide">东京 Skyliner、大阪 USJ、首尔 AREX、新加坡 USS</a>、GigSky 邮轮 eSIM 与国际租车</td>
                <td>用 <a href="/tools/fx-dcc-calculator">DCC 汇损计算器</a> 核对原币种结算，避开 3%–6% 动态货币转换加点</td>
              </tr>
              <tr>
                <td><strong>出海建站算力 &amp; 内地日常补贴</strong></td>
                <td>领 <a href="/guides/aliyun-tencent-cloud-server-ai-agent-new-user-deals-2026">腾讯云国际 $1.68 免备案主机 / 阿里云</a>、<a href="/guides/worldfirst-cross-border-multi-currency-account-setup-guide">万里汇美金收款</a>及美团京东滴滴券</td>
                <td>收银台叠加银行 <a href="/guides/wechat-lijianjin-stacking-and-refund-guide">微信立减金</a> 或港人北上 <a href="/guides/boc-go-card-mainland-travel-guide">中银 Go 卡（高达 5%）</a></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="coupon-filter-bar" role="region" aria-label="优惠分类与搜索筛选">
        <div class="coupon-tabs">
          {" ".join(tabs_html)}
        </div>
        <input type="search" class="coupon-search-input" id="couponSearchInput" placeholder="搜关键词：回国eSIM、船票、香港、日本、USJ、新加坡、租车、云服务器…" aria-label="搜索优惠券">
      </div>
      <p id="couponFilterHint" style="margin:0 0 14px;font-size:13.5px;color:var(--primary-dark);font-weight:700;"></p>

      <div data-nosnippet>
{chr(10).join(sections_html)}
      </div>

      <article class="article-main" style="margin-top:16px;padding:24px 28px;">
        <section class="faq-box" id="sec-faq" style="margin-top:0;padding-top:0;border-top:none;">
          <h2 style="margin-top:0;">跨境预订与信用卡叠加常见问题（FAQ）</h2>
          <div class="faq-item">
            <strong>Q：海外华人回国或外籍入境中国买哪种 eSIM 可以直接上 WhatsApp 和 Google？</strong>
            <p>A：选择本页港澳及出境游分类下的 Klook 中国内地 5G 漫游 eSIM、Airalo Chinacom 或 Yesim 中国 eSIM，均采用境外运营商漫游核心网接入中国联通/移动 5G 网络，落地免实名扫码即连 WhatsApp、Gmail 与 Google Maps。</p>
          </div>
          <div class="faq-item">
            <strong>Q：平台优惠券/电子票能和香港信用卡回赠或海外免外币费信用卡同时叠加吗？</strong>
            <p>A：可以。平台折扣属于商户侧订单直减，而香港信用卡网购回赠（如 HSBC Red 4%、信银 Motion 6%、中银 Chill Card 5%）或海外无外币手续费旅行卡积分属于发卡行侧结算权益，先领券再选对应币种付款即可双重省钱。</p>
          </div>
          <div class="faq-item">
            <strong>Q：预订港澳或海外门票、船票、eSIM 时选什么币种最划算？</strong>
            <p>A：刷香港本地信用卡建议在平台选港币（HKD）结算避免 1.95% 外币手续费并稳拿本地网购回赠；刷欧美加澳免外币费信用卡或内地全币种卡则建议选景点当地原币种或美元结算避免平台换汇点差。</p>
          </div>
        </section>
        <div class="notice-disclaimer">
          <strong>合作披露与使用提示：</strong>本页收录的 {EXPECTED_TOTAL} 项跳转链接均采用 <code>rel="sponsored nofollow"</code> 规范标记，部分商户在您领券成交后可能向本站提供推广佣金支持（不增加您任何支付成本）。具体票价、库存及退改条款均以目标平台结算页实时展示为准。详见 <a href="/disclaimer">《免责声明》</a>。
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
            <li><a href="/coupons">{EXPECTED_TOTAL} 项出行外卖领券中心</a></li>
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


def update_sitemap_llms_and_feed():
    sm_path = PUBLIC / "sitemap.xml"
    sm = sm_path.read_text(encoding="utf-8")
    new_urls = [
        ("https://www.vooqqqm.com/coupons", "0.92"),
        ("https://www.vooqqqm.com/guides/pc-jd-3c-appliances-subsidy-credit-card-installment-guide", "0.86"),
        ("https://www.vooqqqm.com/guides/hk-mainland-outbound-pc-flight-rail-car-hotel-comparison-guide", "0.86"),
        ("https://www.vooqqqm.com/guides/aliyun-tencent-cloud-server-ai-agent-new-user-deals-2026", "0.88"),
        ("https://www.vooqqqm.com/guides/worldfirst-cross-border-multi-currency-account-setup-guide", "0.88"),
        ("https://www.vooqqqm.com/guides/overseas-chinese-visit-china-esim-wechat-alipay-train-guide", "0.90"),
        ("https://www.vooqqqm.com/guides/hk-to-macau-ferry-turbojet-cotai-bridge-bus-discount-guide", "0.89"),
        ("https://www.vooqqqm.com/guides/southeast-asia-thailand-singapore-korea-transit-card-esim-guide", "0.89"),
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

    card_inbound_cn = '''
      <article class="article-card" data-guide-card="1" data-search="2026 海外华人回国与港澳台外籍入境中国省钱攻略：免翻墙 5G 漫游 eSIM、外卡绑微信支付宝免 3% 手续费与高铁订票 专为海外华人、留学生、港澳台及外籍旅客入境中国内地整理：对比 Klook/Airalo/Yesim 免实名直连 WhatsApp·Google 的 5G 漫游 eSIM、外卡绑微信支付宝 200 元免 3% 手续费拆单与护照买中国高铁票。 海外华人回国上网,回国免翻墙eSIM,China eSIM,外国信用卡绑微信支付宝,外卡200元免手续费,海外护照买中国高铁票 港澳与跨境支付">
        <div>
          <span class="card-tag hk">海外華人回國 · 入境必讀</span>
          <h3><a href="/guides/overseas-chinese-visit-china-esim-wechat-alipay-train-guide">2026 海外华人回国与港澳台外籍入境中国省钱攻略：免翻墙 5G 漫游 eSIM、外卡绑微信支付宝免 3% 手续费与高铁订票</a></h3>
          <p>专为海外华人、港澳台及外籍旅客入境中国内地整理：对比直连 WhatsApp/Google 的免实名 5G 漫游 eSIM、外卡绑微信支付宝 200 元免 3% 费技巧与护照订高铁票。</p>
        </div>
        <div class="card-foot">
          <span>更新于 2026-12-26</span>
          <span>阅读约 8 分钟</span>
        </div>
      </article>'''

    card_hk_macau_ferry = '''
      <article class="article-card" data-guide-card="1" data-search="2026 香港往返澳门交通省钱全攻略：金光飞航 vs 喷射飞航船票优惠、港珠澳大桥金巴与高回赠信用卡对比 全面对比香港去澳门金光飞航、喷射飞航船票电子二维码优惠、氹仔与外港码头选站技巧、港珠澳大桥金巴耗时及港卡 4%-6% 网购回赠叠加与签注避坑。 香港去澳门船票优惠,金光飞航优惠,喷射飞航优惠,氹仔码头外港码头区别,港珠澳大桥金巴,澳门发财车 港澳与跨境支付">
        <div>
          <span class="card-tag hk">港澳雙城聯遊 · 船票省錢</span>
          <h3><a href="/guides/hk-to-macau-ferry-turbojet-cotai-bridge-bus-discount-guide">2026 香港往返澳门交通省钱全攻略：金光飞航 vs 喷射飞航船票优惠、港珠澳大桥金巴与高回赠信用卡对比</a></h3>
          <p>一表算清金光飞航、喷射飞航、港珠澳金巴与跨境巴士总耗时及净成本：去威尼斯人选哪个码头？如何网购电子船票叠加港卡 4%–6% 回赠。</p>
        </div>
        <div class="card-foot">
          <span>更新于 2026-12-26</span>
          <span>阅读约 8 分钟</span>
        </div>
      </article>'''

    card_asia_transit = '''
      <article class="article-card" data-guide-card="1" data-search="2026 日韩新泰台自由行必买交通卡、机场快线与门票省钱总表：Skyliner / AREX / 兔子卡 / 悠游卡与 eSIM 比价 汇总日本东京大阪、韩国首尔、新加坡、泰国曼谷、台湾台北五大目的地机场快线、市内地铁能否直拍信用卡、大阪与新加坡环球影城门票及邮轮 eSIM 比价。 东京Skyliner优惠,大阪环球影城USJ门票,首尔机场快线AREX,新加坡环球影城优惠,曼谷BTS兔子卡,台湾桃园捷运悠游卡 出境旅行与退税">
        <div>
          <span class="card-tag hk">亞太出境自由行總表</span>
          <h3><a href="/guides/southeast-asia-thailand-singapore-korea-transit-card-esim-guide">2026 日韩新泰台自由行必买交通卡、机场快线与门票省钱总表：Skyliner / AREX / 兔子卡 / 悠游卡与 eSIM 比价</a></h3>
          <p>横向对比东京/大阪、首尔、新加坡、曼谷、台北机场快线与市内地铁拍卡边界（避免曼谷 BTS 刷不开外卡尴尬），附环球影城与邮轮 eSIM 省钱组合。</p>
        </div>
        <div class="card-foot">
          <span>更新于 2026-12-26</span>
          <span>阅读约 8 分钟</span>
        </div>
      </article>'''

    for hub_rel, cards_to_prepend in [
        ("index.html", [card_inbound_cn, card_hk_macau_ferry, card_asia_transit]),
        ("guides/index.html", [card_inbound_cn, card_hk_macau_ferry, card_asia_transit]),
        ("categories/cross-border.html", [card_inbound_cn, card_hk_macau_ferry]),
        ("categories/travel.html", [card_asia_transit]),
    ]:
        hp = PUBLIC / hub_rel
        ht = hp.read_text(encoding="utf-8")
        for c in reversed(cards_to_prepend):
            slug_check = re.search(r'href="(/guides/[^"]+)"', c)[1]
            if slug_check not in ht:
                ht = ht.replace('<div class="article-grid">', '<div class="article-grid">\n' + c, 1)
        hp.write_text(ht, encoding="utf-8")

    new_guide_entries = [
        ("pc-jd-3c-appliances-subsidy-credit-card-installment-guide", "cards", "信用卡与支付攻略", "2026 电脑数码与大家电「国补」叠加京东银联满减、24期免息 PC 端凑单攻略"),
        ("hk-mainland-outbound-pc-flight-rail-car-hotel-comparison-guide", "travel", "出境旅行与退税", "2026 香港及内地出境游 PC 大屏比价攻略：国际机票、日欧铁路通票、英欧租车与高回赠信用卡搭配"),
        ("aliyun-tencent-cloud-server-ai-agent-new-user-deals-2026", "tools-literacy", "消费规划与计算工具", "2026 阿里云与腾讯云服务器新客羊毛汇总：68/99元轻量主机、香港免备案节点与 OpenClaw / AI 大模型算力包对比"),
        ("worldfirst-cross-border-multi-currency-account-setup-guide", "cross-border", "港澳与跨境支付", "2026 万里汇（WorldFirst）开户避坑指南：数娱出海开发者 vs 跨境电商账号怎么选？附海外美金港币结汇提现支付宝教程"),
        ("overseas-chinese-visit-china-esim-wechat-alipay-train-guide", "cross-border", "港澳与跨境支付", "2026 海外华人回国与港澳台外籍入境中国省钱攻略：免翻墙 5G 漫游 eSIM、外卡绑微信支付宝免 3% 手续费与高铁订票"),
        ("hk-to-macau-ferry-turbojet-cotai-bridge-bus-discount-guide", "cross-border", "港澳与跨境支付", "2026 香港往返澳门交通省钱全攻略：金光飞航 vs 喷射飞航船票优惠、港珠澳大桥金巴与高回赠信用卡对比"),
        ("southeast-asia-thailand-singapore-korea-transit-card-esim-guide", "travel", "出境旅行与退税", "2026 日韩新泰台自由行必买交通卡、机场快线与门票省钱总表：Skyliner / AREX / 兔子卡 / 悠游卡与 eSIM 比价"),
    ]

    for rel_llm in ("llms.txt", ".well-known/llms.txt"):
        lp = PUBLIC / rel_llm
        if lp.is_file():
            txt = lp.read_text(encoding="utf-8")
            txt = re.sub(r"\d+项[^\n）)]*官方优惠入口", f"{EXPECTED_TOTAL}项回国5G eSIM/港澳船票/国际机酒租车/云服务器/跨境收款官方优惠入口", txt)
            for slug, _, _, title in new_guide_entries:
                url = f"https://www.vooqqqm.com/guides/{slug}"
                if url not in txt:
                    txt = txt.rstrip() + f"\n- [{title}]({url})\n"
            lp.write_text(txt, encoding="utf-8")

    # Sync public/guides/feed.json so AI agents & fallback readers see all 64 guides
    feed_p = PUBLIC / "guides/feed.json"
    if feed_p.is_file():
        feed = json.loads(feed_p.read_text(encoding="utf-8"))
        existing_slugs = {g["slug"] for g in feed.get("guides", [])}
        for slug, cat, cat_name, title in new_guide_entries:
            if slug in existing_slugs:
                continue
            gp = PUBLIC / f"guides/{slug}.html"
            gtxt = gp.read_text(encoding="utf-8")
            dm = re.search(r'<meta name="description" content="([^"]*)"', gtxt)
            km = re.search(r'<meta name="keywords" content="([^"]*)"', gtxt)
            feed["guides"].insert(0, {
                "slug": slug,
                "url": f"https://www.vooqqqm.com/guides/{slug}",
                "category": cat,
                "categoryName": cat_name,
                "title": title,
                "summary": unescape(dm[1]) if dm else title,
                "keywords": [k.strip() for k in (unescape(km[1]).split(",") if km else []) if k.strip()],
                "updatedAt": "2026-12-26",
            })
        feed["updatedAt"] = "2026-12-26"
        feed["totalGuides"] = len(feed["guides"])
        feed_p.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    offers, routes = load_offers()
    by_id = {o["offer_id"]: o for o in offers}
    write_cps_routes_js(routes)
    build_coupons_page(offers)
    update_compliance_pages()
    update_sitemap_llms_and_feed()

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
        full_text = " ".join([
            rel,
            unescape(title_m[1]) if title_m else "",
            unescape(desc_m[1]) if desc_m else "",
        ])
        matched = pick_offers(rel, full_text, by_id, count=6)

        if rel.startswith("guides/") and rel != "guides/index.html":
            quick = render_quick_cps_strip(matched)
            box = render_inline_cps_box(matched, heading="本篇关联优惠券与官方预订入口（先领券再刷卡折上折）")
            side = render_sidebar_cps(matched)
            if '<div class="article-summary-box">' in html:
                html = re.sub(
                    r'(<div class="article-summary-box">.*?</div>)',
                    r"\1\n" + quick,
                    html,
                    count=1,
                    flags=re.S,
                )
            if '<section class="faq-box" id="sec-faq">' not in html:
                raise ValueError(f"Guide missing #sec-faq: {rel}")
            html = html.replace('<section class="faq-box" id="sec-faq">', box + '\n        <section class="faq-box" id="sec-faq">', 1)
            if "<aside>" not in html:
                raise ValueError(f"Guide missing <aside>: {rel}")
            html = html.replace("<aside>\n", "<aside>\n" + side + "\n", 1)
            guide_count += 1

        elif rel.startswith("tools/") and rel != "tools/index.html":
            quick = render_quick_cps_strip(matched, label="测算结果配套省钱入口（官方直达 · 支持高回赠信用卡结算）")
            box = render_inline_cps_box(matched, heading="算完顺手领：配套平台优惠券与跨境预订特惠")
            side = render_sidebar_cps(matched)
            if '<div class="calc-grid">' in html:
                html = re.sub(
                    r'(<div class="calc-grid">.*?</div>\s*</div>\s*</div>)',
                    r"\1\n" + quick,
                    html,
                    count=1,
                    flags=re.S,
                )
            if '<section class="faq-box" id="sec-faq">' not in html:
                raise ValueError(f"Tool missing #sec-faq: {rel}")
            html = html.replace('<section class="faq-box" id="sec-faq">', box + '\n        <section class="faq-box" id="sec-faq">', 1)
            if "<aside>" not in html:
                raise ValueError(f"Tool missing <aside>: {rel}")
            html = html.replace("<aside>\n", "<aside>\n" + side + "\n", 1)
            tool_count += 1

        elif rel == "index.html":
            home_offers = [by_id[x] for x in (
                "klook-china-inbound-esim", "klook-hk-macau-ferry", "klook-hk-airport-express",
                "klook-japan-usj-osaka", "tencent-intl-lighthouse", "worldfirst-developer-account",
            )]
            sec = render_hub_section(
                home_offers,
                "全球华人跨境与港澳出行热门预订直达（叠加信用卡高回赠）",
                "覆盖海外回国免翻墙 5G eSIM、港澳金光/喷射船票、机场快线、大阪环球影城、香港免备案主机与万里汇收款",
            )
            html = html.replace("  </main>", sec + "\n  </main>", 1)
            hub_count += 1

        elif rel in {"guides/index.html", "tools/index.html"} or rel.startswith("categories/"):
            sec = render_hub_section(
                matched,
                "本栏目配套官方预订与优惠领券入口",
                "先领取商户电子折扣票或平台红包，结账再配合港卡 4%–6% 网购回赠、免外币费卡或微信立减金享双重省钱",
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

    print(f"Built {EXPECTED_TOTAL} yangmaozhushou routes; patched {guide_count} guides, {tool_count} tools, {hub_count} hubs, {other_count} compliance pages.")


if __name__ == "__main__":
    main()
