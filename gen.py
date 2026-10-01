#!/usr/bin/env python3
"""中英两套页面。
首页与 Zikaron 页的文字住本档;Wiki 与开发者指南一页一档,住 content/<wiki|dev>/<名>.<语>.html,
档头一段注释写标题。中文页落在根下,英文页落在 en/ 下,两边路径逐一对应。"""
import hashlib, html, os, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = "https://github.com/kaptonia/zikaron"
GREPO = "https://github.com/kaptonia/galeed"   # GALEED 的公开仓(发布前为私有)
EREPO = "https://github.com/kaptonia/eravon"   # ERAVON 的公开仓(发布前为私有)
# GALEED 的五部法:账本法 galeed/1(§12.5)、名单法 galeed.roster/1(§10.5)、文书法 galeed.papers/1(§13.5)、证据法 courtevidence/1(§8.5)的冻结核摘要,场所接口 galeed.venue/1 的身份(§10)
G_CORE = "0x5f24cd212705b0cbfd00e5fe0c720ca059b662276c7eaac9a7907e621c50e65d"
G_ROSTER = "0x9d0ce54d8b74ca3e97f3e2e5c22200f4eea2b2c3143c6770bee9d453320963d0"
G_PAPERS = "0xfcc4ee4905921f5dc815f47c6b0cf38505c29ca7dc6b27e4b298e097faf60759"
G_EVIDENCE = "0xe66eb68d47d5dd03767eb7728e5610f1a9a9a3a9cc0a6dfeb5ab559e1f1b5d15"
G_EVIDENCE2 = "0xa32e04c467861aa20a555d8e116149c904be5aadf73ec9dbdb78d23237159b8e"   # courtevidence/2(0.1.2 起,后量子混合收件钥)
G_PAYOUT = "0x4d2baa62ee7bcab0a6af60b0bdb74b4b65fa0b905d0c6383ff9756fbcbb923b9"   # galeed.payout/1(0.1.5 起)
G_VENUE = "0xf97ad599d9d4f5149fb93962c15f18b2f601251f2085358c3117ad8fe5af391e"
# GALEED 的合约:登记合约(主网与 Sepolia 同址,都已部署)、继任簿(与 Zikaron 用的是同一份)、标准路由器(各行会自己部署)
G_REGISTRY = "0x5dA2894FC5260832330305f50F948401b3C904d8"
G_REGISTRY_HASH = "0x5e12bdb00bad03039a110c509428bbb7cd2247c80d27a867c391a92bd4140443"
G_SEPOLIA_START = "11936067"
G_MAINNET_START = "26496122"
G_ROUTER_HASH = "0x492e67518544e136c69897b93df1555ccf722f438fbb5bbd3d00f9a1f6348986"
G_ROUTER_INIT = "0x0b45d202b21812ccc2920d70ee9da993c3dbc3e2d2910a5396e607eb7e8b499d"
# ERAVON 的三部文书法:条款法 eravon.terms/1(§10.5)、链接法 eravon.link/1(§11.5)、卷宗法 eravon.dossier/1(§7.5)的冻结核摘要
E_TERMS = "0x4984258d42de40eb19e51a8291cb9b572d9b9ab184e12e7eda19893a61dcd0a9"
E_LINK = "0x25eb3810d9a870633608d36054a8399e1445435caa703c7ed5e8fd1bae8f11dc"
E_DOSSIER = "0x93ae4df7f2058a724d5da8ef38925e7d3b99a2f2861c40b4a42d3c61a350bf3d"
# ERAVON 标准合约(现行一代):经公共 CREATE2 部署器、各链同址;主网首块 26717660,Sepolia 首块 12419355
E_LOGIC = "0xAabe2B547b555d08c26ad09CEc4D9436bD5C2F80"
E_LOGIC_INIT = "0xf53728c787f5f39858e5cfa3eac4e947cc42bad32d928569762549ab663e03e9"
E_PROXY_HASH = "0x231091139f91a9d0914d6e477cb7b93aaac3dc3bbffd0cf452fe6f1fd0cf5519"
E_PANEL = "0x4eD1d231cD27a84517F183f1455188713dbD06d1"
E_PANEL_HASH = "0x91dc1b8a8092f9a24232897224f2cef9234c75b42e625d3b162092b49f5073d8"
E_VERIFIER = "0x86e73507BB79c888C968Fe7eF733688957af18aF"
E_VERIFIER_HASH = "0x2bbc633e66fd4b81e7660302716aec28dc978145093b7cb3cd2f399ad1c4991d"
E_BOARD = "0x62D4040839c4d4b9480f0Fb60028b257acEf6420"
E_BOARD_HASH = "0xac601fba7fc2b8f38d9116c746dd485944f06d5306c4ed6930321b82b6035353"
E_SEPOLIA_START = "12419355"
E_OP_START = "161363659"           # OP Mainnet 上逻辑合约的部署块
E_MAINNET_START = "26717660"
CORE = "0xbecfb6f0d0f8b71c314f1b2efef414abfb6df74b711ca8f81efdef685d0132fc"
KIT = "0x3f8368ebc8b5b7c97e4b5c4240f57f6fc06421b4effbd5a7446d128434a20535"
# 0.2.0 的三部现行法:账本法 zikaron/2(§12.5)、客户端文书法 zikaron.kit/2(§10.5)、身份的面 zikaron.face/1(§10.5);上面两个是内嵌的旧核与已退场的 kit/1
CORE2 = "0x2a6564e126c632c70b51c602b92bdee47ab2a86118b955d32e2dd5c0f1af567a"
KIT2 = "0x5905333068c04ec2c4b096269f8baa0f2864925dc31910ae4e528e0c0899125d"
FACE1 = "0xc82c356c829fd0f88b543fc15a49deeb8088bc57635523372822e18b8ae53e8d"
# 撤销合约与换钥簿:应用内置,按代码哈希钉住
REVOKE = ("0x0Af771f809358FcC2afd13Bdff98fb7cd6c9Fe42", "0x506E536d4b463f48BB053Fe7C3DF265BC21B02Fe")   # 除 Sepolia 外的六条链同址;Sepolia
REVOKE_HASH = "0x07a2fef228662aa2adc0a273a304ac4372898138ee1a8a8531760207988ddec2"
BOOK = "0x3db7c505dd25361f1a66f6c5bd96b48df27f668c"   # 七条链同址
BOOK_HASH = "0xdb3293b42187b8b7270e62d5eaafee45af02c9caf3a0c8fe376cb4195f2f6aca"
CODEHASH = "0xfa97a1d9b22fab2b52f4e27c9a965b32734c40001b565ab365d05c887118f57d"
VER = "0.2.6"
ZAPK = f"ZIKARON-{VER}-android-arm64.apk"
# 当前版本的发布物,照发布清单 SHA256SUMS.txt 与实物抄录:(文件名, 大小, SHA-256, 种类, 指纹上链的那笔交易)
# 最后一项是这个版本记入项目的 Zikaron 账本、上链的那笔交易在区块浏览器上的地址;没有时这一格写一道横线
ANCHOR_TX = "https://etherscan.io/tx/0xef7aa4a62606aafc429c44fa6fc6d5be02018f13977f31a4ea9a144786ff46bf"   # 这个版本的指纹上链的那笔交易:一笔锚定十四条存证
FILES = [(f"ZIKARON-{VER}-macos-arm64.dmg", "24.1 MB", "47069bbed75b1c97a03dfc2f292cd9d260296d75f7c1120abeab00461a6287d0", "dmg", ANCHOR_TX),
         (f"ZIKARON-{VER}-macos-arm64.pkg", "30.2 MB", "ced59ed3c8f2bdff01d2a458c0efa9f7332e4f5b61791d1f1bfc372bd003791a", "pkg", ANCHOR_TX),
         (f"ZIKARON-{VER}-windows-x86_64.msi", "34.5 MB", "a7e72f24c4d2029504a2fa2911549a2f42be64d653451104e7cab0d92671e31c", "msi", ANCHOR_TX),
         (f"ZIKARON-{VER}-windows-x86_64.zip", "38.2 MB", "19bee2fc79bb6fdd0e8154a44aba53575b66def59d6275659eb3b3c34fad439d", "zip", ANCHOR_TX),
         (f"zikaron-desk_{VER}_amd64.deb", "30.7 MB", "2e7f744c32314d09c4474992adfea960fa062c8e61a19b711a7277e39c3b9e49", "deb", ANCHOR_TX),
         (f"ZIKARON-{VER}-x86_64.AppImage", "29.5 MB", "f2de27f456dacaa3ee2c2073b3b2d382ff146da0182c3cc1dc41e2f798529874", "appimage", ANCHOR_TX),
         (ZAPK, "59.5 MB", "1ff1bca89bd128603429ce0a97613a88e7f95bd786758ec8783f7577aec0da43", "apk", ANCHOR_TX),
         (f"zikaron-{VER}-linux-x86_64-musl.tar.gz", "8.8 MB", "37ba2a7a03b80ce8fe857fe8ab178e6cd3e4deb105c0d10ce65e6ef895c851ab", "srv", ANCHOR_TX),
         (f"zikaron-{VER}-linux-aarch64-musl.tar.gz", "8.1 MB", "86fe36fe049751e3dfe5ee05f73785dd08d0d6b9e9a0999da29818b64a423391", "srv:aarch64", ANCHOR_TX),
         (f"zikaron-{VER}-src.tar.gz", "16.8 MB", "514fd199ae379ce4016cc7bd0977bd5f439a36ddd032d175450e2c1ab01241c3", "src", ANCHOR_TX)]
# 最新预览版:只在首屏下面放一条,正式版各处不动。每出一个预览版换版本号与各包;下一个正式版发布时整个改回 None
MINOR = {"ver": "0.2.6.1",
         "files": [("ZIKARON-0.2.6.1-macos-arm64.dmg", "24.2 MB", "dmg"),
                   ("ZIKARON-0.2.6.1-macos-arm64.pkg", "30.3 MB", "pkg"),
                   ("ZIKARON-0.2.6.1-windows-x86_64.msi", "34.7 MB", "msi"),
                   ("ZIKARON-0.2.6.1-windows-x86_64.zip", "38.3 MB", "zip"),
                   ("zikaron-desk_0.2.6.1_amd64.deb", "30.9 MB", "deb"),
                   ("ZIKARON-0.2.6.1-x86_64.AppImage", "29.7 MB", "appimage"),
                   ("zikaron-0.2.6.1-linux-x86_64-musl.tar.gz", "8.8 MB", "srv"),
                   ("zikaron-0.2.6.1-linux-aarch64-musl.tar.gz", "8.1 MB", "srv:aarch64")]}
# 登记合约的已知部署(应用内置,README 与手册附录 A):除 Sepolia 外的六条链同一个地址
MAINNET = ("0x36Ea8A857a5FE813429d4D9947000C644A88809A", "26087229")
SEPOLIA = ("0xC29410B882c4C3b77e33659d2f06ac563e7B08a3", "11715660")
ARB = ("0x36Ea8A857a5FE813429d4D9947000C644A88809A", "511445184")
OP = ("0x36Ea8A857a5FE813429d4D9947000C644A88809A", "157735914")
BASE = os.environ.get("SITE_BASE", "/")              # 站在域名下的根路径,只有 404 页用它
def ver(name):  # 引用带内容指纹,改了就换地址,不吃旧缓存
    data = JS.encode() if name == "site.js" else (HERE / name).read_bytes()
    return f"{name}?v={hashlib.sha1(data).hexdigest()[:8]}"

LANGS = ("zh", "en")
L = "zh"                                   # 正在出的那一语
def t(zh, en): return zh if L == "zh" else en
def root(depth):                           # 到站根(资源住那里)
    return "../" * (depth + (1 if L == "en" else 0))
def home(depth):                           # 到本语的根(页与页之间的链接)
    return "../" * depth
def other(rel, depth):                     # 同一页的另一语
    return root(depth) + ("en/" + rel if L == "zh" else rel)

COPY = ('<svg class="ic-copy" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="5,5 14,5 14,14 5,14 5,5"/><polyline points="2,11 2,2 11,2"/></svg>'
        '<svg class="ic-ok" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="3,8.5 6.5,12 13,4.5"/></svg>')   # 复制之后换成对勾
def cmd(s, block=False):
    s = s.strip("\n") if block else s.strip()
    e = html.escape(s, quote=True)
    return f'<div class="cmd{" block" if block else ""}"><code>{e}</code><button class="cp" type="button" data-copy="{e}" aria-label="{t("复制", "Copy")}" title="{t("复制", "Copy")}">{COPY}</button></div>'

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:ital,wght@0,400..700;1,400..700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@300;400;500;700&display=swap">')

TITLE = ("去中心化法权基础设施", "Decentralized Infrastructure of Right")
def plain(s): return re.sub(r"<[^>]+>", "", s)
def Z(s): return s.replace("Zikaron", '<b class="zk">Zikaron</b>').replace("Galeed", '<b class="zk">Galeed</b>').replace("Eravon", '<b class="zk">Eravon</b>')

# 标签页上的小图标:三块垒起的河石
# 站不留标志:标签页给一个透明的空图标,只剩标题文字
SITE = "https://kaptonia.github.io/"   # 站的公开地址,转发预览图与页面地址要写全
ZPAGES_REL = ("zikaron", "start", "persona", "ledger", "grants", "kits", "verify", "evidence", "keys", "cli", "ai", "alerts")
def card(rel):   # 转发预览图:Zikaron 的页面用河石堆那张,其余用首屏的锚
    z = rel in ("zikaron.html", "use/zikaron.html") or (rel.startswith("docs/dev/") and rel != "docs/dev/index.html" and not rel.startswith("docs/dev/galeed") and not rel.startswith("docs/dev/eravon")) or \
        (rel.startswith("docs/wiki/") and rel[len("docs/wiki/"):-5] in ZPAGES_REL)
    k = {"use/galeed.html": "galeed", "use/eravon.html": "eravon", "galeed.html": "galeed", "eravon.html": "eravon"}.get(rel, "zikaron" if z else "site")   # 产品页与使用页各用自己产品的首图
    return f"{SITE}ill/og/{k}.{L}.jpg"
DESC = ("一组开源的协议与工具:押下的钱由合约看管,争议由双方事先挑定的人裁断,证据由每个人自己留存、任何人都能核验。",
        "A set of open-source protocols and tools: staked money is held by a smart contract, disputes are decided by someone both sides picked beforehand, and evidence is kept by each person and checkable by anyone.")

# 有沙画的页:正文先藏着,等沙画接管(或确定跑不了)再露出,免得先闪一下普通排版的字;脚本没来,三秒后照常显示
WAIT = ";document.documentElement.classList.add('sand-wait');setTimeout(function(){document.documentElement.classList.remove('sand-wait')},3000)"
def head(title, rel, depth, body_cls="", canvas="", desc=None):
    alt = "en" if L == "zh" else "zh"
    d = html.escape(plain(desc or t(*DESC)), quote=True)
    return f"""<!doctype html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>{title}</title>
<meta name="description" content="{d}">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{d}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}{'en/' if L == 'en' else ''}{rel}">
<meta property="og:image" content="{card(rel)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:site_name" content="{t("去中心化法权基础设施", "Decentralized Infrastructure of Right")}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root(depth)}{ver('icon.svg')}" type="image/svg+xml">
<link rel="icon" href="{root(depth)}{ver('favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{root(depth)}{ver('apple-touch-icon.png')}">
<script>document.documentElement.classList.add('js'){WAIT if canvas else ""}</script>
<link rel="alternate" hreflang="{alt}" href="{other(rel, depth)}">
{FONTS}
<link rel="stylesheet" href="{root(depth)}{ver('style.css')}">
</head>
<body class="{body_cls}">
{canvas}"""

def DEV():  # 窄屏上英文只留前一个词,顶栏才放得下
    return t('开发者<span class="xw">指南</span>', 'Developer<span class="xw"> guide</span>')
def ABOUT():  # 窄屏上只留「关于」/About
    return t("关于", "About")

def lang_link(rel, depth):
    o = "en" if L == "zh" else "zh"
    return f'<a class="lang" href="{other(rel, depth)}" lang="{o}" hreflang="{o}">{t("EN", "中文")}</a>'

def top(rel, depth, on="", proj=None):   # proj:在某个产品的介绍页上,「使用」直接打开这个产品的那一栏
    h = home(depth)
    items = (("tools", t("工具", "Tools"), f"{h}index.html#tools"), ("download", t("使用", "Use"), f"{h}use/{proj}.html" if proj else f"{h}use.html"), ("wiki", "Wiki", f"{h}docs/wiki/index.html"), ("dev", DEV(), f"{h}docs/dev/index.html"), ("about", ABOUT(), f"{h}docs/about/index.html"))
    nav = "".join(f'<a href="{u}"{" class=on" if k == on else ""}>{n}</a>' for k, n, u in items)
    return f"""<header class="top"><div class="frame-w">
  <a class="handle" href="{h}index.html">@kaptonia</a>
  <nav class="nav">{nav}{lang_link(rel, depth)}</nav>
</div></header>
"""

def close(depth, scripts=()):   # 页面到最后一页或正文末尾即止,不设页脚
    r = root(depth)
    s = "".join(f'<script src="{r}{ver(x)}" defer></script>' for x in scripts)
    return f"""{s}
</body>
</html>
"""

def lead(s):
    """每段的主句(第一句;若整段只有一句,取到第一个分号)加深,其余是解释;文中有 ‖ 的,加深到 ‖ 为止"""
    if "‖" in s:
        a, b = s.split("‖", 1)
        return f'<span class="lead">{a}</span>{b}'
    dot, semi = (("。", "；") if L == "zh" else (". ", "; "))
    i = s.find(dot)
    if i < 0 or i + len(dot) >= len(s):
        i = s.find(semi)
    if i < 0:
        return f'<span class="lead">{s}</span>'
    i += 1
    return f'<span class="lead">{s[:i]}</span>{s[i:]}'

def cap(cid, pos, inner, cls=""):
    return f'<div class="cap at-{pos}{cls}" data-cap="{cid}">{inner}</div>'

def canvas(page, depth):
    return f'<canvas id="sand" data-page="{page}" data-base="{root(depth)}" aria-hidden="true"></canvas>'

# ───────── 首页 ─────────
HERO = (["在只有国家才有强制执行契约能力的时代，秩序的锚点被国家垄断，人们除了整个接受以外别无选择。",
         "本系统希望成为每个人都可以使用和参与建设的开放秩序市场：在这里与他人达成自由选择的契约，并借助区块链基础设施保证其执行，使每一次建造信任的行为，都被市场认可和定价。"],
        ["For as long as only the state could enforce a contract, the anchor of order was the state’s monopoly, and people had no choice but to accept it whole.",
         "This system sets out to be an open market for order that anyone can use and help build: a place to enter freely chosen contracts with others, to have blockchain infrastructure guarantee their execution, and to see every act of building trust recognized and priced by the market."])
# 九页,每页一件东西(第 7 页是一片流水)
PAGES = [
    ("契约有利于共同和长远的利益，背叛契约却往往意味着短期的好处。如果契约没有保证其强制执行的机制，那么任何大规模、长时间协作都不可能进行下去。",
     "A contract serves shared and long-term interests, while breaking one often pays in the short term. Without a mechanism that guarantees enforcement, no cooperation at scale or over time can be sustained."),
    ("人类社会因此进化出了一种初级担保机制：大规模的有组织暴力，即国家机器。无论何种政治形式，国家从来都是一个终极担保人：它的作用在于强制执行一种公认的规则。",
     "So human societies evolved a rudimentary mechanism of guarantee: organized violence at scale, the machinery of the state. Whatever its political form, the state has always been the guarantor of last resort: its function is to enforce a commonly recognized set of rules."),
    ("公正是国家这一担保组织存在的根本价值。国家因其公正而存在，因其不公而停止存在。因此，认真地制定法律、公平地执行法律，是人类数千年来政治的绝对主题。",
     "Justice is the fundamental value on which the state, as a guarantor, rests. A state exists because it is just, and ceases to exist when it is not. To make law with care and to enforce it fairly has therefore been the overriding theme of politics for thousands of years."),
    ("人们敬畏公正的统治者，他们带来繁荣，因为人们相信规则能被执行而积极地相互合作；人们厌恶腐败的统治者，他们带来萧条和动乱，人们因害怕背叛而不敢再相互合作。",
     "People revere just rulers, who bring prosperity, because those who trust that the rules will be enforced cooperate readily; they detest corrupt rulers, who bring depression and unrest, because those who fear betrayal no longer dare to cooperate."),
    ("然而，背叛带来短期的好处，这对国家也同样成立。当担保人的位置被背叛者占据，社会契约被撕毁，国家便成为赤裸的压迫形式。人们变得不再敢彼此合作，先前的繁荣也往往化为泡影。这件事在人类历史上，曾不断地重复。",
     "Yet betrayal pays in the short term, and that holds for the state as well. When a betrayer takes the guarantor’s seat and the social contract is torn up, the state becomes oppression laid bare. People no longer dare to cooperate, and the prosperity that went before tends to vanish. In human history this has happened again and again."),
    ("区块链的出现创造了崭新的技术可能：人们可以自由结成契约，并以数学保证其得到执行。担保与信任，这一曾经需要大规模有组织暴力的昂贵、稀缺的产品，第一次可以变成一个人人都能触及到的市场。被国家垄断的单一主权，也有了以细分领域形式被个人承担的可能。",
     "The blockchain opens a new technical possibility: people can enter contracts freely and have mathematics guarantee their execution. Guarantee and trust, once a scarce and costly product that took organized violence at scale, can for the first time become a market within everyone’s reach. Sovereignty, once a single whole monopolized by the state, can now be borne by individuals as well, in the form of distinct domains."),
    ("秩序曾经是一座座建起来又倒塌的城堡。而现在，它可以成为一条河流：不同的信任生态在其中像水一样流动。‖人们既可以选择，也可以参与。在这个时代，个人不再是国家的附属物，个人可以真正代替国家。",
     "Order used to be castles that rose and fell one after another. Now it can be a river, in which different ecologies of trust flow like water.‖ People can choose among them, and they can take part. In this age the individual is no longer an appendage of the state; the individual can truly take its place."),
    ("任何秩序或人类产品价值的衡量，在打破了国家捆绑主权的垄断后，将不再以中心化的分配标准为准绳，而是以每个需求者的选择为标准；社会博弈的策略，将从“找到现行分配体制的卡点”，变成“创造他人愿意选择的产物”。",
     "Once the monopoly of bundled sovereignty is broken, the worth of any order, and of anything people make, will be measured no longer by a central standard of allocation but by the choice of each person who needs it; and the strategy of the social game will shift from “finding the chokepoints of the current allocation system” to “making what others are willing to choose”."),
    ("去中心化法权基础设施的形态是开放的。协议标准不只有一个，产品也不只有一种。所有的产品完全开源，任何人可以取用，并做出自己的修改与完善，一切由人们自己去选择。",
     "The Decentralized Infrastructure of Right is open in form. There is more than one protocol standard, and more than one kind of product. Every product is fully open source: anyone may take it, change it and improve it, and everything is left for people to choose."),
]

def index():
    rel = "index.html"
    beats = "".join(
        f'<section class="beat" data-scene="p{i}">{cap(f"p{i}", "L", f"<span class=pno>{i:02d} / {len(PAGES):02d}</span><p>{lead(t(*p))}</p>", " page-cap")}</section>'
        for i, p in enumerate(PAGES, 1))
    go = t("打开 →", "Open →")
    tools = cap("tools", "L", f"""<h2>{t("工具", "Tools")}</h2>
  <div class="tools t4">
    <a class="tool" href="zikaron.html"><b class="zk">Zikaron</b><span>{t("留证基础设施", "Evidence infrastructure")}</span><em>{go}</em></a>
    <a class="tool" href="galeed.html"><b class="zk">Galeed</b><span>{t("契约与仲裁基础设施", "Covenant and arbitration infrastructure")}</span><em>{go}</em></a>
    <a class="tool" href="eravon.html"><b class="zk">Eravon</b><span>{t("托管交易基础设施", "Escrow trade infrastructure")}</span><em>{go}</em></a>
    <div class="tool soon"><b>{t("还有更多", "More to come")}</b></div>
  </div>""")
    rest = cap("rest", "L", f"""<h2>{t("深入了解", "Learn more")}</h2>
  <div class="tools">
    <a class="tool" href="docs/wiki/index.html"><b>Wiki</b><span>{t("原理、概念与常见问题", "Principles, concepts and common questions")}</span><em>{go}</em></a>
    <a class="tool" href="docs/dev/index.html"><b>{t("开发者指南", "Developer guide")}</b><span>{t("校验、法文、命令行与合约", "Verification, law, command line, contract")}</span><em>{go}</em></a>
  </div>""")
    body = f"""<main class="theater">
<section class="beat hero-beat" data-scene="hero">{cap("hero", "L", f'<p class="en" lang="{t("en", "zh")}">{t(TITLE[1], TITLE[0])}</p><h1>{t(*TITLE)}</h1>' + "".join(f'<p class="lede">{x}</p>' for x in t(*HERO)), " hero-cap")}</section>
{beats}
<section class="beat" id="tools" data-scene="tools">{tools}</section>
<section class="beat" data-scene="rest">{rest}</section>
</main>
"""
    return head(t(*TITLE), rel, 0, canvas=canvas("home", 0)) + top(rel, 0) + body + close(0, ("paint.js", "scenes.js", "sand.js", "site.js"))

# ───────── ZIKARON ─────────
# 首屏加三页滚动:每页一件东西;第一项是首屏,其后每项带它那一幕的名字(scenes.js 的 ZIK)
ZPAGES = [
    (("留证基础设施", "Evidence infrastructure"),
     ("去中心化法权体系的通用留证协议。任何人都能通过 Zikaron，创建一个唯一的身份标识并自由地关联互联网身份，以进行自动化的可信性验证；可以把要留住的证据做成可查验的记录，锚在区块链上，争议与判决都以它为证据地基；任何留证条目，都可以登记为他人可查验的授权。",
      "The general evidence protocol of the Decentralized Infrastructure of Right. With Zikaron, anyone can create a unique identity and freely link their internet identities to it, for automatic verification of trustworthiness; can turn the evidence they want kept into a record that others can check, anchored on a blockchain, on which disputes and rulings rest as their ground of evidence; and any record can be registered as a grant that others can check.")),
    ("zid", ("身份可信关联", "Trusted identity links"),
     ("建立一个唯一的互联网身份标识，关联任何平台账号，或签入与这个身份相关联的私钥地址。任何人只凭链上信息，就可以读出核对，自动进行身份的可信性验证，从而使得身份成为存储互联网信任资本的金库。",
      "Set up one unique identity for the internet, link any platform account to it, or sign in the private-key addresses tied to this identity. From on-chain information alone, anyone can read it out and check it, verifying the identity automatically, so that the identity becomes a vault that stores trust capital on the internet.")),
    ("z3", ("存证与验证", "Evidence and verification"),
     ("链下的交付物、往来沟通、履约承诺，在交付那一刻就可以通过 Zikaron 做成记录包留证，不等争议发生。当争议进入托管时，当事人能够提交早已锚上链的记录包与时间锚点，供仲裁者核验和权衡证据。事后补造的伪证，因此无法混入决策。",
      "Deliverables, correspondence and commitments made off chain can be recorded with Zikaron and packed into a record kit at the moment of delivery, before any dispute arises. When a dispute reaches escrow, the parties can submit record kits anchored long before, together with their time anchors, for the arbiter to verify and weigh. Evidence fabricated after the fact therefore cannot find its way into the decision.")),
    ("z2", ("创作与授权", "Creation and grants"),
     ("创作者把作品的内容摘要记进 Zikaron 账本，版本迭代就是一条接一条的创作过程记录；向他人授权时，登记授权的对象、摘要和条款。买方、平台或与创作权相关的仲裁者，也可以通过 Zikaron 核对创作权与授权的有效性。适用于一切数字内容的留证与授权。",
      "A creator records the content digest of a work in a Zikaron ledger, and each new version adds one more entry to the record of how it was made; to grant rights to someone, the creator registers the grantee, the digest and the terms. Buyers, platforms, and arbiters hearing questions of authorship can check through Zikaron who made a work and whether a grant is valid. It serves digital content of every kind, for keeping evidence and for granting rights.")),
]
# 词源:点开才出现;只贴经文(约书亚记 4:4–7)
SCRIPTURE = ("约书亚召集了他从以色列人中选出的十二个人，每支派一人，对他们说：“你们走到你们神耶和华的约柜前，进入约旦河中间。每个人要按以色列支派的数目，扛一块石头在肩上，作为你们中间的记号。日后，当你们的子孙问你们‘这些石头是什么意思’时，你们就告诉他们：‘因为约旦河的水在耶和华的约柜前断流了；约柜过约旦河的时候，约旦河的水就断流了。’这些石头要给以色列人作永远的纪念。”",
             "Joshua summoned the twelve men he had picked from the people of Israel, one man from each tribe, and said to them: “Pass on before the ark of the LORD your God into the midst of the Jordan, and let each of you take up a stone upon his shoulder, as many as the tribes of Israel, that it may be a sign among you. In time to come, when your children ask you, ‘What do these stones mean to you?’, you shall tell them: ‘The waters of the Jordan were cut off before the ark of the covenant of the LORD; when it passed through the Jordan, the waters of the Jordan were cut off.’ And these stones shall be a memorial for the people of Israel for ever.”")
GLOSS = ("名词,阳性:纪念,纪念物,使人记起的记号;现代希伯来语里也指「记忆」。",
         "Noun, masculine: a memorial, a remembrance, a sign that calls something to mind; in modern Hebrew also “memory”.")

# ───────── GALEED ─────────
GPAGES = [
    (("契约与仲裁基础设施", "Covenant and arbitration infrastructure"),
     ("去中心化法权体系的独立仲裁与执行协议。任何需要第三方判断、判断之后还要结果落地的约定，都可以接进 Galeed：执行交给区块链上的无主场所，判断交给当事人亲自挑选的判官，记录交给判官名下只增不改的账本；规则、判断与记录各有主人，主权始终在参与者手里。",
      "The independent arbitration and enforcement protocol of the Decentralized Infrastructure of Right. Any agreement that needs a third party to judge it, and needs that judgment carried out afterwards, can be brought into Galeed: enforcement goes to an ownerless venue on the blockchain, judgment to a judge the parties choose themselves, and the record to a ledger in the judge’s name that only ever grows; rules, judgments and records each have their own keeper, and sovereignty stays with the participants.")),
    ("g1", ("判官与账本", "Judges and ledgers"),
     ("判官事前公布自己的约法，也就是一份双方都能接受的判案标准。纠纷发生时，判官依约法与实际情况选定一档结局，用自己的私钥亲自发出判决。公布过的约法、作出的判决、退出的案子，都写进判官的账本，哈希摘要登记在链上，任何人都可以核对。",
      "A judge publishes a covenant in advance: a standard for deciding cases that both sides can accept. When a dispute arises, the judge chooses one of the outcomes according to the covenant and the facts, and issues the ruling personally with their own private key. Every covenant published, every ruling made and every case withdrawn from goes into the judge’s ledger, whose hash digests are registered on chain for anyone to check.")),
    ("g2", ("行会与担保", "Guilds and surety"),
     ("由于区块链上可以很容易刷出记录，人们选择判官，主要依靠判官自愿结成的行会。行会审查并担保成员，公布名单与共同约法；受理当事人的投诉，处分与除名都公开上链。行会之间彼此竞争，由谁来担保判断自己案件的判官，由当事人自己决定。",
      "Track records are easy to inflate on a blockchain, so people choose judges mainly through the guilds that judges form of their own accord. A guild vets and vouches for its members and publishes its roster and a shared covenant; it hears complaints from the parties, and every sanction and expulsion is published on chain. Guilds compete with one another, and the parties decide for themselves who vouches for the judge of their case.")),
    ("g3", ("场所与执行", "Venues and enforcement"),
     ("场所是一份区块链上的无主合约，事先写明结局分几档、每一档怎样兑现。当事人把要托付的资金放进场所，判官选定一档，场所随即照这一档执行，签约时读到的规则就是结案时执行的规则。任何行业的人，都可以按照 Galeed 的接口标准，为自己熟悉的场景设计一套场所。",
      "A venue is an ownerless contract on the blockchain that states in advance how many outcomes there are and how each one is carried out. The parties place the funds they entrust in the venue, the judge chooses an outcome, and the venue carries it out at once; the rules read at signing are the rules carried out at the close. People in any trade can design a venue for the situations they know, following the Galeed interface standard.")),
    ("g4", ("验证人与现场", "Verifiers in the field"),
     ("验证人把现实世界里的事实带进案子。货在不在仓库，工程做到了哪一步，这些判断要到现场才能作出；验证人受判官派遣，调动人手前往，出示一张带码的通行单，当事人当场就能核验它出自哪位判官的有效派遣。查验之后写一份签名的报告，现场材料逐件加密交给判官；被拒之门外时，签发的拦阻记录同样是证据。",
      "Verifiers bring facts from the physical world into a case. Whether the goods are in the warehouse, how far a building job has come: such judgments are made on site. A verifier is dispatched by a judge, sends people out and shows a pass bearing a code, which the parties can check on the spot to see which judge’s valid dispatch it comes from. After the inspection the verifier writes a signed report and sends the site materials to the judge, each one encrypted; when turned away at the door, the verifier signs a record of the refusal, and that too is evidence.")),
    ("g5", ("信任的复利", "Compounding trust"),
     ("信任由行为积累。每一版约法、每一份按时作出并写清理由的判决、每一件如约了结的案子，都记在一个互联网身份名下的账本里，走到哪里带到哪里。记录越可靠，越容易被再次选中，被选中又带来新的履约机会，这就是信任的复利；失信的代价落在信任的本金上，一次违约永久留在账本里。想要重来，只能放弃整个身份。",
      "Trust is built by conduct. Every version of a covenant, every ruling made on time with its reasons written out, every case closed as agreed is recorded in a ledger under one internet identity, and goes wherever that identity goes. The more reliable the record, the more readily it is chosen again, and each choice brings a new chance to perform: this is trust compounding. The cost of breaking faith falls on the principal of trust itself, for a single breach stays in the ledger for good. To start over, one has to give up the whole identity.")),
]
GSCRIPTURE = [("拉班对雅各说：“来吧，我们两人立约，作你我之间的见证。”雅各就拿一块石头，立作柱子，又对他的族人说：“你们去收集石头。”他们便把石头堆成一堆，大家在石堆旁一同吃饭。拉班称这石堆为伊迦尔撒哈杜他，雅各称它为迦累得。拉班说：“今日这石堆就是你我之间的见证。”所以这地方名叫迦累得，又叫米斯巴，因为他说：“我们彼此分开以后，愿耶和华在你我之间鉴察。”",
               "Laban said to Jacob: “Come now, let us make a covenant, you and I, and let it be a witness between you and me.” So Jacob took a stone and set it up as a pillar, and he said to his kinsmen, “Gather stones.” They took stones and made a heap, and they ate there beside the heap. Laban called it Jegar-sahadutha, but Jacob called it Galeed. Laban said, “This heap is a witness between you and me today.” Therefore it was named Galeed, and also Mizpah, for he said, “The LORD watch between you and me, when we are apart from one another.”")]
GGLOSS = ("专有名词，由「石堆」与「见证」二词合成，意为「见证之堆」；亚兰语的同义说法是伊迦尔撒哈杜他。",
          "Proper noun, from the words for “heap” and “witness”: the heap of witness; its Aramaic counterpart is Jegar-sahadutha.")

# ───────── ERAVON ─────────
EPAGES = [
    (("托管交易基础设施", "Escrow trade infrastructure"),
     ("去中心化法权体系的托管交易协议。作为一个符合 Galeed 接口的场所，任何人都能通过 Eravon 开出付款链接，买家的货款存进这笔订单自己的无主合约，交付、确认与退款都照条款在链上推进；双方有分歧时，由条款里写明的判官作出判决，合约照判决把资金分给各方。",
      "The escrow trade protocol of the Decentralized Infrastructure of Right. A venue that follows the Galeed interface, Eravon lets anyone issue a payment link: the buyer’s payment goes into an ownerless contract belonging to that order alone, and delivery, confirmation and refunds proceed on chain by the terms; when the two sides disagree, the judge named in the terms issues a ruling, and the contract divides the funds among the parties accordingly.")),
    ("e1", ("商品与交易", "Goods and trade"),
     ("卖家写好商品的条款，挑出几位候选判官或行会，把这一版发上链上的公告板，就得到一条付款链接与其二维码。链接只是指向这条链上记录的指针，买家读到的条款与卖家发布的条款字节相同。改条款即发布新版本，已发出的链接在到期前照常可以下单。",
      "A seller writes the terms of an item, picks a few candidate judges or guilds and posts this version to a board on chain, which yields a payment link and its QR code. The link is only a pointer to that record on chain, so the terms the buyer reads match the terms the seller published byte for byte. Changing the terms publishes a new version, and links already sent keep taking orders until they expire.")),
    ("e2", ("一单一合约", "One order, one contract"),
     ("每一笔订单都是 Eravon 标准合约的一个实例，买家的货款直接付到这一单自己的地址，各单资金互不相混。逻辑合约无主，没有管理员，也没有任何特权地址；条款、商品说明与判官的报价在签约时冻结。开案时卖家的押金锁进这一单，买家收货后确认放款，或在确认期内申请退款。",
      "Every order is an instance of the Eravon standard contract, and the buyer pays straight to that order’s own address, so the funds of each order stay apart. The logic contract has no owner, no administrator and no privileged address of any kind; the terms, the item description and the judge’s quote are frozen at signing. When the case opens, the seller’s deposit is locked into the order; after receiving the goods, the buyer confirms and releases the payment, or asks for a refund within the confirmation period.")),
    ("e3", ("争议与判决", "Disputes and rulings"),
     ("买家在确认期内申请退款，判官在条款写定的全部退款档位里作出判决，合约照这一档把货款、押金与费用分给各方。争议中，卖家可以发出一份和解要约，买家签名即可了结；证据加密交给判官，链上只记清单的哈希摘要。结案之后，案件卷宗与对账单都可以导出，每一笔交易都与链上逐笔核对。",
      "When the buyer asks for a refund within the confirmation period, the judge rules among all the refund tiers written in the terms, and the contract divides the payment, the deposit and the fees by that tier. During a dispute the seller can make a settlement offer, which the buyer accepts by signing; evidence goes to the judge encrypted, and the chain records only the hash digest of its manifest. After the case closes, the case dossier and the statement can be exported, with every transaction checked against the chain one by one.")),
]
ESCRIPTURE = [("犹大说：“我从羊群里取一只山羊羔给你。”她说：“在你送来以前，你愿意先给我一个当头吗？”他说：“我给你什么当头呢？”她说：“你的印、你的带子和你手里的杖。”犹大就给了她。",
               "Judah said, “I will send you a young goat from the flock.” She said, “Will you give me a pledge until you send it?” He said, “What pledge shall I give you?” She said, “Your seal, your cord and the staff in your hand.” And he gave them to her."),
              ("……大约过了三个月，有人告诉犹大说：“你的儿媳妇她玛不守妇道，并且怀孕了。”犹大说：“把她拉出来烧死！”他们正要把她拉出来，她请人带口信给他公公，说：“这些东西的主人使我怀了孕，请你看这印、印带和杖是谁的？”犹大认出是自己的东西，就说：“她比我更有理，因为我没有让示拉娶她。”",
               "… About three months later Judah was told, “Tamar your daughter-in-law has been unfaithful, and she is with child.” Judah said, “Bring her out and let her be burned!” As she was being brought out, she sent word to her father-in-law: “I am with child by the man to whom these belong. Look closely: whose are these, the seal, the cord and the staff?” Judah recognized them and said, “She is more in the right than I, because I did not give her to my son Shelah.”")]
EGLOSS = ("名词，阳性：当头，交到对方手里、日后凭以兑现的信物；现代希伯来语里也指订金。",
          "Noun, masculine: a pledge, a token handed over to be redeemed later; in modern Hebrew also a deposit.")

# 三个产品的介绍页同一个样子:首屏(字标、副题、正文、小字、词源)、几页一件东西、末页三张卡片;词源点开才出现
PRODUCTS = {
    "zikaron": {"name": "Zikaron", "pages": ZPAGES, "hero": "zhero", "end": "zend",
                "he": "זִכָּרוֹן", "tr": "zikkārôn", "gloss": GLOSS, "scripture": [SCRIPTURE], "cite": ("约书亚记 4:4–7", "Joshua 4:4–7"),
                "cards": ((("使用", "Use"), "use/zikaron.html"), (("Wiki", "Wiki"), "docs/wiki/zikaron.html"), (("开发者指南", "Developer guide"), "docs/dev/index.html#map"))},
    "galeed": {"name": "Galeed", "pages": GPAGES, "hero": "ghero", "end": "gend",
               "he": "גַּלְעֵד", "tr": "gal‘ēd", "gloss": GGLOSS, "scripture": GSCRIPTURE, "cite": ("创世记 31:44–49", "Genesis 31:44–49"),
               "cards": ((("使用", "Use"), "use/galeed.html"), (("Wiki", "Wiki"), "docs/wiki/galeed.html"), (("开发者指南", "Developer guide"), "docs/dev/index.html#galeed"))},
    "eravon": {"name": "Eravon", "pages": EPAGES, "hero": "ehero", "end": "eend",
               "he": "עֵרָבוֹן", "tr": "‘ērābôn", "gloss": EGLOSS, "scripture": ESCRIPTURE, "cite": ("创世记 38:17–18，24–26", "Genesis 38:17–18, 24–26"),
               "cards": ((("使用", "Use"), "use/eravon.html"), (("Wiki", "Wiki"), "docs/wiki/eravon.html"), (("开发者指南", "Developer guide"), "docs/dev/index.html#eravon"))},
}

def product(key):
    P = PRODUCTS[key]; rel = f"{key}.html"; pages = P["pages"]
    n = len(pages) - 1   # 首屏不标页码,后面几页从 01 数起
    beats = "".join(
        f'<section class="beat" data-scene="{sc}">{cap(sc, "L", f"<span class=pno>{i:02d} / {n:02d}</span><h2>{t(*h)}</h2><p>{lead(Z(t(*s)))}</p>", " page-cap")}</section>'
        for i, (sc, h, s) in enumerate(pages[1:], 1))
    h, s = pages[0]
    hero = cap(P["hero"], "L", f"""<h1 class="pname"><span class="zk">{P["name"]}</span></h1>
    <p class="tag">{t(*h)}</p>
    <p>{lead(Z(t(*s)))}</p>
    <p class="net">{t("默认部署于以太坊主网", "Deployed on Ethereum mainnet by default")}</p>
    <a class="etym" href="#etym" data-etym>{t("词源", "Etymology")}</a>""", " page-cap zcap")
    verses = "".join(f'\n    <p class="scripture">{t(*v)}</p>' for v in P["scripture"])
    etym = cap("etym", "T", f"""<div class="heword"><span class="he" lang="he" dir="rtl">{P["he"]}</span><span class="gloss"><i>{P["tr"]}</i><br>{t(*P["gloss"])}</span></div>{verses}
    <p class="cite">{t(*P["cite"])}</p>""", " etym-cap")
    go = t("打开 →", "Open →")
    cards = "".join(f'\n    <a class="tool" href="{u}"><b>{t(*lb)}</b><em>{go}</em></a>' for lb, u in P["cards"])
    end = cap(P["end"], "T", f"""<div class="tools t3">{cards}
  </div>""", " end-cap")
    # 介绍几页之后直接是末页
    body = f"""<main class="theater">
<section class="beat" data-scene="{P["hero"]}">{hero}{etym}</section>
{beats}
<section class="beat" data-scene="{P["end"]}">{end}</section>
</main>
"""
    return head(f"{P['name']} · {t(*TITLE)}", rel, 0, canvas=canvas(key, 0), desc=t(*pages[0][1])) + top(rel, 0, "tools", key) + body + close(0, ("paint.js", "scenes.js", "sand.js", "site.js"))

# ───────── 使用:每个产品一个选项卡(Zikaron、Eravon) ─────────
# 发布包里的名字,照当前版本的实物核对
APP = "Zikaron"                 # 应用名;macOS 上是 Zikaron.app(发布文件名仍以 ZIKARON- 起头)
SIGNER = "Kaptonia"             # macOS 发布包签名证书的 CN(自签,未经 Apple 公证);Windows 与 Linux 的包不签名
CERT = "a6ddc371e855197c5021ef44ab0802749cda318bc12d0138ccac9f46a4d46905"   # 这张证书的 SHA-256 指纹(DER)
CERT_TO = "2036-09-23"          # 证书有效期至
ARROW = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 2.5v8M4.5 7 8 10.5 11.5 7M3 13.5h10"/></svg>'
FILEICON = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 13h6M9 16.5h4"/></svg>'
def anchor(u):   # 这个文件的指纹上链的那笔交易;没有时写一道横线
    lab = t("Zikaron 证明", "Zikaron record")   # 窄屏上这一格换到文件名下面,前面带上栏名
    if not u: return f'<span class="an dim" data-l="{lab}">—</span>'
    h = u.rstrip("/").rsplit("/", 1)[-1]
    return f'<span class="an" data-l="{lab}"><a href="{u}">{h[:8]}…{h[-6:]}</a></span>'
def kind(k):   # 种类的说法:(类型, 小注, 挑这个包时的说法)
    return {"dmg": (t("磁盘映像", "Disk image"), "Apple 芯片" if L == "zh" else "Apple silicon", t(".dmg 磁盘映像", ".dmg disk image")),
            "pkg": (t("安装包", "Installer"), "Apple 芯片" if L == "zh" else "Apple silicon", t(".pkg 安装包,连同命令行", ".pkg installer, with the command line")),
            "msi": (t("安装包", "Installer"), "x86_64", t(".msi 安装包,连同命令行", ".msi installer, with the command line")),
            "zip": (t("压缩包", "Zip archive"), "x86_64", t(".zip 压缩包,解压即用", ".zip archive, unzip and run")),
            "deb": (t("软件包", "Package"), "x86_64", t(".deb 软件包,连同命令行", ".deb package, with the command line")),
            "appimage": ("AppImage", "x86_64", t("AppImage,不用安装", "AppImage, no install")),
            "srv": (t("服务器包", "Server package"), "x86_64", t("服务器包,只有命令行", "Server package, command line only")),
            "srv:aarch64": (t("服务器包", "Server package"), "aarch64", t("服务器包,只有命令行", "Server package, command line only")),
            "apk": ("APK", "arm64", t("APK 安装包", "APK package")),
            "src": (t("源码", "Source"), "tar.gz", t("源码包", "Source archive"))}[k]
# 各系统的标志,只用图形,不带字(苹果与企鹅取自 Simple Icons,CC0;视窗是四块方格;安卓画一部手机)
PICON = {"macos": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/></svg>',
         "windows": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 2h9.5v9.5H2zM12.5 2H22v9.5h-9.5zM2 12.5h9.5V22H2zM12.5 12.5H22V22h-9.5z"/></svg>',
         "linux": '<svg viewBox="0 0 24 24" aria-hidden="true" class="tux"><path d="M12.504 0c-.155 0-.315.008-.48.021-4.226.333-3.105 4.807-3.17 6.298-.076 1.092-.3 1.953-1.05 3.02-.885 1.051-2.127 2.75-2.716 4.521-.278.832-.41 1.684-.287 2.489a.424.424 0 00-.11.135c-.26.268-.45.6-.663.839-.199.199-.485.267-.797.4-.313.136-.658.269-.864.68-.09.189-.136.394-.132.602 0 .199.027.4.055.536.058.399.116.728.04.97-.249.68-.28 1.145-.106 1.484.174.334.535.47.94.601.81.2 1.91.135 2.774.6.926.466 1.866.67 2.616.47.526-.116.97-.464 1.208-.946.587-.003 1.23-.269 2.26-.334.699-.058 1.574.267 2.577.2.025.134.063.198.114.333l.003.003c.391.778 1.113 1.132 1.884 1.071.771-.06 1.592-.536 2.257-1.306.631-.765 1.683-1.084 2.378-1.503.348-.199.629-.469.649-.853.023-.4-.2-.811-.714-1.376v-.097l-.003-.003c-.17-.2-.25-.535-.338-.926-.085-.401-.182-.786-.492-1.046h-.003c-.059-.054-.123-.067-.188-.135a.357.357 0 00-.19-.064c.431-1.278.264-2.55-.173-3.694-.533-1.41-1.465-2.638-2.175-3.483-.796-1.005-1.576-1.957-1.56-3.368.026-2.152.236-6.133-3.544-6.139zm.529 3.405h.013c.213 0 .396.062.584.198.19.135.33.332.438.533.105.259.158.459.166.724 0-.02.006-.04.006-.06v.105a.086.086 0 01-.004-.021l-.004-.024a1.807 1.807 0 01-.15.706.953.953 0 01-.213.335.71.71 0 00-.088-.042c-.104-.045-.198-.064-.284-.133a1.312 1.312 0 00-.22-.066c.05-.06.146-.133.183-.198.053-.128.082-.264.088-.402v-.02a1.21 1.21 0 00-.061-.4c-.045-.134-.101-.2-.183-.333-.084-.066-.167-.132-.267-.132h-.016c-.093 0-.176.03-.262.132a.8.8 0 00-.205.334 1.18 1.18 0 00-.09.4v.019c.002.089.008.179.02.267-.193-.067-.438-.135-.607-.202a1.635 1.635 0 01-.018-.2v-.02a1.772 1.772 0 01.15-.768c.082-.22.232-.406.43-.533a.985.985 0 01.594-.2zm-2.962.059h.036c.142 0 .27.048.399.135.146.129.264.288.344.465.09.199.14.4.153.667v.004c.007.134.006.2-.002.266v.08c-.03.007-.056.018-.083.024-.152.055-.274.135-.393.2.012-.09.013-.18.003-.267v-.015c-.012-.133-.04-.2-.082-.333a.613.613 0 00-.166-.267.248.248 0 00-.183-.064h-.021c-.071.006-.13.04-.186.132a.552.552 0 00-.12.27.944.944 0 00-.023.33v.015c.012.135.037.2.08.334.046.134.098.2.166.268.01.009.02.018.034.024-.07.057-.117.07-.176.136a.304.304 0 01-.131.068 2.62 2.62 0 01-.275-.402 1.772 1.772 0 01-.155-.667 1.759 1.759 0 01.08-.668 1.43 1.43 0 01.283-.535c.128-.133.26-.2.418-.2zm1.37 1.706c.332 0 .733.065 1.216.399.293.2.523.269 1.052.468h.003c.255.136.405.266.478.399v-.131a.571.571 0 01.016.47c-.123.31-.516.643-1.063.842v.002c-.268.135-.501.333-.775.465-.276.135-.588.292-1.012.267a1.139 1.139 0 01-.448-.067 3.566 3.566 0 01-.322-.198c-.195-.135-.363-.332-.612-.465v-.005h-.005c-.4-.246-.616-.512-.686-.71-.07-.268-.005-.47.193-.6.224-.135.38-.271.483-.336.104-.074.143-.102.176-.131h.002v-.003c.169-.202.436-.47.839-.601.139-.036.294-.065.466-.065zm2.8 2.142c.358 1.417 1.196 3.475 1.735 4.473.286.534.855 1.659 1.102 3.024.156-.005.33.018.513.064.646-1.671-.546-3.467-1.089-3.966-.22-.2-.232-.335-.123-.335.59.534 1.365 1.572 1.646 2.757.13.535.16 1.104.021 1.67.067.028.135.06.205.067 1.032.534 1.413.938 1.23 1.537v-.043c-.06-.003-.12 0-.18 0h-.016c.151-.467-.182-.825-1.065-1.224-.915-.4-1.646-.336-1.77.465-.008.043-.013.066-.018.135-.068.023-.139.053-.209.064-.43.268-.662.669-.793 1.187-.13.533-.17 1.156-.205 1.869v.003c-.02.334-.17.838-.319 1.35-1.5 1.072-3.58 1.538-5.348.334a2.645 2.645 0 00-.402-.533 1.45 1.45 0 00-.275-.333c.182 0 .338-.03.465-.067a.615.615 0 00.314-.334c.108-.267 0-.697-.345-1.163-.345-.467-.931-.995-1.788-1.521-.63-.4-.986-.87-1.15-1.396-.165-.534-.143-1.085-.015-1.645.245-1.07.873-2.11 1.274-2.763.107-.065.037.135-.408.974-.396.751-1.14 2.497-.122 3.854a8.123 8.123 0 01.647-2.876c.564-1.278 1.743-3.504 1.836-5.268.048.036.217.135.289.202.218.133.38.333.59.465.21.201.477.335.876.335.039.003.075.006.11.006.412 0 .73-.134.997-.268.29-.134.52-.334.74-.4h.005c.467-.135.835-.402 1.044-.7zm2.185 8.958c.037.6.343 1.245.882 1.377.588.134 1.434-.333 1.791-.765l.211-.01c.315-.007.577.01.847.268l.003.003c.208.199.305.53.391.876.085.4.154.78.409 1.066.486.527.645.906.636 1.14l.003-.007v.018l-.003-.012c-.015.262-.185.396-.498.595-.63.401-1.746.712-2.457 1.57-.618.737-1.37 1.14-2.036 1.191-.664.053-1.237-.2-1.574-.898l-.005-.003c-.21-.4-.12-1.025.056-1.69.176-.668.428-1.344.463-1.897.037-.714.076-1.335.195-1.814.12-.465.308-.797.641-.984l.045-.022zm-10.814.049h.01c.053 0 .105.005.157.014.376.055.706.333 1.023.752l.91 1.664.003.003c.243.533.754 1.064 1.189 1.637.434.598.77 1.131.729 1.57v.006c-.057.744-.48 1.148-1.125 1.294-.645.135-1.52.002-2.395-.464-.968-.536-2.118-.469-2.857-.602-.369-.066-.61-.2-.723-.4-.11-.2-.113-.602.123-1.23v-.004l.002-.003c.117-.334.03-.752-.027-1.118-.055-.401-.083-.71.043-.94.16-.334.396-.4.69-.533.294-.135.64-.202.915-.47h.002v-.002c.256-.268.445-.601.668-.838.19-.201.38-.336.663-.336zm7.159-9.074c-.435.201-.945.535-1.488.535-.542 0-.97-.267-1.28-.466-.154-.134-.28-.268-.373-.335-.164-.134-.144-.333-.074-.333.109.016.129.134.199.2.096.066.215.2.36.333.292.2.68.467 1.167.467.485 0 1.053-.267 1.398-.466.195-.135.445-.334.648-.467.156-.136.149-.267.279-.267.128.016.034.134-.147.332a8.097 8.097 0 01-.69.468zm-1.082-1.583V5.64c-.006-.02.013-.042.029-.05.074-.043.18-.027.26.004.063 0 .16.067.15.135-.006.049-.085.066-.135.066-.055 0-.092-.043-.141-.068-.052-.018-.146-.008-.163-.065zm-.551 0c-.02.058-.113.049-.166.066-.047.025-.086.068-.14.068-.05 0-.13-.02-.136-.068-.01-.066.088-.133.15-.133.08-.031.184-.047.259-.005.019.009.036.03.03.05v.02h.003z"/></svg>',
         "android": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill-rule="evenodd" d="M8 1.5h8A2.5 2.5 0 0 1 18.5 4v16a2.5 2.5 0 0 1-2.5 2.5H8A2.5 2.5 0 0 1 5.5 20V4A2.5 2.5 0 0 1 8 1.5zM7.5 4.5v13.5h9V4.5zM10.6 19.4h2.8a.7.7 0 0 1 0 1.4h-2.8a.7.7 0 0 1 0-1.4z"/></svg>'}
PNAME = {"macos": "macOS", "windows": "Windows", "linux": "Linux", "android": "Android"}
def plat(k):   # 每种包属于哪个系统;源码包各系统都列
    return {"dmg": "macos", "pkg": "macos", "msi": "windows", "zip": "windows", "deb": "linux", "appimage": "linux", "srv": "linux", "srv:aarch64": "linux", "apk": "android"}.get(k)
# ERAVON 的发布物,照 v0.1.7 的发布清单 SHA256SUMS.txt 与实物抄录;macOS 的应用与 dmg 用的是同一张 Kaptonia 自签证书
# 十个包、zip 里的两个程序、发布清单与公开仓的提交,十四条记录同在一笔交易里上链(主网第 26741839 块)
EVER = "0.1.7"
EAPP = "Eravon"                 # macOS 上是 Eravon.app;Linux 的窗口程序是 eravon-app,命令行是 eravon;Windows 的命令行是 eravon-cli.exe
EDIR = "ERAVON"                 # 本机数据目录名照旧
E_ANCHOR_TX = "https://etherscan.io/tx/0xb3a0788e0bd3a753c04874750301801f184ed5044c234390259934a5f7726540"
EAPK = f"ERAVON-{EVER}-android-arm64.apk"
EFILES = [(f"ERAVON-{EVER}-macos-arm64.dmg", "83.5 MB", "76ab2682e8dba503b00dc0d8a7bf82fff926c4088ebdbb523055d3ffe1bf5af8", "dmg", E_ANCHOR_TX),
          (f"ERAVON-{EVER}-macos-arm64.pkg", "114.4 MB", "833316e9f26b9241b5821ec3ce904b094377bcb14d49cf3523b6759dedbfff6c", "pkg", E_ANCHOR_TX),
          (f"ERAVON-{EVER}-windows-x86_64.msi", "80.1 MB", "b20672957d90a36b11cc317839171195fa5e912b0dbbe4612c8df733b40457f5", "msi", E_ANCHOR_TX),
          (f"ERAVON-{EVER}-windows-x86_64.zip", "90.1 MB", "94248bacf6ed4a84c4acc06a0d9b13b540ff1147a3acdcbd915d911f8cde5340", "zip", E_ANCHOR_TX),
          (f"eravon-app_{EVER}_amd64.deb", "82.5 MB", "493c25af887dbd9928f1556e10ca2eec54f66b89e1de96bea1de76f089173da1", "deb", E_ANCHOR_TX),
          (f"ERAVON-{EVER}-x86_64.AppImage", "78.0 MB", "791b16e9f5615c7b5a4c1eda8121e72caa4cf828247cec87c5209ff696b23bc8", "appimage", E_ANCHOR_TX),
          (f"eravon-{EVER}-linux-x86_64-musl.tar.gz", "28.7 MB", "a25b110a09f2a5a70a1313effb1ce5d160330a892a48bec3b01e89befcc5cc03", "srv", E_ANCHOR_TX),
          (f"eravon-{EVER}-linux-aarch64-musl.tar.gz", "27.3 MB", "c38730c008160a427c1eda926cc829ab2edecafd6f0f38c332adc72f24169a1b", "srv:aarch64", E_ANCHOR_TX),
          (EAPK, "100.7 MB", "f52426c882ca2f454a23af70cb29488a8fc79c8cdd211ad70a1dbc2e8d939cac", "apk", E_ANCHOR_TX),
          (f"eravon-{EVER}-src.tar.gz", "23.3 MB", "0cc73eb58ace620ba81208a00672278c03dc9055c43a8214c4f15ea7d2872dda", "src", E_ANCHOR_TX)]
EMINOR = {"ver": "0.1.7.1",
          "files": [("ERAVON-0.1.7.1-macos-arm64.dmg", "85.0 MB", "dmg"),
                    ("ERAVON-0.1.7.1-macos-arm64.pkg", "116.5 MB", "pkg"),
                    ("ERAVON-0.1.7.1-windows-x86_64.msi", "81.2 MB", "msi"),
                    ("ERAVON-0.1.7.1-windows-x86_64.zip", "91.5 MB", "zip"),
                    ("eravon-app_0.1.7.1_amd64.deb", "84.0 MB", "deb"),
                    ("ERAVON-0.1.7.1-x86_64.AppImage", "79.4 MB", "appimage"),
                    ("eravon-0.1.7.1-linux-x86_64-musl.tar.gz", "29.4 MB", "srv"),
                    ("eravon-0.1.7.1-linux-aarch64-musl.tar.gz", "28.0 MB", "srv:aarch64")]}
E_APK_CERT = "e4b071b90a428fd9fefead645897279fb16ac514eafdb8921bf7763252065f5d"   # 安卓 APK 签名证书的 SHA-256,Zikaron 与 Eravon 同一张(apksigner verify --print-certs 所印)
# GALEED 的发布物,照 v0.1.6 的发布清单 SHA256SUMS.txt 与实物抄录;macOS 的应用与 dmg 也用这张 Kaptonia 自签证书
# 九个包、zip 里的两个程序、发布清单与公开仓的提交,十三条记录同在一笔交易里上链(主网第 26748846 块)
GVER = "0.1.6"
GAPP = "Galeed"                 # macOS 上是 Galeed.app;Linux 的窗口程序是 galeed-desk,命令行是 galeed
G_ANCHOR_TX = "https://etherscan.io/tx/0xaab2768a86bb051f5c4a244375d9bc7b5ec4da4fcbae714c61b93703e9427813"
GFILES = [(f"GALEED-{GVER}-macos-arm64.dmg", "35.8 MB", "b007d66a1230d035ca1f369fabab1754622209b648689f45b872e6e2453b01a7", "dmg", G_ANCHOR_TX),
          (f"GALEED-{GVER}-macos-arm64.pkg", "45.2 MB", "67153931a8720ff6bd7e2cebd3c537915e1178a5168b2a8c7a25db878e8a085b", "pkg", G_ANCHOR_TX),
          (f"GALEED-{GVER}-windows-x86_64.msi", "44.6 MB", "2313c6ce125b7a7f23cbc73c9afc0aaff36efd5d2cc47c26fe58d5feddc0eeb3", "msi", G_ANCHOR_TX),
          (f"GALEED-{GVER}-windows-x86_64.zip", "50.4 MB", "97b37ec0e432d746c1a3727546d6dfb7f56b41d0ac90bb8821f611b2daf1b3b3", "zip", G_ANCHOR_TX),
          (f"galeed-desk_{GVER}_amd64.deb", "42.6 MB", "4b5f8d337f62606b888969b7094578a88720e396cb5ffe2f0c090442de62630c", "deb", G_ANCHOR_TX),
          (f"GALEED-{GVER}-x86_64.AppImage", "40.5 MB", "615a63db2d41532efc87372a9093771616c378947ab13371fded859f16cc5033", "appimage", G_ANCHOR_TX),
          (f"galeed-{GVER}-linux-x86_64-musl.tar.gz", "13.5 MB", "c063957da51496c1c93ca64d2533154138d5dc706bcc6c9cb51922c59dc23573", "srv", G_ANCHOR_TX),
          (f"galeed-{GVER}-linux-aarch64-musl.tar.gz", "12.3 MB", "08184124edfe44255d2e6e947a3b80572e4db7a7e2d5cf616e5b9690d55881c8", "srv:aarch64", G_ANCHOR_TX),
          (f"galeed-{GVER}-src.tar.gz", "18.3 MB", "908b80baa470bb2f3f304e32266a420fbafa93875461e4d91ac08a5429807143", "src", G_ANCHOR_TX)]
GMINOR = {"ver": "0.1.6.1",
          "files": [("GALEED-0.1.6.1-macos-arm64.dmg", "35.9 MB", "dmg"),
                    ("GALEED-0.1.6.1-macos-arm64.pkg", "45.4 MB", "pkg"),
                    ("GALEED-0.1.6.1-windows-x86_64.msi", "44.7 MB", "msi"),
                    ("GALEED-0.1.6.1-windows-x86_64.zip", "50.6 MB", "zip"),
                    ("galeed-desk_0.1.6.1_amd64.deb", "42.7 MB", "deb"),
                    ("GALEED-0.1.6.1-x86_64.AppImage", "40.6 MB", "appimage"),
                    ("galeed-0.1.6.1-linux-x86_64-musl.tar.gz", "13.6 MB", "srv"),
                    ("galeed-0.1.6.1-linux-aarch64-musl.tar.gz", "12.4 MB", "srv:aarch64")]}
def download(prod):
    rel = f"use/{prod}.html"
    def rd(n): return open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", f"{n}.{L}.txt"), encoding="utf-8").read().strip("\n")
    path = t("命令里的路径按你实际下载的位置改。", "Change the paths to wherever you downloaded the files.")
    need = {"macos": t("需要 Apple 芯片的 Mac，macOS 11 或更新的版本。", "Needs a Mac with Apple silicon and macOS 11 or later."),
            "windows": t("需要 x86_64 的 Windows 10 或 11。", "Needs Windows 10 or 11 on x86_64."),
            "android": t("需要 arm64 的安卓手机，Android 11 或更新的版本。手机上是买家端，卖家的事在桌面上办。", "Needs an arm64 Android phone with Android 11 or later. The phone does the buyer’s side; seller work stays on the desktop."),
            "linux": t("需要 x86_64 的 Linux，glibc 2.31 或更新（Ubuntu 20.04、Debian 11 起）。其他架构从源码构建。", "Needs x86_64 Linux with glibc 2.31 or later (Ubuntu 20.04, Debian 11 and up). On other architectures, build from source.")}
    # 示意的附件:文件、插画、授权码、记录包、入块回执、条目、核验清单;颜色都取页面的色调
    DOC = '<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"><path d="M4 1.5h5.5L12.5 4.5V14.5H4z"/><path d="M9.5 1.5v3h3"/><path d="M6 8h4.5M6 10.5h4.5"/></svg>'
    BOX = '<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"><path d="M2 5l6-3 6 3v6.5l-6 3-6-3z"/><path d="M2 5l6 3 6-3M8 8v6.5"/></svg>'
    TREE = ["........................",
            "...................sss..",
            "..........gggg....sssss.",
            "........gggGGggg..sssss.",
            ".......ggGGGGGggg.sssss.",
            "......gggGGGGgggg..sss..",
            "......ggGGGggGGgg.......",
            "......gggGgggggGg.......",
            ".......gggggggggg.......",
            "........gggtgggg........",
            "..........tt............",
            "..........tt............",
            ".........tttt...........",
            "dddddddddddddddddddddddd",
            "DdDdDDdDdDDdDdDdDDdDdDdD",
            "DDDDDDDDDDDDDDDDDDDDDDDD"]
    def ill():   # 一棵像素小树:24×16 格,每格 7 像素,同色的横向连成一条
        px, cls = 7, {"g": "i2", "G": "i5", "t": "i4", "d": "i3", "D": "i6", "s": "i1"}
        rects = []
        for y, row in enumerate(TREE):
            for m in re.finditer(r"([^.])\1*", row):
                rects.append(f'<rect class="{cls[m.group(1)]}" x="{m.start() * px}" y="{y * px}" width="{len(m.group(0)) * px}" height="{px}"/>')
        return ('<span class="att img"><svg class="ill" viewBox="0 0 168 112" shape-rendering="crispEdges" role="img" aria-label="' + t("插画", "Illustration") + '">'
                '<rect class="i0" width="168" height="112"/>' + "".join(rects) + '</svg><span class="cap">' + t("小树.png", "little-tree.png") + '</span></span>')
    def filechip(icon, name, meta): return f'<span class="att file">{icon}<span><b>{name}</b><i>{meta}</i></span></span>'
    def gcode(code): return f'<span class="att gcode"><i>{t("授权码", "Grant code")}</i><code>{code}</code></span>'
    G1 = "zikaron-grant:eyJhdXRob3IiOiIweDNiZTYiLCJib2R5Ijp7Imdy…Q2Rk4xR2VrM3dVc19sQ0"
    G2 = "zikaron-grant:eyJhdXRob3IiOiIweDkxYzQiLCJib2R5Ijp7Imdy…aHNqVjJ3bU5fZFpQa0E"
    rec = [
        (t("把这份合同存个证。", "Keep a record of this contract."), filechip(DOC, t("采购合同-v3.pdf", "purchase-contract-v3.pdf"), "PDF · 238 KB"),
         t("存好了，这是你的第 12 条记录。等你说一声，我再把它和别的记录一起放到区块链上。", "Saved. It’s record 12 in your ledger. Say the word and I’ll put it on the blockchain along with the others."), ""),
        (t("把今天存的几条一起放上去。", "Put today’s records up together."), "",
         t("放好了，今天的三条合在一次里，手续费一共 0.00041 ETH。从现在起，谁都能查到它们是什么时候登记的。", "Done. Today’s three records went up together, for 0.00041 ETH in fees. From now on, anyone can see when they were registered."), ""),
        (t("有人说我这张图是抄的。能证明我的图更早就有吗？", "Someone says I copied this picture. Can I show mine came first?"), ill(),
         t("能。这张图 2026 年 9 月 14 日就记进了你的账本，当天也放到了区块链上，说明它那时已经存在。要不要给对方准备一份证明？", "Yes. It went into your ledger and onto the blockchain on 14 September 2026, which shows it already existed then. Shall I put together proof for them?"), ""),
        (t("准备吧。", "Yes, please."), "",
         t("好了，就是这个记录包。原图和登记记录都在里面，对方用 Zikaron 就能自己核对。", "Here it is, a record kit. The original picture and its records are inside, and they can check it themselves with Zikaron."),
         filechip(BOX, "kit-3fa9c2e1.zkit", t("记录包 · 1 件 · 2.4 MB", "Record kit · 1 item · 2.4 MB"))),
    ]
    grt = [
        (t("这张插画给 0x7d2e…19b4 商用，授权一年。", "Let 0x7d2e…19b4 use this illustration commercially for a year."), ill(),
         t("授权写好了，下面是授权码，发给对方就行。要是连插画一起给，我可以打成一个授权包。", "The grant is written. Here’s the grant code; just send it to them. If you’re sending the illustration too, I can pack the two together."), gcode(G1)),
        (t("这张插画现在都授权给了谁？", "Who can use this illustration right now?"), "",
         t("两份：0x7d2e…19b4 可以商用，到 2027 年 10 月 21 日；0x51ac…e0f3 的展示授权 9 月 30 日已经到期了。", "Two grants: 0x7d2e…19b4 can use it commercially until 21 October 2027; the display grant to 0x51ac…e0f3 ran out on 30 September."), ""),
        (t("有人发来一个授权码，帮我看看是不是真的。", "Someone sent me a grant code. Is it real?"), gcode(G2),
         t("是真的，可以放心用：确实是签发人本人签的，还在有效期内，也没有被收回。", "It’s real and good to use: the person who issued it really signed it, it’s still in date, and it hasn’t been withdrawn."), ""),
        (t("把给 0x7d2e…19b4 的授权收回来。", "Take back the grant to 0x7d2e…19b4."), "",
         t("收回了，也已经公开登记。对方下次再查，会看到这份授权已经失效。", "Withdrawn, and recorded publicly. Next time they check, they’ll see the grant is no longer valid."), ""),
    ]
    import json as _json
    def bub(u, ua, r, ra): return (f'<div class="msg me in"><p>{u}</p>{ua}</div>'
                                   f'<div class="msg ai in"><span class="who">AI Agent</span><p>{r}</p>{ra}</div>')
    def win(name, cv, on):
        d = html.escape(_json.dumps([list(x) for x in cv], ensure_ascii=False), quote=True)
        return (f'<div class="chatw{" on" if on else ""}" tabindex="0" role="button" aria-pressed="{"true" if on else "false"}"><div class="chat-top"><span class="dot"></span><b>{name}</b><span class="eg"><span class="e1">{t("示例", "Example")}</span><span class="e2">{t("点一下播放", "Tap to play")}</span></span></div>'
                f'<div class="chat" data-convo="{d}" aria-live="off"><div class="stream">{"".join(bub(*x) for x in cv[:2])}</div></div></div>')
    # 一个产品一页:D 是这个产品自己的发布物与文字;节的 id 前面加上 D["i"],两个产品的锚点各不相撞,data-s 写节的种类
    def pane(D):
        I, FS = D["i"], D["files"]
        tag = lambda p: D.get("tags", {}).get(p, f'v{D["ver"]}')   # 某个系统的包另在一个发布页时,按系统取标签
        url = lambda f, p=None: f'{D["repo"]}/releases/download/{tag(p or plat(next((x[3] for x in FS if x[0] == f), "")))}/{f}'
        plats = [p for p in ("macos", "windows", "linux", "android") if any(plat(x[3]) == p for x in FS)]
        first = plats[0]
        pkgs = lambda p: [x for x in FS if plat(x[3]) == p]
        def lab(k, n):   # 种类的说法;同一系统里有同名的(服务器包分两种架构),后面注上架构
            same = [x for x in FS if plat(x[3]) == plat(k) and kind(x[3])[n] == kind(k)[n]]
            return kind(k)[n] + (f" · {kind(k)[1]}" if len(same) > 1 else "")
        def panel(p, inner): return f'<div class="pl" data-plat="{p}"{"" if p == first else " hidden"}>{inner}</div>'
        def variants(p):
            pk = pkgs(p)
            out = ""
            for n, (f, size, _, k, _) in enumerate(pk):
                alt = "".join(f'<button type="button" data-to="{g}">{lab(gk, 2)}</button>' for g, _, _, gk, _ in pk if g != f)
                out += (f'<div class="get-v" data-f="{f}" data-pk="{k}"{"" if n == 0 else " hidden"}>'
                        f'<div class="os">{PNAME[p]} · {kind(k)[1]} · {kind(k)[2]}</div>'
                        f'<a class="btn" href="{url(f)}"><span>{ARROW}{t("下载", "Download")} {D["dl"]}</span><span class="sz">{size}</span></a>'
                        f'<div class="fn">{f}</div>'
                        f'<div class="alt">{"<span>" + t("另有", "Also") + "</span>" + alt if alt else ""}<a href="#{I}files">{t("全部文件", "All files")}</a></div></div>')
            return out
        cards = '<div class="get rise" style="--k:3">' + "".join(panel(p, variants(p) + f'<p class="need">{D.get("need", {}).get(p, need[p])}</p>') for p in plats) + '</div>'
        def minor():   # 最新预览版:首屏下面横着的一条,只在客户端那一面;包跟着所选的系统换
            m = D.get("minor")
            if not m: return ""
            at = f'{D["repo"]}/releases/download/v{m["ver"]}/'
            name = {"dmg": ".dmg", "pkg": ".pkg", "msi": ".msi", "zip": ".zip", "deb": ".deb", "appimage": "AppImage", "srv": t("服务器包 x86_64", "Server x86_64"), "srv:aarch64": t("服务器包 aarch64", "Server aarch64"), "apk": "APK"}
            has = {plat(k) for _, _, k in m["files"]}   # 这一版没有某个系统的包时,那一格留空,整条在那一栏不显示(style.css)
            links = "".join(panel(p, "" if p not in has else '<div class="mv-f">' + "".join(f'<a href="{at}{f}" title="{f}">{name[k]}<i>{size}</i></a>' for f, size, k in m["files"] if plat(k) == p) + '</div>') for p in plats)
            return (f'<div class="mlow" data-m="desktop"><div class="minor rise" style="--k:4"><div><p class="mv-h"><b>{t("最新预览版", "Latest preview")} {m["ver"]}</b><a href="{D["repo"]}/releases/tag/v{m["ver"]}">{t("发布说明", "Release notes")}</a></p></div>'
                    f'<div>{links}<p>{t("未锚定，下载后只核对校验和：", "Not anchored on chain; after downloading, check the checksum only: ")}<a href="{at}SHA256SUMS.txt">SHA256SUMS.txt</a></p></div></div></div>')
        bar = (f'<div class="plats" style="--i:0;--n:{len(plats)}" role="tablist" aria-label="' + t("系统", "System") + '">'
               + '<span class="lens" aria-hidden="true"></span>'
               + "".join(f'<button type="button" role="tab" data-plat="{p}" aria-label="{PNAME[p]}" title="{PNAME[p]}" aria-selected="{"true" if p == first else "false"}">{PICON[p]}</button>' for p in plats) + '</div>')
        def rows(p):
            return "".join(f'<div class="tr" data-file="{f}" data-sha="{h}"><span class="os">{kind(k)[0]}<i>{kind(k)[1]}</i></span><span class="fl"><a href="{url(f)}">{f}</a></span>{anchor(u)}<span class="r">{size}</span></div>'
                           for f, size, h, k, u in FS if plat(k) == p or k == "src")
        head_row = f'<div class="tr h"><span class="os">{t("类型", "Type")}</span><span class="fl">{t("文件", "File")}</span><span class="an">{t("Zikaron 证明", "Zikaron record")}</span><span class="r">{t("大小", "Size")}</span></div>'
        def sums_line(p):
            if p == "android": return f'<p class="t sums">{t("发布清单:", "Release list: ")}<a href="{url("SHA256SUMS.txt", p)}">SHA256SUMS.txt</a>{t(" · 第三方许可在应用的「设置 › 关于 › 第三方组件许可」里", " · third-party licences are in the app under Settings › About › Third-party licences")}</p>'
            lic = f"THIRD-PARTY-LICENSES-{p}.txt"
            return f'<p class="t sums">{t("发布清单:", "Release list: ")}<a href="{url("SHA256SUMS.txt")}">SHA256SUMS.txt</a>{t(" · 第三方许可:", " · Third-party licences: ")}<a href="{url(lic)}">{lic}</a></p>'
        tables = "".join(panel(p, f'<div class="tbl">{head_row}{rows(p)}</div>{sums_line(p)}') for p in plats)
        def seg(p, label):   # 一个系统有两种包时,安装分两页
            pk = pkgs(p)
            grp = list(dict.fromkeys(x[3].split(":")[0] for x in pk))
            name = {"dmg": ".dmg", "pkg": ".pkg", "msi": ".msi", "zip": ".zip", "deb": ".deb", "appimage": "AppImage", "srv": t("服务器", "Server")}
            tabs = "".join(f'<button type="button" role="tab" data-pk="{k}" aria-selected="{"true" if n == 0 else "false"}">{name[k]}</button>' for n, k in enumerate(grp))
            return f'<div class="seg" role="tablist" aria-label="{label}">{tabs}</div>'
        def osp(k, inner, n): return f'<div class="osp" data-pk="{k}"{"" if n == 0 else " hidden"}>{inner}</div>'
        installs = "".join(panel(p, D["install"](p, {x[3]: x[0] for x in FS}, seg, osp)) for p in plats)
        def sums(p):
            return "".join(f'<div><span class="k">{lab(k, 0)}</span><span class="hash">{h}</span></div>' for f, size, h, k, u in FS if plat(k) == p or k == "src")
        vmains = "".join(panel(p, f'<div class="kv sha">{sums(p)}</div>') for p in plats)
        vsides = "".join(panel(p, D["side"](p)) for p in plats)
        prompts = D["prompts"]   # 交给 AI Agent 的提示词:云端电脑一份,本机一份,各只此一份
        pvn = {"cloud": t("云端电脑", "Cloud computer"), "local": t("本机", "This computer")}
        pvsw = ('<div class="pvsw" role="tablist">' + "".join(f'<button type="button" role="tab" data-pv="{k}" aria-selected="{"true" if k == "cloud" else "false"}">{pvn[k]}</button>' for k in prompts) + '</div>')
        modes = ('<div class="modes" role="tablist" aria-label="' + t("使用方式", "How to use") + '" style="--i:0"><span class="lens" aria-hidden="true"></span>'
                 + f'<button type="button" role="tab" data-mode="agent" aria-selected="true">{t("通过 AI Agent", "Through an AI Agent")}</button>'
                 + f'<button type="button" role="tab" data-mode="desktop" aria-selected="false">{t("客户端", "The app") if "android" in plats else t("桌面客户端", "Desktop app")}</button></div>')
        def variant(k):
            e = html.escape(prompts[k], quote=True)
            return (f'<div class="pvv" data-pvv="{k}"><button type="button" class="btn" data-copy="{e}"><span>{COPY}{t("复制提示词", "Copy the prompt")}</span></button>'
                    f'<p class="need">{D["needs"][k]}</p></div>')
        agentcard = (f'<div class="get agent rise" style="--k:3">{pvsw}<div class="pvs">{variant("cloud")}{variant("local")}</div>'
                     f'<div class="alt"><a href="#{I}prompt">{t("看全文", "Read it in full")}</a><a href="{D["ai"][0]}">{D["ai"][1]}</a></div></div>')
        # 两段对话并排;三段时排成可以往左滑的一条,一屏两个,右边露出第三个窗口淡淡的一条边
        wins = "".join(win(n, c, k == 0) for k, (n, c) in enumerate(D["chats"]))
        chatbox = f'<div class="chat2">{wins}</div>' if len(D["chats"]) < 3 else f'<div class="rail-w"><div class="chat2 rail">{wins}</div></div>'
        herotrio = f"""<div class="mlow hero-more" data-m="agent"><h2>{t("简单上手", "Getting started")}</h2>
    <ol class="trio">
      <li><b>{t("复制提示词", "Copy the prompt")}</b><span>{t("上面的按钮一次复制全文。", "The button above copies all of it.")}</span></li>
      <li><b>{t("交给 AI Agent", "Give it to an AI Agent")}</b><span>{D["trio"]}</span></li>
      <li><b>{t("和它对话", "Talk with it")}</b><span>{D["trio3"]}</span></li>
    </ol>
</div>"""
        notes = "\n      ".join(f"<li>{x}</li>" for x in D["notes"])
        full = "".join(f'<div class="pvv" data-pvv="{k}">' + cmd(prompts[k], block=True).replace('class="cmd block"', 'class="cmd block wrap"') + '</div>' for k in prompts)
        agentsecs = f"""<div class="mlow" data-m="agent">
  <div class="sec rise" id="{I}talk" data-s="talk" style="--k:4">{chatbox}</div>
  <div class="sec rise" id="{I}prompt" data-s="prompt" style="--k:5"><h2>{t("提示词全文", "The prompt in full")}</h2><div class="pvs">{full}</div></div>
  <div class="sec rise" id="{I}safety" data-s="safety" style="--k:6"><h2>{t("密钥与升级", "Keys and upgrades")}</h2>
    <ul class="notes">
      {notes}
    </ul>
  </div>
</div>"""
        go = t("打开 →", "Open →")
        nexts = "\n      ".join(f'<a class="tool" href="{u}"><b>{b}</b><span>{s}</span><em>{go}</em></a>' for u, b, s in D["next"])
        return f"""<section data-p="{D["p"]}">
  <div class="herog">
  <div class="hero-dl">
    <div class="rise" style="--k:2">
      <h2 class="pname">{D["name"]}</h2>
      <p class="tag">{D["tag"]}</p>
      <p class="meta"><span>{t("版本", "Version")} {D["ver"]}</span><a href="{D["repo"]}/releases/tag/v{D["ver"]}">{t("发布说明", "Release notes")}</a><a href="{D["repo"]}/releases">{t("历史版本", "All releases")}</a><a href="{D["repo"]}">{t("源码", "Source")}</a></p>
      {modes}
      <div class="mslot"><div data-m="agent"></div><div data-m="desktop">{bar}</div></div>
    </div>
    <div class="hero-r"><div data-m="agent">{agentcard}</div><div data-m="desktop">{cards}</div></div>
  </div>
  {herotrio}{minor()}
  </div>
  {agentsecs}
  <div class="mlow" data-m="desktop">
  <div class="sec rise" id="{I}files" data-s="files" style="--k:4"><h2>{t("全部文件", "All files")}</h2>{tables}</div>
  <div class="sec rise" id="{I}install" data-s="install" style="--k:5"><h2>{t("安装", "Install")}</h2>{installs}</div>
  <div class="sec rise" id="{I}check" data-s="check" style="--k:6"><h2>{t("核对", "Check")}</h2>
    <div class="vgrid">
      <div class="vmain"><label class="drop" data-verify>{FILEICON}<b>{t("把下载的文件拖到这里", "Drop the downloaded file here")}</b><span>{t("在浏览器里算 SHA-256,与发布清单比对;文件留在这台机器上", "SHA-256 is computed in your browser and compared with the release list; the file stays on this machine")}</span><input type="file"></label>
      <div class="out" id="{I}verify-out" hidden></div>
      {vmains}</div>
      <div class="vside">{vsides}</div>
    </div>
  </div>
  </div>
  <div class="sec rise" id="{I}next" data-s="next" style="--k:6"><h2>{t("接下来", "Next")}</h2>
    <div class="tools t3">
      {nexts}
    </div>
  </div>
</section>"""
    # ── ZIKARON 的安装步骤与核对 ──
    def zk_install(p, f, seg, osp):
        if p == "macos":
            def sumstep(g): return f'<li><b>{t("核对 SHA-256,结果应与下方「核对」里列出的一致:", "Check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"shasum -a 256 ~/Downloads/{g}")}</li>'
            def qstep(g, then): return f'<li><b>{t("在「终端」里去掉下载时系统加上的隔离标记:", "In Terminal, remove the quarantine flag macOS adds to downloads:")}</b>{cmd(f"xattr -d com.apple.quarantine ~/Downloads/{g}")}<p class="t">{then}</p></li>'
            dmg = f"""<ol class="steps">
      {sumstep(f["dmg"])}
      {qstep(f["dmg"], t("这一步在打开 dmg 之前做。", "Do this before you open the dmg."))}
      <li><b>{t(f"打开 dmg,把 {APP}.app 拖进「应用程序」,再打开它。", f"Open the dmg, drag {APP}.app to Applications, then open it.")}</b>
        <p class="t">{t("已经先拖进去了的,改为运行这一条:", "If you dragged the app in first, run this instead:")}</p>{cmd(f"xattr -dr com.apple.quarantine /Applications/{APP}.app")}
        <p class="t">{t(f"命令行 zikaron 在应用包内:{APP}.app/Contents/MacOS/zikaron。要在终端里直接敲 zikaron,打开应用「设置 › 命令行与 AI 控制」的「启用 zikaron 命令」:它在 /usr/local/bin 放一个链接,需要时 macOS 弹出自己的管理员口令框。", f"The zikaron command line is inside the app bundle: {APP}.app/Contents/MacOS/zikaron. To type zikaron in any terminal, turn on “Enable the zikaron command” in the app’s Settings › Command line and AI control: it places a link in /usr/local/bin, and macOS asks for an administrator password when needed.")}</p></li>
    </ol>"""
            pkg = f"""<ol class="steps">
      {sumstep(f["pkg"])}
      {qstep(f["pkg"], t("这一步在双击安装之前做。", "Do this before you double-click it."))}
      <li><b>{t("双击安装。", "Double-click the pkg to install.")}</b>
        <p class="t">{t("安装程序把应用装进 /Applications,把命令行装到 /usr/local/bin/zikaron,装完即可在终端里敲 zikaron。", "The installer puts the app in /Applications and the command line at /usr/local/bin/zikaron, so zikaron works in a terminal right after installing.")}</p></li>
    </ol>"""
            why = t(f"为什么有这一步:应用由 {SIGNER} 的自签证书签名,在 Apple 公证之外发出。从浏览器下载的文件带着 macOS 的隔离标记,系统会拒绝打开;在较新的 macOS 上,「系统设置 › 隐私与安全性」里的「仍要打开」时常失灵。先核对文件,再去掉隔离标记,就是向系统确认你信任这份核对过的文件。",
                    f"Why this step: the app is signed with {SIGNER}’s self-signed certificate and is outside Apple’s notarization. Files downloaded in a browser carry macOS’s quarantine flag, and macOS refuses to open them; on recent macOS, Open Anyway in System Settings › Privacy & Security works only some of the time. Checking the file and then removing the flag tells the system you trust the file you have checked.")
            up = t("升级时,用新版覆盖安装即可,0.2.5、0.2.4 及其预览版、0.2.3、0.2.2、0.2.1、0.2.0 与 0.1.3 至 0.1.5 的机器目录与数据目录照用。两版不要同时开着同一个数据目录。预置网络的节点没有改过的,打开时整组换成新的四个公共节点;自己改过的不动。从 0.2.3 升级的,升级之后请一直用新版打开:0.2.3 一保存设置就丢掉各链的日志索引节点,也不认跨链存入的记录。从 0.1.x 升级的,第一次打开时照提示把账本升级到新法。从 0.2.0 升级的,升级之后请一直用新版打开,整机备份也用新版恢复:0.2.0 读不出 0.2.1 起写的链设置。从 0.1.2 或更早的版本升级,早先版本的账本照下面几步带过来:先在旧版里「导出账本镜像」到机器目录之外的文件夹,然后退出;把旧的机器目录 ~/.zikaron-desk.d/ 连同指针文件 ~/.zikaron-desk 一起挪开;启动本版,设口令,用同一组助记词导入身份;向导走到「创建账本」时点「收编已有账本目录」,选镜像里的 author 文件夹,按「原位收编」;最后在账本页跑一趟账本检查,看它答「正常」。", "To upgrade, install the new version over the old one; the machine folder and data folders of 0.2.5, 0.2.4 and its previews, 0.2.3, 0.2.2, 0.2.1, 0.2.0 and 0.1.3 to 0.1.5 carry on as they are. Keep to one version at a time on a data folder. Where the nodes of a preset network were never changed, the whole set is replaced on opening by four new public nodes; where you changed them, they stay. Coming from 0.2.3, keep opening it with the new version from then on: 0.2.3 drops each chain’s log index nodes when it saves settings and does not know bridge deposit records. Coming from 0.1.x, on first opening move the ledger to the new law as the app asks. Coming from 0.2.0, keep opening it with the new version from then on, and restore whole-machine backups with it too: 0.2.0 cannot read the chain settings written since 0.2.1. Upgrading from 0.1.2 or earlier, a ledger from an earlier version comes across in these steps: in the old version, “Export ledger mirror” to a folder outside the machine folder, then quit; move the old machine folder ~/.zikaron-desk.d/ aside together with the pointer file ~/.zikaron-desk; start this version, set a passcode and import the identity with the same recovery words; when the wizard reaches “Create the ledger”, press “Adopt existing ledger folder”, choose the author folder inside the mirror and press “Adopt in place”; last, run a ledger check on the Ledger page and see that it reads “OK”.")
            return (seg(p, t("安装包", "Package")) + osp("dmg", dmg, 0) + osp("pkg", pkg, 1)
                    + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{up}</p>')
        if p == "windows":
            z, m = f["zip"], f["msi"]
            def wsum(g): return f'<li><b>{t("在 PowerShell 里核对 SHA-256,结果应与下方「核对」里列出的一致:", "In PowerShell, check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"Get-FileHash ~\\Downloads\\{g} -Algorithm SHA256")}<p class="t">{t("PowerShell 用大写字母显示,比对时不分大小写。", "PowerShell prints the value in capitals; compare it without regard to case.")}</p></li>'
            msi = f"""<ol class="steps">
      {wsum(m)}
      <li><b>{t("双击安装,选为这台机器的所有用户装或只为自己装。", "Double-click it and choose to install for all users of this machine or for yourself only.")}</b>
        <p class="t">{t("为所有用户装要管理员权限。安装向导随 Windows 的显示语言用简体中文或英文;「附加任务」一页有「添加到 PATH」与「创建桌面快捷方式」两个勾选框,默认都勾上。装好后开始菜单里有「Zikaron」;加进了 PATH 的,新开的终端里直接敲 zikaron。", "Installing for all users needs administrator rights. The wizard follows the Windows display language, Simplified Chinese or English; its “Additional Tasks” page has two checkboxes, “Add to PATH” and “Create a desktop shortcut”, both checked. Once installed, the Start menu has “Zikaron”; with PATH added, zikaron works in any new terminal.")}</p></li>
      <li><b>{t("如果提示「Windows 已保护你的电脑」,按「更多信息」,再按「仍要运行」。", "If it shows “Windows protected your PC”, click More info, then Run anyway.")}</b></li>
    </ol>
    <p class="t">{t("升级时运行新版安装包,它换下旧版,沿用上一回的选择。卸载去掉程序、开始菜单项、桌面快捷方式与 PATH 那一项,机器数据留着。原先用 zip 的:在旧版里开过「启用 zikaron 命令」的,先在「设置 › 命令行与 AI 控制」把它关掉,再退出、删掉解压出的文件夹,然后运行安装包。", "To upgrade, run the new installer; it replaces the old version and keeps the choices made before. Uninstalling removes the programs, the Start menu item, the desktop shortcut and the PATH entry, and keeps the machine data. Coming from the zip: if you turned on “Enable the zikaron command” in the old version, turn it off under Settings › Command line and AI control first, then quit, delete the unzipped folder and run the installer.")}</p>"""
            zipped = f"""<ol class="steps">
      {wsum(z)}
      <li><b>{t("解压到任意文件夹,双击 zikaron-desk.exe。", "Unzip it to any folder and double-click zikaron-desk.exe.")}</b>
        <p class="t">{t("不用安装,程序自带运行库。命令行是同一文件夹里的 zikaron.exe,要在终端里运行:在文件夹空白处按住 Shift 再右键,选「在终端中打开」(Windows 10 为「在此处打开 PowerShell 窗口」),输入 .\\zikaron.exe 加动词和参数。在资源管理器里双击它,只会一闪而过。", "There is nothing to install, and the runtime comes with the program. The command line is zikaron.exe in the same folder and runs in a terminal: hold Shift, right-click an empty spot in the folder, choose “Open in Terminal” (“Open PowerShell window here” on Windows 10), then type .\\zikaron.exe with a verb and its flags. Double-clicked in Explorer, it only flashes a window.")}</p></li>
      <li><b>{t("首次打开时如果提示「Windows 已保护你的电脑」,按「更多信息」,再按「仍要运行」。", "If the first launch shows “Windows protected your PC”, click More info, then Run anyway.")}</b></li>
    </ol>
    <p class="t">{t("开始菜单项与桌面快捷方式要自己加;要在任何终端里直接敲 zikaron,打开应用「设置 › 命令行与 AI 控制」的「启用 zikaron 命令」,它把命令行所在的文件夹加进本用户的 PATH。升级时,用新版的文件夹替换旧的。", "Start menu entries and desktop shortcuts are up to you; to type zikaron in any terminal, turn on “Enable the zikaron command” in the app’s Settings › Command line and AI control, which adds the command line’s folder to this user’s PATH. To upgrade, replace the old folder with the new one.")}</p>"""
            why = t("为什么有这一步:安装包与程序都没有签名。为所有用户装时系统还要确认一次,发布者显示为「未知」。Windows 11 开着「智能应用控制」时,未签名的安装包与程序会被直接拦下,没有「仍要运行」,也不能单独放行;要用就先在「Windows 安全中心 › 应用和浏览器控制 › 智能应用控制设置」里把它关掉。",
                    "Why this step: the installer and the programs are unsigned. Installing for all users, Windows asks once more and shows the publisher as unknown. On Windows 11 with Smart App Control on, unsigned installers and programs are blocked outright, with no Run anyway and no way to allow just this one; to use them, first turn Smart App Control off under Windows Security › App & browser control › Smart App Control settings.")
            up = t("本机数据在 %LOCALAPPDATA%\\ZIKARON\\,两种装法用同一处,与程序分开存放。0.2.5、0.2.4 及其预览版、0.2.3、0.2.2、0.2.1、0.2.0 与 0.1.3 至 0.1.5 的机器目录与数据目录照用。两版不要同时开着同一个数据目录。预置网络的节点没有改过的,打开时整组换成新的四个公共节点;自己改过的不动。从 0.2.3 升级的,升级之后请一直用新版打开:0.2.3 一保存设置就丢掉各链的日志索引节点,也不认跨链存入的记录。从 0.1.x 升级的,第一次打开时照提示把账本升级到新法。从 0.2.0 升级的,升级之后请一直用新版打开,整机备份也用新版恢复:0.2.0 读不出 0.2.1 起写的链设置。从 0.1.2 或更早的版本升级,早先版本的账本照下面几步带过来:先在旧版里「导出账本镜像」到机器目录之外的文件夹,然后退出;把旧的机器目录 %LOCALAPPDATA%\\ZIKARON\\.zikaron-desk.d\\ 连同指针文件 %LOCALAPPDATA%\\ZIKARON\\.zikaron-desk 一起挪开;启动本版,设口令,用同一组助记词导入身份;向导走到「创建账本」时点「收编已有账本目录」,选镜像里的 author 文件夹,按「原位收编」;最后在账本页跑一趟账本检查,看它答「正常」。",
                   "Local data lives in %LOCALAPPDATA%\\ZIKARON\\, the same place for both ways of installing, apart from the programs. The machine folder and data folders of 0.2.5, 0.2.4 and its previews, 0.2.3, 0.2.2, 0.2.1, 0.2.0 and 0.1.3 to 0.1.5 carry on as they are. Keep to one version at a time on a data folder. Where the nodes of a preset network were never changed, the whole set is replaced on opening by four new public nodes; where you changed them, they stay. Coming from 0.2.3, keep opening it with the new version from then on: 0.2.3 drops each chain’s log index nodes when it saves settings and does not know bridge deposit records. Coming from 0.1.x, on first opening move the ledger to the new law as the app asks. Coming from 0.2.0, keep opening it with the new version from then on, and restore whole-machine backups with it too: 0.2.0 cannot read the chain settings written since 0.2.1. Upgrading from 0.1.2 or earlier, a ledger from an earlier version comes across in these steps: in the old version, “Export ledger mirror” to a folder outside the machine folder, then quit; move the old machine folder %LOCALAPPDATA%\\ZIKARON\\.zikaron-desk.d\\ aside together with the pointer file %LOCALAPPDATA%\\ZIKARON\\.zikaron-desk; start this version, set a passcode and import the identity with the same recovery words; when the wizard reaches “Create the ledger”, press “Adopt existing ledger folder”, choose the author folder inside the mirror and press “Adopt in place”; last, run a ledger check on the Ledger page and see that it reads “OK”.")
            return (seg(p, t("安装包", "Package")) + osp("msi", msi, 0) + osp("zip", zipped, 1)
                    + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{up}</p>')
        if p == "android":
            k = f["apk"]
            steps = f"""<ol class="steps">
      <li><b>{t("核对 SHA-256,结果应与下方「核对」里列出的一致。在电脑上运行下面这条,或在下方「核对」里选中下载的文件,由浏览器算:", "Check the SHA-256; it should match the value listed under Check below. On a computer run this, or pick the downloaded file under Check below and let the browser work it out:")}</b>{cmd(f"sha256sum ~/Downloads/{k}")}</li>
      <li><b>{t("用浏览器或文件管理器打开 APK,按系统提示允许这个来源安装应用。", "Open the APK from the browser or a file manager, and allow installs from that source when the system asks.")}</b>
        <p class="t">{t("头一次装未经身份核验的开发者的应用时,受管的手机会要你先打开开发者模式、等一天,再用生物识别或锁屏口令确认,只做一次。", "On a managed phone, the first install of an app from a developer who has not verified their identity asks you to turn on developer mode, wait a day, and confirm with biometrics or the screen lock, once.")}</p></li>
      <li><b>{t("打开 Zikaron,设口令,建身份或从整机备份恢复。", "Open Zikaron, set a passcode, then make an identity or restore from a whole-machine backup.")}</b>
        <p class="t">{t("可以在「设置 › 安全」打开指纹解锁;各处口令门照旧要手输口令。", "Fingerprint unlock can be turned on under Settings › Security; passcode gates still take the typed passcode.")}</p></li>
    </ol>"""
            why = t("为什么有这一步:APK 不上应用商店,由发布者自己签名发出。先核对文件的 SHA-256,再核签名证书,装上的就是这一份发布物。",
                    "Why this step: the APK is published outside any app store and signed by the publisher. Checking the file’s SHA-256 and then the signing certificate makes sure what you install is this release.")
            up = t("安卓版目前只在安卓 15 的模拟器上走过,还没有上过真手机;应用内更新在安卓上也还没有实际走过,更新不成时从这里下载新版覆盖安装,数据照留。账本、记录包、授权包与整机备份跟电脑版通用;同一个身份只能在一台设备上写入,手机与电脑最好各用各的身份。数据在应用的私有存储里,不进系统的云备份,也不随换机迁移。卸载会删掉应用里的全部数据,包括签入的原件,而整机备份不含原件:卸载之前先在「设置 › 本机数据」导出整机备份与原件。",
                   "So far the Android app has only been run on an Android 15 emulator, not on a real phone, and updating inside the app has not been tried on Android either; if an update fails, download the new version here and install it over the old one, and your data stays. Ledgers, record kits, grant packages and whole-machine backups work on both the phone and the desktop. One identity may write on one device only, so it is best to keep a separate identity on each. Data lives in the app’s private storage, out of the system’s cloud backup and out of device-to-device transfer. Uninstalling deletes everything the app holds, the kept originals included, and a whole-machine backup does not hold the originals: before you uninstall, export a whole-machine backup and the originals under Settings › Local data.")
            return steps + f'<p class="why">{why}</p><p class="t">{up}</p>'
        d, a, sx, sa = f["deb"], f["appimage"], f["srv"], f["srv:aarch64"]
        sd = sx[:-len(".tar.gz")]
        def sumstep(g): return f'<li><b>{t("核对 SHA-256,结果应与下方「核对」里列出的一致:", "Check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"sha256sum ~/Downloads/{g}")}</li>'
        deb = f"""<ol class="steps">
      {sumstep(d)}
      <li><b>{t("安装:", "Install it:")}</b>{cmd(f"sudo apt install ~/Downloads/{d}")}
        <p class="t">{t("用于 Debian、Ubuntu 及其衍生版。窗口程序是 zikaron-desk,应用菜单里也有;命令行是 zikaron,两者都装在 /usr/bin,装完即可在终端里敲 zikaron。", "For Debian, Ubuntu and their derivatives. The window program is zikaron-desk, also in the applications menu; the command line is zikaron; both go in /usr/bin, so zikaron works in a terminal right after installing.")}</p></li>
    </ol>"""
        app = f"""<ol class="steps">
      {sumstep(a)}
      <li><b>{t("加上可执行权限,再运行:", "Make it executable, then run it:")}</b>{cmd(f"chmod +x ~/Downloads/{a}" + chr(10) + f"~/Downloads/{a}", True)}
        <p class="t">{t("不用安装,打开的是窗口程序。系统没有 FUSE 时,在命令后面加 --appimage-extract-and-run。包里的命令行不能直接调用,要用命令行请装 .deb。", "There is nothing to install; it opens the window program. If the system lacks FUSE, add --appimage-extract-and-run to the command. The command line inside cannot be called directly; for the command line, install the .deb.")}</p></li>
    </ol>"""
        srv = f"""<ol class="steps">
      <li><b>{t("取包并核对 SHA-256,结果应与下方「核对」里列出的一致:", "Fetch the package and check its SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"curl -fLO {REPO}/releases/download/v{VER}/{sx}" + chr(10) + f"sha256sum {sx}", True)}
        <p class="t">{t(f"这是 x86_64 的包;uname -m 答 aarch64 的机器换用 {sa}。", f"This is the x86_64 package; on a machine where uname -m answers aarch64, use {sa} instead.")}</p></li>
      <li><b>{t("解开,把命令行放上 PATH：", "Unpack it and put the command line on the PATH:")}</b>{cmd(f"tar xzf {sx}" + chr(10) + f"sudo install {sd}/zikaron /usr/local/bin/", True)}
        <p class="t">{t("只有命令行 zikaron,静态链接,不带窗口,不依赖系统库;文件夹里另有许可文本。", "It holds only the zikaron command line, statically linked, with no window and no system libraries to depend on; the folder also holds the licence texts.")}</p></li>
      <li><b>{t("建本机的密钥库:", "Build this machine’s vault:")}</b>{cmd("zikaron vault-init --passcode-file <口令文件> --mnemonic-out <助记词文件> --label <身份名> --statement <陈述>" if L == "zh" else "zikaron vault-init --passcode-file <passcode file> --mnemonic-out <words file> --label <identity name> --statement <statement>")}
        <p class="t">{t("口令是 8 位字母或数字,口令文件与助记词文件只许本账户读。--mnemonic-out 新生成 12 个助记词写进文件;已有身份的,改用 --mnemonic-file 导入。--name 选网络,不给即以太坊主网,给测试网即测试模式。之后凡要开密钥库的动词都加 --passcode-file。口令连错 5 次密钥库即锁定,要在桌面版凭助记词恢复。", "The passcode is 8 letters or digits, and the passcode file and the words file must be readable by this account only. --mnemonic-out writes 12 new recovery words to the file; for an existing identity, import it with --mnemonic-file instead. --name picks the network: Ethereum mainnet when left out, test mode when given a test network. From then on, every verb that opens the vault takes --passcode-file. Five wrong passcodes in a row lock the vault, which the desktop app then restores from the recovery words.")}</p></li>
    </ol>"""
        why = t("这几个包都没有签名,以 SHA-256 核对。窗口程序的选档框经由桌面门户,需要装 xdg-desktop-portal 和一个后端,如 xdg-desktop-portal-gtk;没有门户时,可以把文件直接拖进窗口。Wayland 会话里窗口自己收拖进来的文件和文件夹;只有关掉 XWayland 的 GNOME 上拖放到不了窗口,请用选档框。",
                "None of these packages is signed; check them by their SHA-256. The window program’s file dialog goes through the desktop portal, so install xdg-desktop-portal and a backend such as xdg-desktop-portal-gtk; without a portal, drag files straight into the window. In a Wayland session the window takes dropped files and folders itself; only on GNOME with XWayland turned off do drops miss the window, so use the file dialog there.")
        upl = t("升级时,装新版即可,0.2.5、0.2.4 及其预览版、0.2.3、0.2.2、0.2.1、0.2.0 与 0.1.3 至 0.1.5 的机器目录与数据目录照用。两版不要同时开着同一个数据目录。预置网络的节点没有改过的,打开时整组换成新的四个公共节点;自己改过的不动。从 0.2.3 升级的,升级之后请一直用新版打开:0.2.3 一保存设置就丢掉各链的日志索引节点,也不认跨链存入的记录。从 0.1.x 升级的,第一次打开时照提示把账本升级到新法。从 0.2.0 升级的,升级之后请一直用新版打开,整机备份也用新版恢复:0.2.0 读不出 0.2.1 起写的链设置。从 0.1.2 或更早的版本升级,早先版本的账本照下面几步带过来:先在旧版里「导出账本镜像」到机器目录之外的文件夹,然后退出;把旧的机器目录 ~/.zikaron-desk.d/ 连同指针文件 ~/.zikaron-desk 一起挪开;启动本版,设口令,用同一组助记词导入身份;向导走到「创建账本」时点「收编已有账本目录」,选镜像里的 author 文件夹,按「原位收编」;最后在账本页跑一趟账本检查,看它答「正常」。", "To upgrade, install the new version; the machine folder and data folders of 0.2.5, 0.2.4 and its previews, 0.2.3, 0.2.2, 0.2.1, 0.2.0 and 0.1.3 to 0.1.5 carry on as they are. Keep to one version at a time on a data folder. Where the nodes of a preset network were never changed, the whole set is replaced on opening by four new public nodes; where you changed them, they stay. Coming from 0.2.3, keep opening it with the new version from then on: 0.2.3 drops each chain’s log index nodes when it saves settings and does not know bridge deposit records. Coming from 0.1.x, on first opening move the ledger to the new law as the app asks. Coming from 0.2.0, keep opening it with the new version from then on, and restore whole-machine backups with it too: 0.2.0 cannot read the chain settings written since 0.2.1. Upgrading from 0.1.2 or earlier, a ledger from an earlier version comes across in these steps: in the old version, “Export ledger mirror” to a folder outside the machine folder, then quit; move the old machine folder ~/.zikaron-desk.d/ aside together with the pointer file ~/.zikaron-desk; start this version, set a passcode and import the identity with the same recovery words; when the wizard reaches “Create the ledger”, press “Adopt existing ledger folder”, choose the author folder inside the mirror and press “Adopt in place”; last, run a ledger check on the Ledger page and see that it reads “OK”.")
        other = t('别的架构或发行版:按<a href="docs/dev/build.html">开发者指南 · 从源码构建</a>构建。', 'Other architectures or distributions: build from source; see <a href="docs/dev/build.html">Developer guide · Building from source</a>.')
        return (seg(p, t("安装包", "Package")) + osp("deb", deb, 0) + osp("appimage", app, 1) + osp("srv", srv, 2)
                + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{upl}</p><p class="t">{other}</p>')
    zk_more = t('终端里的更多核对方法,见<a href="docs/dev/verify.html">开发者指南 · 校验</a>。', 'For more checks in the terminal, see <a href="docs/dev/verify.html">Developer guide · Checksums</a>.')
    def zk_side(p):
        if p == "macos":
            return (f'<div class="kv"><div><span class="k">{t("签名者", "Signer")}</span><span>{SIGNER}</span></div><div><span class="k">{t("证书指纹", "Certificate")}</span><span class="hash">{CERT}</span></div><div><span class="k">{t("有效期至", "Valid until")}</span><span>{CERT_TO}</span></div></div>'
                    f'<p class="t">{t(f"应用和 dmg 都由这张证书签名。装好之后在终端里查看,输出里的 Authority 应为 {SIGNER}:", f"Both the app and the dmg are signed with this certificate. Once installed, check in Terminal; the Authority in the output should read {SIGNER}:")}</p>'
                    f'{cmd(f"codesign -dvv /Applications/{APP}.app")}'
                    f'<p class="t">{t("pkg 以 SHA-256 核对。", "Check the pkg by its SHA-256.")}{zk_more}</p>')
        if p == "android":
            return (f'<div class="kv"><div><span class="k">{t("签名证书", "Signing certificate")}</span><span class="hash">{E_APK_CERT}</span></div></div>'
                    f'<p class="t">{t("APK 由这张证书签名。在装有 Android SDK 的电脑上运行下面这条,输出里证书的 SHA-256 应与上面相同:", "The APK is signed with this certificate. On a computer with the Android SDK, run this; the certificate’s SHA-256 in the output should match the one above:")}</p>'
                    f'{cmd(f"apksigner verify --print-certs ~/Downloads/{ZAPK}")}'
                    f'<p class="t">{zk_more}</p>')
        if p == "windows":
            return (f'<p class="t">{t("安装包与程序都没有签名,以 SHA-256 核对。zip 解压出的文件夹里有 zikaron-desk.exe、zikaron.exe、THIRD-PARTY-LICENSES.txt 与本应用的三份许可 LICENSE-NOTICE.txt、LICENSE.txt、LICENSE-CC0.txt。", "The installer and the programs are unsigned; check them by their SHA-256. The unzipped folder of the zip holds zikaron-desk.exe, zikaron.exe, THIRD-PARTY-LICENSES.txt and the app’s three licence files, LICENSE-NOTICE.txt, LICENSE.txt and LICENSE-CC0.txt.")}{zk_more}</p>')
        return (f'<p class="t">{t("这几个包都没有签名,以 SHA-256 核对。把发布清单和下载的文件放在同一个文件夹,可以一次核对:", "None of these packages is signed; check them by their SHA-256. With the release list and the downloads in one folder, check them all at once:")}</p>'
                f'{cmd("sha256sum -c --ignore-missing SHA256SUMS.txt")}<p class="t">{t("服务器包解开是一个文件夹,里面有 zikaron、THIRD-PARTY-LICENSES.txt 与本应用的三份许可。", "A server package unpacks to one folder holding zikaron, THIRD-PARTY-LICENSES.txt and the app’s three licence files.")}{zk_more}</p>')
    # ── ERAVON 的安装步骤与核对 ──
    def er_install(p, f, seg, osp):
        if p == "macos":
            def sumstep(g): return f'<li><b>{t("核对 SHA-256,结果应与下方「核对」里列出的一致:", "Check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"shasum -a 256 ~/Downloads/{g}")}</li>'
            def qstep(g, then): return f'<li><b>{t("在「终端」里去掉下载时系统加上的隔离标记:", "In Terminal, remove the quarantine flag macOS adds to downloads:")}</b>{cmd(f"xattr -d com.apple.quarantine ~/Downloads/{g}")}<p class="t">{then}</p></li>'
            dmg = f"""<ol class="steps">
      {sumstep(f["dmg"])}
      {qstep(f["dmg"], t("这一步在打开 dmg 之前做。", "Do this before you open the dmg."))}
      <li><b>{t(f"打开 dmg,把 {EAPP}.app 拖进「应用程序」,再打开它。", f"Open the dmg, drag {EAPP}.app to Applications, then open it.")}</b>
        <p class="t">{t("已经先拖进去了的,改为运行这一条:", "If you dragged the app in first, run this instead:")}</p>{cmd(f"xattr -dr com.apple.quarantine /Applications/{EAPP}.app")}
        <p class="t">{t(f"命令行 eravon 在应用包内:{EAPP}.app/Contents/MacOS/eravon。要在终端里直接敲 eravon,打开应用「设置 › 命令行与 AI 控制」的「启用 eravon 命令」:它在 /usr/local/bin 放一个链接,需要时 macOS 弹出自己的管理员口令框。", f"The eravon command line is inside the app bundle: {EAPP}.app/Contents/MacOS/eravon. To type eravon in any terminal, turn on “Enable the eravon command” in the app’s Settings › Command line and AI control: it places a link in /usr/local/bin, and macOS asks for an administrator password when needed.")}</p></li>
    </ol>"""
            pkg = f"""<ol class="steps">
      {sumstep(f["pkg"])}
      {qstep(f["pkg"], t("这一步在双击安装之前做。", "Do this before you double-click it."))}
      <li><b>{t("双击安装。", "Double-click the pkg to install.")}</b>
        <p class="t">{t("安装程序把应用装进 /Applications,把命令行装到 /usr/local/bin/eravon,装完即可在终端里敲 eravon。", "The installer puts the app in /Applications and the command line at /usr/local/bin/eravon, so eravon works in a terminal right after installing.")}</p></li>
    </ol>"""
            why = t(f"为什么有这一步:应用由 {SIGNER} 的自签证书签名,在 Apple 公证之外发出。从浏览器下载的文件带着 macOS 的隔离标记,系统会拒绝打开;在较新的 macOS 上,「系统设置 › 隐私与安全性」里的「仍要打开」时常失灵。先核对文件,再去掉隔离标记,就是向系统确认你信任这份核对过的文件。",
                    f"Why this step: the app is signed with {SIGNER}’s self-signed certificate and is outside Apple’s notarization. Files downloaded in a browser carry macOS’s quarantine flag, and macOS refuses to open them; on recent macOS, Open Anyway in System Settings › Privacy & Security works only some of the time. Checking the file and then removing the flag tells the system you trust the file you have checked.")
            up = t(f"本机数据在 ~/Library/Application Support/{EDIR}/,与应用分开存放。eravon:// 付款链接由 {EAPP}.app 登记,点一下即交给它打开。升级时,用新版覆盖安装即可,0.1.0 至 0.1.6 与各预览版的数据照用,升级前先在「设置 › 本机数据」导出一份整机备份。0.1.7 用新的 Eravon 标准合约,买卖双方都要更新:0.1.6 及更早的版本付不了新合约上的付款链接。卖家更新后在钱包页给新合约授权押金,押金金库是外部地址的还要重新登记;授权之前,新订单开不了案。在售商品要等候选判官在新合约下声明报价,重新签一次才接新单;「自动重签并重新上架」默认打开,到时会自己重新上架并花 Gas,可在商品编辑页关掉。进行中的订单标「旧版合约」,照常办完。从 0.1.5 或更早的版本来的,换过钥的卖家,换钥之前发出的商品链接付不了款,请重新发布商品,再分发新链接。从 0.1.4 或更早的版本来的,已添加 Base 的身份,Base 成为交易链;案内消息在「设置 › 消息与通知」里开通后才能收发。升级之后请一直用新版打开:旧版办不了新合约上的订单,也不认收货地址的记录。",
                   f"Local data lives in ~/Library/Application Support/{EDIR}/, apart from the app. {EAPP}.app registers eravon:// payment links, so clicking one opens it there. To upgrade, install the new version over the old one; data from 0.1.0 through 0.1.6 and the previews carries over; export a whole-machine backup under Settings › Local data first. 0.1.7 uses a new Eravon standard contract, so buyers and sellers both need to update: 0.1.6 and earlier cannot pay a payment link on the new contract. After updating, a seller approves the deposit for the new contract on the wallet page, and registers the deposit vault again when it is an external address; until then new orders cannot be opened. Products on sale take new orders once a candidate judge has declared a quote under the new contract and the product is signed again; “Re-sign and relist automatically” is on by default and relists them then, spending gas; turn it off on the product edit page. Orders in progress are marked “Older contract” and are finished as usual. Coming from 0.1.5 or earlier, a seller who has changed keys publishes the products again and shares the new links, since links sent out before the change can no longer be paid. Coming from 0.1.4 or earlier, Base becomes a trade chain for identities that have added it, and messages work once turned on under Settings › Messages and notifications. After upgrading, keep opening your data with the new version: older versions cannot handle orders on the new contract and do not know shipping address records.")
            return (seg(p, t("安装包", "Package")) + osp("dmg", dmg, 0) + osp("pkg", pkg, 1)
                    + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{up}</p>')
        if p == "windows":
            z, m = f["zip"], f["msi"]
            def wsum(g): return f'<li><b>{t("在 PowerShell 里核对 SHA-256,结果应与下方「核对」里列出的一致:", "In PowerShell, check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"Get-FileHash ~\\Downloads\\{g} -Algorithm SHA256")}<p class="t">{t("PowerShell 用大写字母显示,比对时不分大小写。", "PowerShell prints the value in capitals; compare it without regard to case.")}</p></li>'
            msi = f"""<ol class="steps">
      {wsum(m)}
      <li><b>{t("双击安装,选为这台机器的所有用户装或只为自己装。", "Double-click it and choose to install for all users of this machine or for yourself only.")}</b>
        <p class="t">{t(f"只为自己装不用管理员权限,为所有用户装要。安装向导随 Windows 的显示语言用简体中文或英文;「附加任务」一页有「添加到 PATH」与「创建桌面快捷方式」两个勾选框,默认都勾上。装好后开始菜单里有「{EAPP}」;命令行是安装文件夹里的 eravon-cli.exe,加进了 PATH 的,新开的终端里直接敲 eravon-cli。", f"Installing for yourself needs no administrator rights; installing for all users does. The wizard follows the Windows display language, Simplified Chinese or English; its “Additional Tasks” page has two checkboxes, “Add to PATH” and “Create a desktop shortcut”, both checked. Once installed, the Start menu has “{EAPP}”; the command line is eravon-cli.exe in the install folder, and with PATH added, eravon-cli works in any new terminal.")}</p></li>
      <li><b>{t("如果提示「Windows 已保护你的电脑」,按「更多信息」,再按「仍要运行」。", "If it shows “Windows protected your PC”, click More info, then Run anyway.")}</b></li>
    </ol>
    <p class="t">{t("升级时运行新版安装包,它换下旧版,沿用上一回的选择。在「设置 › 应用」里卸载,去掉程序、开始菜单项、桌面快捷方式与 PATH 那一项,本机数据留着。原先用 zip 的:在旧版里开过「启用 eravon 命令」的,先在「设置 › 命令行与 AI 控制」把它关掉,或删掉解压出的文件夹,否则终端里跑到的仍是旧版;接过 AI 应用的,换装后在同一处重新复制配置。", "To upgrade, run the new installer; it replaces the old version and keeps the choices made before. Uninstall under Settings › Apps; that removes the programs, the Start menu item, the desktop shortcut and the PATH entry, and keeps the local data. Coming from the zip: if you turned on “Enable the eravon command” in the old version, turn it off under Settings › Command line and AI control first, or delete the unzipped folder, so terminals reach the new version; if an AI app is connected, copy its configuration again from the same place after switching.")}</p>"""
            zipped = f"""<ol class="steps">
      {wsum(z)}
      <li><b>{t("解压到任意文件夹,双击 eravon-app.exe。", "Unzip it to any folder and double-click eravon-app.exe.")}</b>
        <p class="t">{t("不用安装,程序自带运行库。命令行是同一文件夹里的 eravon-cli.exe,要在终端里运行:在文件夹空白处按住 Shift 再右键,选「在终端中打开」(Windows 10 为「在此处打开 PowerShell 窗口」),输入 .\\eravon-cli.exe 加动词和参数。在资源管理器里双击它,只会一闪而过。", "There is nothing to install, and the runtime comes with the program. The command line is eravon-cli.exe in the same folder and runs in a terminal: hold Shift, right-click an empty spot in the folder, choose “Open in Terminal” (“Open PowerShell window here” on Windows 10), then type .\\eravon-cli.exe with a verb and its flags. Double-clicked in Explorer, it only flashes a window.")}</p></li>
      <li><b>{t("首次打开时如果提示「Windows 已保护你的电脑」,按「更多信息」,再按「仍要运行」。", "If the first launch shows “Windows protected your PC”, click More info, then Run anyway.")}</b></li>
    </ol>
    <p class="t">{t("开始菜单项与桌面快捷方式要自己加;要在任何终端里直接敲 eravon-cli,打开应用「设置 › 命令行与 AI 控制」的「启用 eravon 命令」,它把命令行所在的文件夹加进本用户的 PATH。升级时,用新版的文件夹替换旧的;从 0.1.0 来的,eravon.exe 已改名为 eravon-cli.exe,脚本里照改。", "Start menu entries and desktop shortcuts are up to you; to type eravon-cli in any terminal, turn on “Enable the eravon command” in the app’s Settings › Command line and AI control, which adds the command line’s folder to this user’s PATH. To upgrade, replace the old folder with the new one; coming from 0.1.0, eravon.exe is now eravon-cli.exe, so change it in your scripts.")}</p>"""
            why = t("为什么有这一步:安装包与程序都没有签名。为所有用户装时系统还要确认一次,发布者显示为「未知」。Windows 11 开着「智能应用控制」时,未签名的安装包与程序会被直接拦下,没有「仍要运行」,也不能单独放行;要用就先在「Windows 安全中心 › 应用和浏览器控制 › 智能应用控制设置」里把它关掉。",
                    "Why this step: the installer and the programs are unsigned. Installing for all users, Windows asks once more and shows the publisher as unknown. On Windows 11 with Smart App Control on, unsigned installers and programs are blocked outright, with no Run anyway and no way to allow just this one; to use them, first turn Smart App Control off under Windows Security › App & browser control › Smart App Control settings.")
            up = t(f"本机数据在 %LOCALAPPDATA%\\{EDIR}\\,两种装法用同一处,与程序分开存放,卸载安装包或删掉解压的文件夹都不会删掉它。eravon:// 付款链接由客户端每次启动时为当前用户登记。0.1.0 至 0.1.6 与各预览版的数据照用,升级前先在「设置 › 本机数据」导出一份整机备份。0.1.7 用新的 Eravon 标准合约,买卖双方都要更新:0.1.6 及更早的版本付不了新合约上的付款链接。卖家更新后在钱包页给新合约授权押金,押金金库是外部地址的还要重新登记;授权之前,新订单开不了案。在售商品要等候选判官在新合约下声明报价,重新签一次才接新单;「自动重签并重新上架」默认打开,到时会自己重新上架并花 Gas,可在商品编辑页关掉。进行中的订单标「旧版合约」,照常办完。从 0.1.5 或更早的版本来的,换过钥的卖家,换钥之前发出的商品链接付不了款,请重新发布商品,再分发新链接。从 0.1.4 或更早的版本来的,已添加 Base 的身份,Base 成为交易链;案内消息在「设置 › 消息与通知」里开通后才能收发。升级之后请一直用新版打开:旧版办不了新合约上的订单,也不认收货地址的记录。",
                   f"Local data lives in %LOCALAPPDATA%\\{EDIR}\\, the same place for both ways of installing, apart from the programs; uninstalling the installer or deleting the unzipped folder leaves it in place. The app registers eravon:// payment links for the current user each time it starts. Data from 0.1.0 through 0.1.6 and the previews carries over; export a whole-machine backup under Settings › Local data first. 0.1.7 uses a new Eravon standard contract, so buyers and sellers both need to update: 0.1.6 and earlier cannot pay a payment link on the new contract. After updating, a seller approves the deposit for the new contract on the wallet page, and registers the deposit vault again when it is an external address; until then new orders cannot be opened. Products on sale take new orders once a candidate judge has declared a quote under the new contract and the product is signed again; “Re-sign and relist automatically” is on by default and relists them then, spending gas; turn it off on the product edit page. Orders in progress are marked “Older contract” and are finished as usual. Coming from 0.1.5 or earlier, a seller who has changed keys publishes the products again and shares the new links, since links sent out before the change can no longer be paid. Coming from 0.1.4 or earlier, Base becomes a trade chain for identities that have added it, and messages work once turned on under Settings › Messages and notifications. After upgrading, keep opening your data with the new version: older versions cannot handle orders on the new contract and do not know shipping address records.")
            return (seg(p, t("安装包", "Package")) + osp("msi", msi, 0) + osp("zip", zipped, 1)
                    + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{up}</p>')
        if p == "android":
            k = f["apk"]
            steps = f"""<ol class="steps">
      <li><b>{t("核对 SHA-256,结果应与下方「核对」里列出的一致。在电脑上运行下面这条,或在下方「核对」里选中下载的文件,由浏览器算:", "Check the SHA-256; it should match the value listed under Check below. On a computer run this, or pick the downloaded file under Check below and let the browser work it out:")}</b>{cmd(f"sha256sum ~/Downloads/{k}")}</li>
      <li><b>{t("用浏览器或文件管理器打开 APK,按系统提示允许这个来源安装应用。", "Open the APK from the browser or a file manager, and allow installs from that source when the system asks.")}</b>
        <p class="t">{t("头一次装未经身份核验的开发者的应用时,受管的手机会要你先打开开发者模式、等一天,再用生物识别或锁屏口令确认,只做一次。", "On a managed phone, the first install of an app from a developer who has not verified their identity asks you to turn on developer mode, wait a day, and confirm with biometrics or the screen lock, once.")}</p></li>
      <li><b>{t("打开 Eravon,设口令,建身份或从整机备份恢复。", "Open Eravon, set a passcode, then make an identity or restore from a whole-machine backup.")}</b>
        <p class="t">{t("可以在「设置 › 安全」打开指纹解锁;各处口令门照旧要手输口令。", "Fingerprint unlock can be turned on under Settings › Security; passcode gates still take the typed passcode.")}</p></li>
    </ol>"""
            why = t("为什么有这一步:APK 不上应用商店,由发布者自己签名发出。先核对文件的 SHA-256,再核签名证书,装上的就是这一份发布物。",
                    "Why this step: the APK is published outside any app store and signed by the publisher. Checking the file’s SHA-256 and then the signing certificate makes sure what you install is this release.")
            up = t("数据在应用的私有存储里,不进系统的云备份,也不随换机迁移;整机备份在桌面与手机之间两向通用。升级时直接装新版的 APK。0.1.7 用新的 Eravon 标准合约,0.1.6 及更早的版本付不了新合约上的付款链接。从 0.1.5 起,新版在「设置 › 关于」里下载、核验并安装,头一次安装时按提示为 Eravon 打开「允许来自此来源的应用」。没有选过语言的,更新后跟随手机的系统语言。签名不同的包互相覆盖不了,要换先卸载;卸载会删掉手机上的数据,卸载之前先在「设置 › 本机数据」导出整机备份。",
                   "Data lives in the app’s private storage, out of the system’s cloud backup and out of device-to-device transfer; whole-machine backups move both ways between the desktop and the phone. To upgrade, install the new APK; 0.1.7 uses a new Eravon standard contract, and 0.1.6 and earlier cannot pay a payment link on it. From 0.1.5 on, later versions download, verify and install from Settings › About, and the first install asks you to allow apps from this source for Eravon. If you never chose a language, the app follows the phone’s system language after the update. Packages with different signatures cannot replace each other, so uninstall before switching; uninstalling deletes the app’s data on the phone, so export a whole-machine backup under Settings › Local data first.")
            return steps + f'<p class="why">{why}</p><p class="t">{up}</p>'
        d, a, sx, sa = f["deb"], f["appimage"], f["srv"], f["srv:aarch64"]
        sd = sx[:-len(".tar.gz")]
        def sumstep(g): return f'<li><b>{t("核对 SHA-256,结果应与下方「核对」里列出的一致:", "Check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"sha256sum ~/Downloads/{g}")}</li>'
        deb = f"""<ol class="steps">
      {sumstep(d)}
      <li><b>{t("安装:", "Install it:")}</b>{cmd(f"sudo apt install ~/Downloads/{d}")}
        <p class="t">{t(f"用于 Debian、Ubuntu 及其衍生版。窗口程序是 eravon-app,应用菜单里叫 {EAPP};命令行是 eravon,两者都装在 /usr/bin,装完即可在终端里敲 eravon。", f"For Debian, Ubuntu and their derivatives. The window program is eravon-app, listed as {EAPP} in the applications menu; the command line is eravon; both go in /usr/bin, so eravon works in a terminal right after installing.")}</p></li>
    </ol>"""
        app = f"""<ol class="steps">
      {sumstep(a)}
      <li><b>{t("加上可执行权限,再打开窗口:", "Make it executable, then open the window:")}</b>{cmd(f"chmod +x ~/Downloads/{a}" + chr(10) + f"~/Downloads/{a} window", True)}
        <p class="t">{t("不用安装,命令末尾的 window 打开窗口程序。系统没有 FUSE 时,在 window 前面加 --appimage-extract-and-run。包里的命令行不直接暴露,「启用 eravon 命令」与「接入 AI 应用」在 AppImage 里也用不了;要用命令行或接 AI 应用,请装 .deb。", "There is nothing to install; the window at the end of the command opens the window program. If the system lacks FUSE, put --appimage-extract-and-run before window. The command line inside is not exposed, and “Enable the eravon command” and “Connect an AI app” do not work in the AppImage; for the command line or an AI app, install the .deb.")}</p></li>
    </ol>"""
        srv = f"""<ol class="steps">
      <li><b>{t("取包并核对 SHA-256,结果应与下方「核对」里列出的一致:", "Fetch the package and check its SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"curl -fLO {EREPO}/releases/download/v{EVER}/{sx}" + chr(10) + f"sha256sum {sx}", True)}
        <p class="t">{t(f"这是 x86_64 的包;uname -m 答 aarch64 的机器换用 {sa}。", f"This is the x86_64 package; on a machine where uname -m answers aarch64, use {sa} instead.")}</p></li>
      <li><b>{t("解开,把命令行放上 PATH：", "Unpack it and put the command line on the PATH:")}</b>{cmd(f"tar xzf {sx}" + chr(10) + f"sudo install -m 755 {sd}/eravon /usr/local/bin/", True)}
        <p class="t">{t("只有命令行 eravon,静态链接,不带窗口,不依赖系统库;文件夹里另有许可文本。动词与桌面包里的 eravon 相同,eravon mcp 接 AI 应用。", "It holds only the eravon command line, statically linked, with no window and no system libraries to depend on; the folder also holds the licence texts. Its verbs are those of the eravon in the desktop packages, and eravon mcp connects an AI app.")}</p></li>
      <li><b>{t("建密钥库,之后凭口令文件开库:", "Build the vault, then open it with a passcode file:")}</b>
        <p class="t">{t('见 <a href="docs/wiki/eravon-cli.html">Wiki · 命令行</a>。本机数据在 ~/.local/share/ERAVON/。', 'See <a href="docs/wiki/eravon-cli.html">Wiki · Command line</a>. Local data lives in ~/.local/share/ERAVON/.')}</p></li>
    </ol>"""
        why = t("这几个包都没有签名,以 SHA-256 核对。窗口程序的选档框经由桌面门户,需要装 xdg-desktop-portal 和一个后端,如 xdg-desktop-portal-gtk,两者都在 .deb 的推荐依赖里。",
                "None of these packages is signed; check them by their SHA-256. The window program’s file dialog goes through the desktop portal, so install xdg-desktop-portal and a backend such as xdg-desktop-portal-gtk; the .deb lists both as recommended.")
        upl = t(f"本机数据在 ~/.local/share/{EDIR}/。eravon:// 付款链接由客户端每次启动时为当前用户登记。升级时,装新版即可,0.1.0 至 0.1.6 与各预览版的数据照用,升级前先在「设置 › 本机数据」导出一份整机备份。0.1.7 用新的 Eravon 标准合约,买卖双方都要更新:0.1.6 及更早的版本付不了新合约上的付款链接。卖家更新后在钱包页给新合约授权押金,押金金库是外部地址的还要重新登记;授权之前,新订单开不了案。在售商品要等候选判官在新合约下声明报价,重新签一次才接新单;「自动重签并重新上架」默认打开,到时会自己重新上架并花 Gas,可在商品编辑页关掉。进行中的订单标「旧版合约」,照常办完。从 0.1.5 或更早的版本来的,换过钥的卖家,换钥之前发出的商品链接付不了款,请重新发布商品,再分发新链接。从 0.1.4 或更早的版本来的,已添加 Base 的身份,Base 成为交易链;案内消息在「设置 › 消息与通知」里开通后才能收发。升级之后请一直用新版打开:旧版办不了新合约上的订单,也不认收货地址的记录。",
                f"Local data lives in ~/.local/share/{EDIR}/. The app registers eravon:// payment links for the current user each time it starts. To upgrade, install the new version; data from 0.1.0 through 0.1.6 and the previews carries over; export a whole-machine backup under Settings › Local data first. 0.1.7 uses a new Eravon standard contract, so buyers and sellers both need to update: 0.1.6 and earlier cannot pay a payment link on the new contract. After updating, a seller approves the deposit for the new contract on the wallet page, and registers the deposit vault again when it is an external address; until then new orders cannot be opened. Products on sale take new orders once a candidate judge has declared a quote under the new contract and the product is signed again; “Re-sign and relist automatically” is on by default and relists them then, spending gas; turn it off on the product edit page. Orders in progress are marked “Older contract” and are finished as usual. Coming from 0.1.5 or earlier, a seller who has changed keys publishes the products again and shares the new links, since links sent out before the change can no longer be paid. Coming from 0.1.4 or earlier, Base becomes a trade chain for identities that have added it, and messages work once turned on under Settings › Messages and notifications. After upgrading, keep opening your data with the new version: older versions cannot handle orders on the new contract and do not know shipping address records.")
        other = t('别的架构或发行版:按<a href="docs/dev/eravon-build.html">开发者指南 · 从源码构建</a>构建。', 'Other architectures or distributions: build from source; see <a href="docs/dev/eravon-build.html">Developer guide · Building from source</a>.')
        return (seg(p, t("安装包", "Package")) + osp("deb", deb, 0) + osp("appimage", app, 1) + osp("srv", srv, 2)
                + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{upl}</p><p class="t">{other}</p>')
    er_more = t('终端里的更多核对方法,见<a href="docs/dev/eravon-verify.html">开发者指南 · 校验</a>。', 'For more checks in the terminal, see <a href="docs/dev/eravon-verify.html">Developer guide · Checksums</a>.')
    def er_side(p):
        if p == "macos":
            return (f'<div class="kv"><div><span class="k">{t("签名者", "Signer")}</span><span>{SIGNER}</span></div><div><span class="k">{t("证书指纹", "Certificate")}</span><span class="hash">{CERT}</span></div><div><span class="k">{t("有效期至", "Valid until")}</span><span>{CERT_TO}</span></div></div>'
                    f'<p class="t">{t(f"应用和 dmg 都由这张证书签名,与 Zikaron 用的是同一张。装好之后在终端里查看,输出里的 Authority 应为 {SIGNER}:", f"Both the app and the dmg are signed with this certificate, the same one Zikaron uses. Once installed, check in Terminal; the Authority in the output should read {SIGNER}:")}</p>'
                    f'{cmd(f"codesign -dvv /Applications/{EAPP}.app")}'
                    f'<p class="t">{t("pkg 以 SHA-256 核对。", "Check the pkg by its SHA-256.")}{er_more}</p>')
        if p == "android":
            return (f'<div class="kv"><div><span class="k">{t("签名证书", "Signing certificate")}</span><span class="hash">{E_APK_CERT}</span></div></div>'
                    f'<p class="t">{t("APK 由这张证书签名。在装有 Android SDK 的电脑上运行下面这条,输出里证书的 SHA-256 应与上面相同:", "The APK is signed with this certificate. On a computer with the Android SDK, run this; the certificate’s SHA-256 in the output should match the one above:")}</p>'
                    f'{cmd(f"apksigner verify --print-certs ~/Downloads/{EAPK}")}'
                    f'<p class="t">{er_more}</p>')
        if p == "windows":
            return (f'<p class="t">{t("安装包与程序都没有签名,以 SHA-256 核对。zip 解压出的文件夹里有 eravon-app.exe、eravon-cli.exe、THIRD-PARTY-LICENSES.txt 与本应用的三份许可 LICENSE-NOTICE.txt、LICENSE.txt、LICENSE-CC0.txt。", "The installer and the programs are unsigned; check them by their SHA-256. The folder unzipped from the zip holds eravon-app.exe, eravon-cli.exe, THIRD-PARTY-LICENSES.txt and the app’s three licence files, LICENSE-NOTICE.txt, LICENSE.txt and LICENSE-CC0.txt.")}{er_more}</p>')
        return (f'<p class="t">{t("这几个包都没有签名,以 SHA-256 核对。把发布清单和下载的文件放在同一个文件夹,可以一次核对:", "None of these packages is signed; check them by their SHA-256. With the release list and the downloads in one folder, check them all at once:")}</p>'
                f'{cmd("sha256sum -c --ignore-missing SHA256SUMS.txt")}<p class="t">{t("服务器包解开是一个文件夹,里面有 eravon、THIRD-PARTY-LICENSES.txt 与本应用的三份许可。", "A server package unpacks to one folder holding eravon, THIRD-PARTY-LICENSES.txt and the app’s three licence files.")}{er_more}</p>')
    # ── GALEED 的安装步骤与核对 ──
    def gl_install(p, f, seg, osp):
        if p == "macos":
            def sumstep(g): return f'<li><b>{t("核对 SHA-256,结果应与下方「核对」里列出的一致:", "Check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"shasum -a 256 ~/Downloads/{g}")}</li>'
            def qstep(g, then): return f'<li><b>{t("在「终端」里去掉下载时系统加上的隔离标记:", "In Terminal, remove the quarantine flag macOS adds to downloads:")}</b>{cmd(f"xattr -d com.apple.quarantine ~/Downloads/{g}")}<p class="t">{then}</p></li>'
            dmg = f"""<ol class="steps">
      {sumstep(f["dmg"])}
      {qstep(f["dmg"], t("这一步在打开 dmg 之前做。", "Do this before you open the dmg."))}
      <li><b>{t(f"打开 dmg,把 {GAPP}.app 拖进「应用程序」,再打开它。", f"Open the dmg, drag {GAPP}.app to Applications, then open it.")}</b>
        <p class="t">{t("已经先拖进去了的,改为运行这一条:", "If you dragged the app in first, run this instead:")}</p>{cmd(f"xattr -dr com.apple.quarantine /Applications/{GAPP}.app")}
        <p class="t">{t(f"命令行 galeed 在应用包内:{GAPP}.app/Contents/MacOS/galeed。要在终端里直接敲 galeed,打开应用「设置 › 命令行与 AI 控制」的「启用 galeed 命令」:它在 /usr/local/bin 放一个链接,需要时 macOS 弹出自己的管理员口令框。", f"The galeed command line is inside the app bundle: {GAPP}.app/Contents/MacOS/galeed. To type galeed in any terminal, turn on “Enable the galeed command” in the app’s Settings › Command line and AI control: it places a link in /usr/local/bin, and macOS asks for an administrator password when needed.")}</p></li>
    </ol>"""
            pkg = f"""<ol class="steps">
      {sumstep(f["pkg"])}
      {qstep(f["pkg"], t("这一步在双击安装之前做。", "Do this before you double-click it."))}
      <li><b>{t("双击安装。", "Double-click the pkg to install.")}</b>
        <p class="t">{t("安装程序把应用装进 /Applications,把命令行装到 /usr/local/bin/galeed,装完即可在终端里敲 galeed。", "The installer puts the app in /Applications and the command line at /usr/local/bin/galeed, so galeed works in a terminal right after installing.")}</p></li>
    </ol>"""
            why = t(f"为什么有这一步:应用由 {SIGNER} 的自签证书签名,在 Apple 公证之外发出。从浏览器下载的文件带着 macOS 的隔离标记,系统会拒绝打开;在较新的 macOS 上,「系统设置 › 隐私与安全性」里的「仍要打开」时常失灵。先核对文件,再去掉隔离标记,就是向系统确认你信任这份核对过的文件。",
                    f"Why this step: the app is signed with {SIGNER}’s self-signed certificate and is outside Apple’s notarization. Files downloaded in a browser carry macOS’s quarantine flag, and macOS refuses to open them; on recent macOS, Open Anyway in System Settings › Privacy & Security works only some of the time. Checking the file and then removing the flag tells the system you trust the file you have checked.")
            up = t("本机数据在 ~/.galeed-desk.d/,与应用分开存放。升级时,用新版覆盖安装即可,0.1.0 至 0.1.5 与各预览版的数据照用;装过 0.1.0 的,请把「应用程序」里旧的 GALEED.app 删掉。行会升级后先看「承接一览」:0.1.5 里没改过日期的承接只有一天,到期后新案抽不到人,按「重新承接」补上;再核对现行约法里「抽中后」这一项,不对的改好再发布一版。见过「裁决未上链,已改经登记簿上链」的判官,请打开那一案核对,还没裁决的在期限之前重发。换过钥的,升级之后再删旧身份。从 0.1.4 或更早的版本来的,判官与行会在「约法」按「添加场所」添上「ERAVON - 担保交易」,报价后再发布一版,行会另在「承接一览」对它按一次「承接」。接单方式选了「场所侧自动」的判官,同样重新发布一版约法。0.1.4 发布的分成与会费声明,新版不再认:还没登记收款地址的案件,升级后首次提取会登记到判官自己的收款地址,登记之后改不了;要照原声明分账的,先在 0.1.4 里提取或「提前登记」,再升级。升级后,「Desk 侧自动」只要桌面打开并已解锁就自动接单;在添加的网络上作的裁决,另在账本根链锚定一次,多付一笔 gas,不想要的在「设置 › 网络」关掉。从 0.1.2 来的,做到一半的添链请在新版上做完。从 0.1.1 或 0.1.0 升级,证据加密换成了后量子混合的收件钥:升级前先用 0.1.1 把待开的密文证据开完,判官与验证人一起升级,判官升级后在「发布收件绑定」重发一次,之后请一直用新版打开。",
                   "Local data lives in ~/.galeed-desk.d/, apart from the app. To upgrade, install the new version over the old one; data from 0.1.0 through 0.1.5 and the previews carries over. If you installed 0.1.0, delete the old GALEED.app from Applications. Guilds look at “Panels” first after upgrading: an engagement made in 0.1.5 without changing the date lasts one day, and once it has expired new cases cannot draw from it, so press “Engage again”; then check “After draw” in the current covenant and, if it is wrong, correct it and publish a new version. A judge who has seen “Ruling did not land; anchored through the registry instead” opens that case and checks, and sends the ruling again before its deadline if the case is not ruled yet. After a key change, upgrade first and only then delete the old identity. Coming from 0.1.4 or earlier, judges and guilds press “Add venue” under “Covenant”, add “ERAVON - Escrow”, give it a quote and publish a new version, and a guild also presses “Engage” for it once under “Panels”. Judges who chose “Automatic (venue)” publish their covenant again too. Broker and dues declarations published by 0.1.4 are no longer recognised: for a case whose payout is not registered yet, the first withdrawal after upgrading registers the judge’s own payout address, which cannot be changed afterwards; to have it split as declared, withdraw or press “Register early” in 0.1.4 first, then upgrade. After upgrading, “Automatic (Desk)” accepts cases whenever the desk is open and unlocked, and a ruling made on an added network is also anchored on the ledger root chain for one more gas fee; turn that off under Settings › Network if you do not want it. Coming from 0.1.2, finish any half-done network addition in the new version. From 0.1.1 or 0.1.0, evidence encryption now uses a post-quantum hybrid recipient key: before upgrading, open any pending encrypted evidence with 0.1.1; judges and verifiers upgrade together, a judge republishes the recipient binding once after upgrading, and from then on keep opening your data with the new version.")
            return (seg(p, t("安装包", "Package")) + osp("dmg", dmg, 0) + osp("pkg", pkg, 1)
                    + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{up}</p>')
        if p == "windows":
            z, m = f["zip"], f["msi"]
            def wsum(g): return f'<li><b>{t("在 PowerShell 里核对 SHA-256,结果应与下方「核对」里列出的一致:", "In PowerShell, check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"Get-FileHash ~\\Downloads\\{g} -Algorithm SHA256")}<p class="t">{t("PowerShell 用大写字母显示,比对时不分大小写。", "PowerShell prints the value in capitals; compare it without regard to case.")}</p></li>'
            msi = f"""<ol class="steps">
      {wsum(m)}
      <li><b>{t("双击安装,选为这台机器的所有用户装或只为自己装。", "Double-click it and choose to install for all users of this machine or for yourself only.")}</b>
        <p class="t">{t(f"只为自己装不用管理员权限,为所有用户装要。安装向导随 Windows 的显示语言用简体中文或英文;「附加任务」一页有「添加到 PATH」与「创建桌面快捷方式」两个勾选框,默认都勾上。装好后开始菜单里有「{GAPP}」;命令行是安装文件夹里的 galeed.exe,加进了 PATH 的,新开的终端里直接敲 galeed,应用里「启用 galeed 命令」显示「已由安装包提供」。", f"Installing for yourself needs no administrator rights; installing for all users does. The wizard follows the Windows display language, Simplified Chinese or English; its “Additional Tasks” page has two checkboxes, “Add to PATH” and “Create a desktop shortcut”, both checked. Once installed, the Start menu has “{GAPP}”; the command line is galeed.exe in the install folder, and with PATH added, galeed works in any new terminal and “Enable the galeed command” in the app shows “Provided by the installed package”.")}</p></li>
      <li><b>{t("如果提示「Windows 已保护你的电脑」,按「更多信息」,再按「仍要运行」。", "If it shows “Windows protected your PC”, click More info, then Run anyway.")}</b></li>
    </ol>
    <p class="t">{t("升级时运行新版安装包,它换下旧版,沿用上一回的选择。在「设置 › 应用」里卸载,去掉程序、开始菜单项、桌面快捷方式与 PATH 那一项,本机数据留着。原先用 zip 的:在旧版里开过「启用 galeed 命令」的,先在「设置 › 命令行与 AI 控制」把它关掉,再退出应用、删掉解压出的文件夹,然后运行安装包;接过 AI 应用的,换装后在同一处重新复制配置。", "To upgrade, run the new installer; it replaces the old version and keeps the choices made before. Uninstall under Settings › Apps; that removes the programs, the Start menu item, the desktop shortcut and the PATH entry, and keeps the local data. Coming from the zip: if you turned on “Enable the galeed command” in the old version, turn it off under Settings › Command line and AI control first, then quit the app, delete the unzipped folder and run the installer; if an AI app is connected, copy its configuration again from the same place after switching.")}</p>"""
            zipped = f"""<ol class="steps">
      {wsum(z)}
      <li><b>{t("解压到任意文件夹,双击 galeed-desk.exe。", "Unzip it to any folder and double-click galeed-desk.exe.")}</b>
        <p class="t">{t("不用安装,程序自带运行库。命令行是同一文件夹里的 galeed.exe,要在终端里运行:在文件夹空白处按住 Shift 再右键,选「在终端中打开」(Windows 10 为「在此处打开 PowerShell 窗口」),输入 .\\galeed.exe 加动词和参数。在资源管理器里双击它,只会一闪而过。", "There is nothing to install, and the runtime comes with the program. The command line is galeed.exe in the same folder and runs in a terminal: hold Shift, right-click an empty spot in the folder, choose “Open in Terminal” (“Open PowerShell window here” on Windows 10), then type .\\galeed.exe with a verb and its flags. Double-clicked in Explorer, it only flashes a window.")}</p></li>
      <li><b>{t("首次打开时如果提示「Windows 已保护你的电脑」,按「更多信息」,再按「仍要运行」。", "If the first launch shows “Windows protected your PC”, click More info, then Run anyway.")}</b></li>
    </ol>
    <p class="t">{t("开始菜单项与桌面快捷方式要自己加;要在任何终端里直接敲 galeed,打开应用「设置 › 命令行与 AI 控制」的「启用 galeed 命令」,它把命令行所在的文件夹加进本用户的 PATH。升级时,用新版的文件夹替换旧的。", "Start menu entries and desktop shortcuts are up to you; to type galeed in any terminal, turn on “Enable the galeed command” in the app’s Settings › Command line and AI control, which adds the command line’s folder to this user’s PATH. To upgrade, replace the old folder with the new one.")}</p>"""
            why = t("为什么有这一步:安装包与程序都没有签名。为所有用户装时系统还要确认一次,发布者显示为「未知」。Windows 11 开着「智能应用控制」时,未签名的安装包与程序会被直接拦下,没有「仍要运行」,也不能单独放行;要用就先在「Windows 安全中心 › 应用和浏览器控制 › 智能应用控制设置」里把它关掉。",
                    "Why this step: the installer and the programs are unsigned. Installing for all users, Windows asks once more and shows the publisher as unknown. On Windows 11 with Smart App Control on, unsigned installers and programs are blocked outright, with no Run anyway and no way to allow just this one; to use them, first turn Smart App Control off under Windows Security › App & browser control › Smart App Control settings.")
            up = t("本机数据在 %LOCALAPPDATA%\\galeed-desk\\,两种装法用同一处,与程序分开存放,卸载安装包或删掉解压的文件夹都不会删掉它。0.1.0 至 0.1.5 与各预览版的数据照用。行会升级后先看「承接一览」:0.1.5 里没改过日期的承接只有一天,到期后新案抽不到人,按「重新承接」补上;再核对现行约法里「抽中后」这一项,不对的改好再发布一版。见过「裁决未上链,已改经登记簿上链」的判官,请打开那一案核对,还没裁决的在期限之前重发。换过钥的,升级之后再删旧身份。从 0.1.4 或更早的版本来的,判官与行会在「约法」按「添加场所」添上「ERAVON - 担保交易」,报价后再发布一版,行会另在「承接一览」对它按一次「承接」。接单方式选了「场所侧自动」的判官,同样重新发布一版约法。0.1.4 发布的分成与会费声明,新版不再认:还没登记收款地址的案件,升级后首次提取会登记到判官自己的收款地址,登记之后改不了;要照原声明分账的,先在 0.1.4 里提取或「提前登记」,再升级。升级后,「Desk 侧自动」只要桌面打开并已解锁就自动接单;在添加的网络上作的裁决,另在账本根链锚定一次,多付一笔 gas,不想要的在「设置 › 网络」关掉。从 0.1.2 来的,做到一半的添链请在新版上做完。从 0.1.1 或 0.1.0 升级,证据加密换成了后量子混合的收件钥:升级前先用 0.1.1 把待开的密文证据开完,判官与验证人一起升级,判官升级后在「发布收件绑定」重发一次,之后请一直用新版打开。",
                   "Local data lives in %LOCALAPPDATA%\\galeed-desk\\, the same place for both ways of installing, apart from the programs; uninstalling the installer or deleting the unzipped folder leaves it in place. Data from 0.1.0 through 0.1.5 and the previews carries over. Guilds look at “Panels” first after upgrading: an engagement made in 0.1.5 without changing the date lasts one day, and once it has expired new cases cannot draw from it, so press “Engage again”; then check “After draw” in the current covenant and, if it is wrong, correct it and publish a new version. A judge who has seen “Ruling did not land; anchored through the registry instead” opens that case and checks, and sends the ruling again before its deadline if the case is not ruled yet. After a key change, upgrade first and only then delete the old identity. Coming from 0.1.4 or earlier, judges and guilds press “Add venue” under “Covenant”, add “ERAVON - Escrow”, give it a quote and publish a new version, and a guild also presses “Engage” for it once under “Panels”. Judges who chose “Automatic (venue)” publish their covenant again too. Broker and dues declarations published by 0.1.4 are no longer recognised: for a case whose payout is not registered yet, the first withdrawal after upgrading registers the judge’s own payout address, which cannot be changed afterwards; to have it split as declared, withdraw or press “Register early” in 0.1.4 first, then upgrade. After upgrading, “Automatic (Desk)” accepts cases whenever the desk is open and unlocked, and a ruling made on an added network is also anchored on the ledger root chain for one more gas fee; turn that off under Settings › Network if you do not want it. Coming from 0.1.2, finish any half-done network addition in the new version. From 0.1.1 or 0.1.0, evidence encryption now uses a post-quantum hybrid recipient key: before upgrading, open any pending encrypted evidence with 0.1.1; judges and verifiers upgrade together, a judge republishes the recipient binding once after upgrading, and from then on keep opening your data with the new version.")
            return (seg(p, t("安装包", "Package")) + osp("msi", msi, 0) + osp("zip", zipped, 1)
                    + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{up}</p>')
        d, a, sx, sa = f["deb"], f["appimage"], f["srv"], f["srv:aarch64"]
        sd = sx[:-len(".tar.gz")]
        def sumstep(g): return f'<li><b>{t("核对 SHA-256,结果应与下方「核对」里列出的一致:", "Check the SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"sha256sum ~/Downloads/{g}")}</li>'
        deb = f"""<ol class="steps">
      {sumstep(d)}
      <li><b>{t("安装:", "Install it:")}</b>{cmd(f"sudo apt install ~/Downloads/{d}")}
        <p class="t">{t("用于 Debian、Ubuntu 及其衍生版。窗口程序是 galeed-desk,应用菜单里也有;命令行是 galeed,两者都装在 /usr/bin,装完即可在终端里敲 galeed。", "For Debian, Ubuntu and their derivatives. The window program is galeed-desk, also in the applications menu; the command line is galeed; both go in /usr/bin, so galeed works in a terminal right after installing.")}</p></li>
    </ol>"""
        app = f"""<ol class="steps">
      {sumstep(a)}
      <li><b>{t("加上可执行权限,再运行:", "Make it executable, then run it:")}</b>{cmd(f"chmod +x ~/Downloads/{a}" + chr(10) + f"~/Downloads/{a}", True)}
        <p class="t">{t("不用安装,打开的是窗口程序。系统没有 FUSE 时,在命令后面加 --appimage-extract-and-run。包里的命令行不直接暴露,「启用 galeed 命令」与「接入 AI 应用」在 AppImage 里也用不了;要用命令行或接 AI 应用,请装 .deb。", "There is nothing to install; it opens the window program. If the system lacks FUSE, add --appimage-extract-and-run to the command. The command line inside is not exposed, and “Enable the galeed command” and “Connect an AI app” do not work in the AppImage; for the command line or an AI app, install the .deb.")}</p></li>
    </ol>"""
        srv = f"""<ol class="steps">
      <li><b>{t("取包并核对 SHA-256,结果应与下方「核对」里列出的一致:", "Fetch the package and check its SHA-256; it should match the value listed under Check below:")}</b>{cmd(f"curl -fLO {GREPO}/releases/download/v{GVER}/{sx}" + chr(10) + f"sha256sum {sx}", True)}
        <p class="t">{t(f"这是 x86_64 的包;uname -m 答 aarch64 的机器换用 {sa}。", f"This is the x86_64 package; on a machine where uname -m answers aarch64, use {sa} instead.")}</p></li>
      <li><b>{t("解开,把命令行放上 PATH：", "Unpack it and put the command line on the PATH:")}</b>{cmd(f"tar xzf {sx}" + chr(10) + f"sudo install -m 755 {sd}/galeed /usr/local/bin/", True)}
        <p class="t">{t("只有命令行 galeed,静态链接,不带窗口,不依赖系统库;文件夹里另有许可文本。动词与桌面包里的 galeed 相同,galeed mcp 接 AI 应用。", "It holds only the galeed command line, statically linked, with no window and no system libraries to depend on; the folder also holds the licence texts. Its verbs are those of the galeed in the desktop packages, and galeed mcp connects an AI app.")}</p></li>
      <li><b>{t("建密钥库,之后凭口令文件开库:", "Build the vault, then open it with a passcode file:")}</b>
        <p class="t">{t('见 <a href="docs/wiki/galeed-cli.html">Wiki · 命令行</a>。本机数据在 ~/.galeed-desk.d/。', 'See <a href="docs/wiki/galeed-cli.html">Wiki · Command line</a>. Local data lives in ~/.galeed-desk.d/.')}</p></li>
    </ol>"""
        why = t("这几个包都没有签名,以 SHA-256 核对。系统的选档框经由桌面门户,需要装 xdg-desktop-portal 和一个后端,如 xdg-desktop-portal-gtk,两者都在 .deb 的推荐依赖里;没有门户时,可以把文件直接拖进窗口。只有关掉 XWayland 的 GNOME 上拖放到不了窗口,请用选档框。",
                "None of these packages is signed; check them by their SHA-256. The system file dialog goes through the desktop portal, so install xdg-desktop-portal and a backend such as xdg-desktop-portal-gtk; the .deb lists both as recommended. Without a portal, drag files straight into the window; only on GNOME with XWayland turned off do drops miss the window, so use the file dialog there.")
        upl = t("本机数据在 ~/.galeed-desk.d/。升级时,装新版即可,0.1.0 至 0.1.5 与各预览版的数据照用。行会升级后先看「承接一览」:0.1.5 里没改过日期的承接只有一天,到期后新案抽不到人,按「重新承接」补上;再核对现行约法里「抽中后」这一项,不对的改好再发布一版。见过「裁决未上链,已改经登记簿上链」的判官,请打开那一案核对,还没裁决的在期限之前重发。换过钥的,升级之后再删旧身份。从 0.1.4 或更早的版本来的,判官与行会在「约法」按「添加场所」添上「ERAVON - 担保交易」,报价后再发布一版,行会另在「承接一览」对它按一次「承接」。接单方式选了「场所侧自动」的判官,同样重新发布一版约法。0.1.4 发布的分成与会费声明,新版不再认:还没登记收款地址的案件,升级后首次提取会登记到判官自己的收款地址,登记之后改不了;要照原声明分账的,先在 0.1.4 里提取或「提前登记」,再升级。升级后,「Desk 侧自动」只要桌面打开并已解锁就自动接单;在添加的网络上作的裁决,另在账本根链锚定一次,多付一笔 gas,不想要的在「设置 › 网络」关掉。从 0.1.2 来的,做到一半的添链请在新版上做完。从 0.1.1 或 0.1.0 升级,证据加密换成了后量子混合的收件钥:升级前先用 0.1.1 把待开的密文证据开完,判官与验证人一起升级,判官升级后在「发布收件绑定」重发一次,之后请一直用新版打开。",
                "Local data lives in ~/.galeed-desk.d/. To upgrade, install the new version; data from 0.1.0 through 0.1.5 and the previews carries over. Guilds look at “Panels” first after upgrading: an engagement made in 0.1.5 without changing the date lasts one day, and once it has expired new cases cannot draw from it, so press “Engage again”; then check “After draw” in the current covenant and, if it is wrong, correct it and publish a new version. A judge who has seen “Ruling did not land; anchored through the registry instead” opens that case and checks, and sends the ruling again before its deadline if the case is not ruled yet. After a key change, upgrade first and only then delete the old identity. Coming from 0.1.4 or earlier, judges and guilds press “Add venue” under “Covenant”, add “ERAVON - Escrow”, give it a quote and publish a new version, and a guild also presses “Engage” for it once under “Panels”. Judges who chose “Automatic (venue)” publish their covenant again too. Broker and dues declarations published by 0.1.4 are no longer recognised: for a case whose payout is not registered yet, the first withdrawal after upgrading registers the judge’s own payout address, which cannot be changed afterwards; to have it split as declared, withdraw or press “Register early” in 0.1.4 first, then upgrade. After upgrading, “Automatic (Desk)” accepts cases whenever the desk is open and unlocked, and a ruling made on an added network is also anchored on the ledger root chain for one more gas fee; turn that off under Settings › Network if you do not want it. Coming from 0.1.2, finish any half-done network addition in the new version. From 0.1.1 or 0.1.0, evidence encryption now uses a post-quantum hybrid recipient key: before upgrading, open any pending encrypted evidence with 0.1.1; judges and verifiers upgrade together, a judge republishes the recipient binding once after upgrading, and from then on keep opening your data with the new version.")
        other = t('别的架构或发行版:按<a href="docs/dev/galeed-build.html">开发者指南 · 从源码构建</a>构建。', 'Other architectures or distributions: build from source; see <a href="docs/dev/galeed-build.html">Developer guide · Building from source</a>.')
        return (seg(p, t("安装包", "Package")) + osp("deb", deb, 0) + osp("appimage", app, 1) + osp("srv", srv, 2)
                + f'<p class="t path">{path}</p><p class="why">{why}</p><p class="t">{upl}</p><p class="t">{other}</p>')
    gl_more = t('终端里的更多核对方法,见<a href="docs/dev/galeed-verify.html">开发者指南 · 校验</a>。', 'For more checks in the terminal, see <a href="docs/dev/galeed-verify.html">Developer guide · Checksums</a>.')
    def gl_side(p):
        if p == "macos":
            return (f'<div class="kv"><div><span class="k">{t("签名者", "Signer")}</span><span>{SIGNER}</span></div><div><span class="k">{t("证书指纹", "Certificate")}</span><span class="hash">{CERT}</span></div><div><span class="k">{t("有效期至", "Valid until")}</span><span>{CERT_TO}</span></div></div>'
                    f'<p class="t">{t(f"应用和 dmg 都由这张证书签名,与 Zikaron 用的是同一张。装好之后在终端里查看,输出里的 Authority 应为 {SIGNER}:", f"Both the app and the dmg are signed with this certificate, the same one Zikaron uses. Once installed, check in Terminal; the Authority in the output should read {SIGNER}:")}</p>'
                    f'{cmd(f"codesign -dvv /Applications/{GAPP}.app")}'
                    f'<p class="t">{t("pkg 以 SHA-256 核对。", "Check the pkg by its SHA-256.")}{gl_more}</p>')
        if p == "windows":
            return (f'<p class="t">{t("安装包与程序都没有签名,以 SHA-256 核对。zip 解压出的文件夹里有 galeed-desk.exe、galeed.exe、THIRD-PARTY-LICENSES.txt 与本应用的三份许可 LICENSE-NOTICE.txt、LICENSE.txt、LICENSE-CC0.txt。", "The installer and the programs are unsigned; check them by their SHA-256. The folder unzipped from the zip holds galeed-desk.exe, galeed.exe, THIRD-PARTY-LICENSES.txt and the app’s three licence files, LICENSE-NOTICE.txt, LICENSE.txt and LICENSE-CC0.txt.")}{gl_more}</p>')
        return (f'<p class="t">{t("这几个包都没有签名,以 SHA-256 核对。把发布清单和下载的文件放在同一个文件夹,可以一次核对:", "None of these packages is signed; check them by their SHA-256. With the release list and the downloads in one folder, check them all at once:")}</p>'
                f'{cmd("sha256sum -c --ignore-missing SHA256SUMS.txt")}<p class="t">{t("服务器包解开是一个文件夹,里面有 galeed、THIRD-PARTY-LICENSES.txt 与本应用的三份许可。", "A server package unpacks to one folder holding galeed, THIRD-PARTY-LICENSES.txt and the app’s three licence files.")}{gl_more}</p>')
    # ── GALEED 的两段示意对话:判官与行会;金额、期限与地址都是示例 ──
    judge = [
        (t("我想当判官，接 Eravon 上的买卖纠纷。约法我写好了，帮我按它加上报价：收货款 3% 待命费，有纠纷的话收仲裁费 10%，七天内判完。", "I want to be a judge for trade disputes on Eravon. I’ve written my covenant; add a quote to it: a 3% standby fee on the order amount, plus a 10% arbitration fee if there’s a dispute, with rulings within seven days."),
         filechip(DOC, t("约法.md", "covenant.md"), "Markdown · 6 KB"),
         t("报价加好了，写在约法的收费里，你先看一遍。没问题的话我就发布，手续费大约 0.0006 ETH。", "The quote is in, under the covenant’s fees. Have a read; if it looks right, I’ll publish it, for about 0.0006 ETH in fees."), ""),
        (t("没问题，发布吧。", "Looks good. Publish it."), "",
         t("发布好了，这是你的第 1 版约法。从现在起，Eravon 上的卖家可以把你写进条款，请你来判。", "Published. This is version 1 of your covenant. From now on, sellers on Eravon can name you in their terms as their judge."), ""),
        (t("有新案子吗？", "Any new cases?"), "",
         t("有一件。买家说收到的咖啡机不能加热，卖家说发货时是好的，双方的材料都在案卷里。要不要请一位验证人上门看看这台机器？", "One. The buyer says the coffee machine that arrived won’t heat; the seller says it worked when it shipped. Both sides’ papers are in the case file. Shall I send a verifier to look at the machine?"), ""),
        (t("请吧。要是机器确实坏了，就判退款给买家。", "Go ahead. If it really is broken, refund the buyer."), "",
         t("验证人上门看过了，机器确实不能加热，报告和照片都交回来了。裁决照你说的写好，已经放到区块链上：货款退给买家，这件案子的待命费和仲裁费随时可以提取。", "The verifier went and checked: the machine really won’t heat, and the report and photos are in. The ruling is written as you said and is on the blockchain now. The payment goes back to the buyer, and your standby and arbitration fees for the case are ready to withdraw."), ""),
    ]
    guild = [
        (t("我想办一个行会，名单上先放这三位判官。", "I want to start a guild. Put these three judges on the roster to begin."), filechip(DOC, t("判官名单.txt", "judges.txt"), t("3 个地址", "3 addresses")),
         t("名单写好了。三位的账本我都查过，记录完整，也没有拖着不判的案子。发布大约要 0.0003 ETH 手续费，可以发吗？", "The roster is ready. I checked all three ledgers: complete records, and no cases left waiting for a ruling. Publishing costs about 0.0003 ETH in fees. OK to publish?"), ""),
        (t("发吧。", "Go ahead."), "",
         t("发布好了。以后你的行会接下哪个场所的案子，就从这三位里抽一位来判。", "Published. Whenever your guild takes on cases from a venue, one of these three is drawn to judge each one."), ""),
        (t("有当事人投诉 0x5c1e…a07d 拖着不判，帮我看看。", "A party says 0x5c1e…a07d is sitting on a case. Can you look into it?"), filechip(DOC, t("投诉.json", "complaint.json"), t("当事人签名 · 2 KB", "Signed by a party · 2 KB")),
         t("查过了，投诉确实是那件案子的当事人签的，那件案子也确实超过约定的期限三天还没判。要不要把这位判官移出名单？", "I checked. The complaint really was signed by a party to that case, and the case is three days past the agreed deadline with no ruling. Shall I take this judge off the roster?"), ""),
        (t("移出吧，理由就写拖着不判。", "Yes, take them off. Reason: no ruling in time."), "",
         t("新名单发布了，上面写明了移除的是谁、依据哪份投诉、为什么。从现在起，这位判官不会再从你的行会接到新案子。", "The new roster is published, saying who was removed, on which complaint and why. From now on, this judge gets no new cases through your guild."), ""),
    ]
    verifier = [
        (t("判官发来一份派遣书，帮我看看。", "A judge sent me a dispatch note. Can you look at it?"), filechip(DOC, t("派遣书 · 咖啡机案", "Dispatch note · coffee machine case"), t("判官签名 · 3 KB", "Signed by the judge · 3 KB")),
         t("看过了，确实是判官本人签的。要你上门看一台咖啡机：买家说不能加热，卖家说发货时是好的。11 月 30 日前交报告。要接吗？", "Checked: the judge really signed it. You’re to visit and look at a coffee machine: the buyer says it won’t heat, the seller says it worked when it shipped. The report is due by 30 November. Take it on?"), ""),
        (t("接。开一张出门凭证，上门时给对方看。", "Yes. Make me an exit pass to show at the door."), "",
         t("开好了，是一份带码的 PDF。对方用 Galeed 扫一下码，就能核对你确实是受派遣来的。", "Done, a PDF with a code. They scan the code with Galeed and can check you really were dispatched."),
         filechip(DOC, t("出门凭证.pdf", "exit-pass.pdf"), t("PDF · 带核验码", "PDF · with a check code"))),
        (t("看完了，机器确实不能加热。照片在这儿，帮我写报告。", "Done. The machine really won’t heat. Here are the photos; write the report."), filechip(BOX, t("现场照片.zip", "site-photos.zip"), t("4 张 · 12 MB", "4 photos · 12 MB")),
         t("报告写好了，照你的流程，必拍的几项都齐了。照片加密后只有判官能打开。你过目没问题，我就签名交给判官。", "The report is written, and every shot your procedure requires is there. The photos are encrypted so only the judge can open them. Have a look; if it’s right, I’ll sign it and hand it to the judge."), ""),
        (t("签吧。", "Sign it."), "",
         t("签好交给判官了，报告的提交也已经放到区块链上，这件任务完成。", "Signed and handed to the judge, and the report’s submission is on the blockchain. The task is done."), ""),
    ]
    # ── ERAVON 的两段示意对话:卖家与买家;金额、块号与地址都是示例 ──
    def chip(label, code): return f'<span class="att gcode"><i>{label}</i><code>{code}</code></span>'
    LINK = "eravon://open?e=AQHf3xQe8b…Vt2LkR9a"
    link = chip(t("付款链接", "Payment link"), LINK)
    sell = [
        (t("我想卖这本电子书，30 USDC，三天内发货，买家有七天确认。判官就用我之前加的那两位。帮我挂出去吧。", "I want to sell this e-book for 30 USDC. I’ll send it within three days, and the buyer gets seven days to confirm. Use the two judges I added before. Put it up for sale."),
         filechip(DOC, t("商品说明.md", "product-description.md"), "Markdown · 4 KB"),
         t("挂好了。下面是付款链接，发给买家就能下单，二维码我也存了一份。", "It’s up. Here’s the payment link: send it to buyers and they can order. I saved a QR code too."), link),
        (t("有人买了吗？", "Has anyone bought it?"), "",
         t("有，一位买家付了 30 USDC，钱先托管在这一单里，判官也接了这单。你在 11 月 29 日前发货就行。", "Yes, a buyer paid 30 USDC. The money is held for this order, and the judge has taken it on. Send the book by 29 November."), ""),
        (t("书稿在这儿，帮我交货。", "Here’s the manuscript. Please deliver it."), filechip(DOC, t("书稿-终版.epub", "manuscript-final.epub"), "EPUB · 1.8 MB"),
         t("交货记下了。书稿请你自己发给买家，我这边只留一份能核对的记录。买家从现在起有七天确认。", "Delivery is recorded. Send the file to the buyer yourself; I keep only a record it can be checked against. The buyer now has seven days to confirm."), ""),
        (t("买家确认收到了吗？", "Has the buyer confirmed?"), "",
         t("确认了。30 USDC 已经到你的收款地址，先押着的保证金也退回来了，这一单完成。", "Yes. The 30 USDC is at your payout address, the deposit you put up came back, and the order is done."), ""),
    ]
    buy = [
        (t("卖家发来一个付款链接，帮我看看能不能放心付。", "A seller sent me this payment link. Is it safe to pay?"), link,
         t("查过了，没问题：链接确实是卖家本人发的，商品还在卖，判官的信息也都对得上。卖的是一本电子书，30 USDC，三天内发货，收到后有七天确认，可以从两位判官里选一位。", "Checked, and it’s fine: the link really comes from the seller, the item is still for sale, and the judges’ details check out. It’s an e-book for 30 USDC, sent within three days, with seven days to confirm once it arrives. You can pick one of two judges."), ""),
        (t("选第一位判官，付款吧。", "Take the first judge and pay."), "",
         t("好的。我会从你的钱包付 30 USDC，钱先托管在这一单里，等你确认收货才给卖家。另外要花大约 0.0004 ETH 的手续费。可以付吗？", "Sure. I’ll pay 30 USDC from your wallet. The money is held for this order and goes to the seller only after you confirm you got the book. There’s also a fee of about 0.0004 ETH. OK to pay?"), ""),
        (t("可以。", "Yes."), "",
         t("付好了，卖家那边也接了单。收据和订单我都存好了，有事随时问我。", "Paid, and the seller has the order. I’ve saved the receipt and the order, so ask me anytime."), ""),
        (t("书收到了，内容没问题，确认收货吧。", "The book arrived and it’s fine. Confirm I got it."), "",
         t("已确认收货，30 USDC 付给了卖家，这一单完成。", "Done. The 30 USDC went to the seller, and the order is complete."), ""),
    ]
    ZK = {"p": "zikaron", "i": "", "repo": REPO, "ver": VER, "minor": MINOR, "files": FILES, "dl": APP,
          "name": '<span class="zk">Zikaron</span>', "tag": t("留证基础设施", "Evidence infrastructure"),
          "install": zk_install, "side": zk_side, "prompts": {"cloud": rd("agent-prompt"), "local": rd("agent-prompt-local")},
          "need": {"android": t("需要 arm64 的安卓手机，Android 11 或更新的版本。命令行与 AI 控制在电脑版里。", "Needs an arm64 Android phone with Android 11 or later. The command line and AI control are in the desktop app."),
                   "linux": t("桌面版需要 x86_64 的 Linux，glibc 2.31 或更新（Ubuntu 20.04、Debian 11 起）。服务器包有 x86_64 与 aarch64 两种，静态链接，不依赖系统库。", "The desktop app needs x86_64 Linux with glibc 2.31 or later (Ubuntu 20.04, Debian 11 and up). The server package comes for x86_64 and aarch64, statically linked, with no system libraries to depend on.")},
          "needs": {"cloud": t("交给有云端电脑的 AI Agent，它会自己装好。", "Give it to an AI Agent with a cloud computer; it sets itself up."),
                    "local": t("交给你电脑上的 AI Agent，它会带你装好客户端，再把自己接上。", "Give it to the AI Agent on your computer; it walks you through the app, then connects itself to it.")},
          "ai": ("docs/wiki/ai.html", t("AI 代理与远程操作", "AI Agents and remote operation")),
          "trio": t("云端电脑上的、或你电脑上的 AI Agent 都行，提示词各有一份。它会照着装好，进入可用状态。", "One on a cloud computer or on your own; there is a prompt for each. It follows it and gets ready to work."),
          "trio3": t("往它给你的地址充一点 ETH 付 gas，之后用平常的话让它做事。", "Send a little ETH for gas to the address it gives you, then ask in plain words."),
          "chats": ((t("存证", "Record"), rec), (t("授权", "Grant"), grt)),
          "notes": (t("云端电脑上，AI Agent 用一把专用的密钥写账本，地址里只放够付 gas 的少量 ETH。", "On a cloud computer, the AI Agent writes the ledger with a dedicated key; keep only enough ETH for gas at its address."),
                    t("你电脑上，私钥留在客户端的密钥库里。可以在「设置 › 命令行与 AI 控制」把「命令行上链」设为「仅加入队列」，AI Agent 要上链的记录都先进待上链队列，等你在桌面上发；经凭据时，AI Agent 凭你给它的一把程序钥工作，有效期由你自己选，拿到程序钥的程序都能用上这份凭据，用不着时到同一页删掉那一把，或关掉开关。", "On your own computer, the private key stays in the app’s key store. Under Settings › Command line and AI control you can set “Putting on chain from the command line” to “Queue only”, so whatever the AI Agent puts on chain waits in the queue until you send it on the desktop; with a credential, the AI Agent works with a program key you give it, for as long as you choose, and any program holding that key can use the credential, so once you are done, delete that key on the same page or turn the switch off."),
                    t("想让私钥留在自己电脑上，装上", "To keep the private key on your own computer, install the ") + '<button type="button" class="tomode" data-mode="desktop">' + t("桌面客户端", "desktop app") + "</button>" + t("，再让 AI Agent 经桌面或凭据替你做。提示词第 6 条写了它怎样带你换过去：把账本带进桌面，再在桌面上换钥。", " and let the AI Agent work for you through the desktop or with a credential. Step 6 of the prompt has it walk you through the switch: bring the ledger into the desktop, then change keys there."),
                    t("新版本发布时，AI Agent 照提示词第 5 条告诉你，经你同意后升级。", "When a new version comes out, the AI Agent tells you by step 5 of the prompt and upgrades once you agree.")),
          "next": (("docs/wiki/start.html", t("上手", "Getting started"), "Wiki"), ("docs/dev/verify.html", t("校验", "Checksums"), t("开发者指南", "Developer guide")), (REPO, t("源码", "Source"), "GitHub · kaptonia/zikaron"))}
    GL = {"p": "galeed", "i": "galeed-", "repo": GREPO, "ver": GVER, "minor": GMINOR, "files": GFILES, "dl": GAPP,
          "name": '<span class="zk">Galeed</span>', "tag": t("契约与仲裁基础设施", "Covenant and arbitration infrastructure"),
          "install": gl_install, "side": gl_side, "prompts": {"cloud": rd("galeed-prompt"), "local": rd("galeed-prompt-local")},
          "need": {"linux": t("桌面版需要 x86_64 的 Linux，glibc 2.31 或更新（Ubuntu 20.04、Debian 11 起）。服务器包有 x86_64 与 aarch64 两种，静态链接，不依赖系统库。", "The desktop app needs x86_64 Linux with glibc 2.31 or later (Ubuntu 20.04, Debian 11 and up). The server package comes for x86_64 and aarch64, statically linked, with no system libraries to depend on.")},
          "needs": {"cloud": t("交给有云端电脑的 AI Agent，它会自己装好。", "Give it to an AI Agent with a cloud computer; it sets itself up."),
                    "local": t("交给你电脑上的 AI Agent，它会带你装好客户端，再把自己接上。", "Give it to the AI Agent on your computer; it walks you through the app, then connects itself to it.")},
          "ai": ("docs/wiki/galeed-ai.html", t("AI 代理", "AI agents")),
          "trio": t("云端电脑上的、或你电脑上的 AI Agent 都行，提示词各有一份。它会照着装好，问清你要开哪一席。", "One on a cloud computer or on your own; there is a prompt for each. It follows it, sets itself up and asks which seat you want to open."),
          "trio3": t("往它给你的席位地址充一点 ETH 付 gas，之后用平常的话让它写约法、接案或编名单。", "Send a little ETH for gas to the seat address it gives you, then ask in plain words to write a covenant, take a case or build a roster."),
          "chats": ((t("判官", "Judge"), judge), (t("行会", "Guild"), guild), (t("验证人", "Verifier"), verifier)),
          "notes": (t("云端电脑上，AI Agent 用一把专用的席位钥写账本，钥存在只有它能读的文件里；地址里只放够付 gas 的少量 ETH。", "On a cloud computer, the AI Agent writes the ledger with a dedicated seat key, kept in a file only it can read; keep only enough ETH for gas at its address."),
                    t("你电脑上，私钥留在客户端的密钥库里。可以在「设置 › 命令行与 AI 控制」把「命令行上链」设为「仅加入队列」，AI Agent 要上链的记录都先进待上链队列，等你在桌面上发；经凭据时，AI Agent 凭你给它的一把程序钥工作，有效期由你自己选，用不着时到同一页删掉那一把，或关掉开关。", "On your own computer, the private keys stay in the app’s key store. Under Settings › Command line and AI control you can set “Putting on chain from the command line” to “Queue only”, so whatever the AI Agent puts on chain waits in the queue until you send it on the desktop; with a credential, the AI Agent works with a program key you give it, for as long as you choose, and once you are done, delete that key on the same page or turn the switch off."),
                    t("想让私钥留在自己电脑上，装上", "To keep the private keys on your own computer, install the ") + '<button type="button" class="tomode" data-mode="desktop">' + t("桌面客户端", "desktop app") + "</button>" + t("，再让 AI Agent 经桌面或凭据替你做。提示词第 6 条写了它怎样带你换过去：把钥和账本带进桌面，再在桌面上换钥。", " and let the AI Agent work for you through the desktop or with a credential. Step 6 of the prompt has it walk you through the switch: bring the key and the ledger into the desktop, then change keys there."),
                    t("新版本发布时，AI Agent 照提示词第 5 条告诉你，经你同意后升级。", "When a new version comes out, the AI Agent tells you by step 5 of the prompt and upgrades once you agree.")),
          "next": (("docs/wiki/galeed-start.html", t("上手", "Getting started"), "Wiki"), ("docs/dev/galeed-verify.html", t("校验", "Checksums"), t("开发者指南", "Developer guide")), (GREPO, t("源码", "Source"), "GitHub · kaptonia/galeed"))}
    ER = {"p": "eravon", "i": "eravon-", "repo": EREPO, "ver": EVER, "minor": EMINOR, "files": EFILES, "dl": EAPP,
          "name": '<span class="zk">Eravon</span>', "tag": t("托管交易基础设施", "Escrow trade infrastructure"),
          "install": er_install, "side": er_side, "prompts": {"cloud": rd("eravon-prompt"), "local": rd("eravon-prompt-local")},
          "need": {"linux": t("桌面版需要 x86_64 的 Linux，glibc 2.31 或更新（Ubuntu 20.04、Debian 11 起）。服务器包有 x86_64 与 aarch64 两种，静态链接，不依赖系统库。", "The desktop app needs x86_64 Linux with glibc 2.31 or later (Ubuntu 20.04, Debian 11 and up). The server package comes for x86_64 and aarch64, statically linked, with no system libraries to depend on.")},
          "needs": {"cloud": t("交给有云端电脑的 AI Agent，它会自己装好。", "Give it to an AI Agent with a cloud computer; it sets itself up."),
                    "local": t("交给你电脑上的 AI Agent，它会带你装好客户端，再把自己接上。", "Give it to the AI Agent on your computer; it walks you through the app, then connects itself to it.")},
          "ai": ("docs/wiki/eravon-ai.html", t("AI 代理", "AI agents")),
          "trio": t("云端电脑上的、或你电脑上的 AI Agent 都行，提示词各有一份。它会照着装好，问清你做卖家还是买家。", "One on a cloud computer or on your own; there is a prompt for each. It follows it, sets itself up and asks whether you sell or buy."),
          "trio3": t("往它给你的地址充一点 ETH 付 gas，买家再备好结算币，之后用平常的话让它上架、付款或交付。", "Send a little ETH for gas to the address it gives you, and as a buyer the settlement token too, then ask in plain words to list, pay or deliver."),
          "chats": ((t("卖家", "Seller"), sell), (t("买家", "Buyer"), buy)),
          "notes": (t("云端电脑上，AI Agent 用命令行建的金库替你签名，口令与助记词存在只有它能读的文件里；地址里只放手头这几单够用的 ETH 与结算币。", "On a cloud computer, the AI Agent signs with a vault it set up with the command line, its passcode and recovery words in files only it can read; keep only enough ETH and settlement token at the address for the orders at hand."),
                    t("你电脑上，钱包与私钥留在客户端的金库里。经桌面时，可以把桌面的「命令行上链」设为「仅加入队列」，每一笔要签或要发的请求先在桌面上等你同意；经凭据时，AI Agent 凭你给它的一把程序钥工作，有效期由你自己选，用不着时到「设置 › 命令行与 AI 控制」删掉那一把，或关掉开关。", "On your own computer, the wallet and private keys stay in the app’s vault. Through the desktop, you can set the desktop’s “Putting on chain from the command line” to “Queue only”, so every request that signs or sends waits on the desktop for your approval; with a credential, the AI Agent works with a program key you give it, for as long as you choose, and once you are done, delete that key or turn the switch off in Settings › Command line and AI control."),
                    t("想让钱包留在自己电脑上，装上", "To keep the wallet on your own computer, install the ") + '<button type="button" class="tomode" data-mode="desktop">' + t("桌面客户端", "desktop app") + "</button>" + t("，再让 AI Agent 经桌面或凭据替你做。提示词第 6 条写了它怎样带你换过去：导出整机备份，在桌面上恢复，再换钥。", " and let the AI Agent work for you through the desktop or with a credential. Step 6 of the prompt has it walk you through the switch: export a whole-machine backup, restore it on the desktop, then change keys."),
                    t("新版本发布时，AI Agent 照提示词第 5 条告诉你，经你同意后升级。", "When a new version comes out, the AI Agent tells you by step 5 of the prompt and upgrades once you agree.")),
          "next": (("docs/wiki/eravon-start.html", t("上手", "Getting started"), "Wiki"), ("docs/dev/eravon-verify.html", t("校验", "Checksums"), t("开发者指南", "Developer guide")), (EREPO, t("源码", "Source"), "GitHub · kaptonia/eravon"))}
    # 每个产品一页,地址各自独立;页签是三页之间的链接,当前一页的那个点亮
    D = {"zikaron": ZK, "galeed": GL, "eravon": ER}[prod]
    tabs = "".join(f'<button type="button" role="tab" aria-selected="{"true" if x == prod else "false"}" tabindex="0" data-p="{x}" data-href="{x}.html">{Z(PROJ[x])}</button>' for x in PROJ)
    pane_ = re.sub(r'<section data-p="(\w+)">', lambda y: f'<section class="pane" role="tabpanel" data-p="{y.group(1)}">', pane(D), count=1)
    body = f"""<main class="dl" data-scene="dl" data-mode="agent" data-low="agent" data-pv="cloud"><div class="frame-w">
<h1 class="rise" style="--k:0">{t("使用", "Use")}</h1>
<div class="proj" data-fixed="{prod}"><div class="ptabs pline" role="tablist" aria-label="{t("产品", "Product")}"><span class="pind" aria-hidden="true"></span>{tabs}</div>{pane_}</div>
</div></main>
"""
    # 这一页在 use/ 下,比站根深一层:正文里指向站内的相对地址都往上走一层
    body = re.sub(r'(?<![\w-])(href|src)="(?!https?:|#|/|\.\./|mailto:|data:|eravon:)', r'\1="../', body)
    return head(f'{t("使用", "Use")} {PROJ[prod]} · {t(*TITLE)}', rel, 1, canvas=canvas("download", 1), desc=t("通过 AI Agent 使用，或下载客户端。", "Use it through an AI Agent, or download the app.")) + top(rel, 1, "download", prod) + body + close(1, ("paint.js", "scenes.js", "sand.js", "site.js"))

def use_hub():
    """旧地址 use.html:地址里带产品名(#galeed、#galeed-files)的去那一页;带 Zikaron 的锚(#install、#check 等)去 Zikaron;
    只带用法或系统(#desktop、#macos)或什么都不带的,去上次看的那一个,没有就去 Zikaron。# 后面的照带过去"""
    js = ("var P=['zikaron','galeed','eravon'],K=['agent','desktop','macos','windows','linux',''],h=location.hash.slice(1),p=null;"
          "P.forEach(function(x){if(h===x||h.indexOf(x+'-')===0)p=x});"
          "if(!p&&K.indexOf(h)<0)p='zikaron';"
          "if(!p){try{p=localStorage.getItem('proj')}catch(e){}if(P.indexOf(p)<0)p='zikaron'}"
          "location.replace('use/'+p+'.html'+(h&&h!==p?'#'+h:''))")
    return (f'<!doctype html><html lang="{t("zh-CN", "en")}"><head><meta charset="utf-8"><title>{t("使用", "Use")}</title>'
            f'<meta name="robots" content="noindex"><link rel="canonical" href="use/zikaron.html">'
            f'<script>{js}</script><noscript><meta http-equiv="refresh" content="0; url=use/zikaron.html"></noscript></head>'
            f'<body><p><a href="use/zikaron.html">Zikaron</a> · <a href="use/galeed.html">Galeed</a> · <a href="use/eravon.html">Eravon</a></p></body></html>\n')

# ───────── 文档:两个空间,一页一档 ─────────
# 每组:(中文组名, 英文组名, [页名…]);页的标题写在各档档头
# 文档分两层:项目一层的页直接列出(原理按节分成单页,收成可以折叠的一组);每个产品一组,可以折叠,组里可再分几段。以后多一个产品,在 PROJ 与各空间里各加一组
PROJ = {"zikaron": "Zikaron", "galeed": "Galeed", "eravon": "Eravon"}
NAV = {
    "wiki": [{"label": ("开始", "Start"), "pages": ["index"]},
             {"fold": "principles", "label": ("原理", "Principles"), "parts": [(None, ["principles"] + [f"principles-{x}" for x in ("cost", "failure", "apart", "now", "truth", "river", "rules", "limits")])]},
             {"proj": "zikaron", "parts": [(None, ["zikaron", "start", "persona", "ledger", "grants", "kits", "verify", "evidence", "keys", "cli", "ai", "alerts"])]},
             {"proj": "galeed", "parts": [(None, ["galeed", "galeed-start", "galeed-cases", "galeed-judge", "galeed-guild", "galeed-verifier", "galeed-verify", "galeed-ledger", "galeed-trust", "galeed-referral", "galeed-keys", "galeed-cli", "galeed-ai", "galeed-alerts"])]},
             {"proj": "eravon", "parts": [(None, ["eravon", "eravon-start", "eravon-flow", "eravon-goods", "eravon-sell", "eravon-pay", "eravon-buy", "eravon-messages", "eravon-judges", "eravon-dispute", "eravon-deposit", "eravon-wallet", "eravon-export", "eravon-keys", "eravon-cli", "eravon-ai", "eravon-alerts"])]},
             {"label": ("参考", "Reference"), "pages": ["faq", "glossary"]}],
    "dev": [{"label": ("开始", "Start"), "pages": ["index"]},
            {"proj": "zikaron", "parts": [(("开发", "Build"), ["verify", "build", "layout", "cli", "zikaron-law", "contract", "formats", "integrate"]),
                                          (("维护", "Maintain"), ["contributing", "compat", "security", "release", "zikaron-fork"])]},
            {"proj": "galeed", "parts": [(("开发", "Build"), ["galeed-verify", "galeed-build", "galeed-layout", "galeed-cli", "galeed-law", "galeed-contract", "galeed-venue", "galeed-formats", "galeed-integrate"]),
                                         (("维护", "Maintain"), ["galeed-contributing", "galeed-compat", "galeed-security", "galeed-release", "galeed-fork"])]},
            {"proj": "eravon", "parts": [(("开发", "Build"), ["eravon-verify", "eravon-build", "eravon-layout", "eravon-cli", "eravon-law", "eravon-contract", "eravon-formats", "eravon-integrate"]),
                                         (("维护", "Maintain"), ["eravon-contributing", "eravon-compat", "eravon-security", "eravon-release", "eravon-fork"])]}],
    # 关于 Kaptonia:开发者本人的信息、链接与文章
    "about": [{"label": ("关于 Kaptonia", "About Kaptonia"), "pages": ["index", "links"], "nokick": True},
              {"label": ("作品", "Works"), "pages": []},
              {"fold": "essays", "label": ("文章", "Essays"), "closed": True, "parts": [(None, ["essay-subprime", "essay-will", "essay-trust", "essay-bolshevik", "essay-natives", "essay-twilight", "essay-debt", "essay-scissors", "essay-cycle", "essay-state", "essay-gold"])]}],
}
def pages(space):
    return [x for g in NAV[space] for x in (g["pages"] if "pages" in g else [y for _, ss in g["parts"] for y in ss])]
def kick_of(space, slug):   # 正文顶上的一行:空间 · 组名;组标了 nokick 的只写空间
    g = next((g for g in NAV[space] if slug in pages_of(g)), None)
    return t(*SPACE[space]) + ("" if g and g.get("nokick") else f" · {group_of(space, slug)}")
def group_of(space, slug):
    for g in NAV[space]:
        if slug in pages_of(g): return Z(PROJ[g["proj"]]) if "proj" in g else t(*g["label"])
def pages_of(g): return g["pages"] if "pages" in g else [y for _, ss in g["parts"] for y in ss]
CHEV = '<svg class="cv" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3.5 10.5 8 6 12.5"/></svg>'
def sidebar(space, slug, labels, dates=None):
    def link(s):
        d = (dates or {}).get(s)
        return f'<a href="{s}.html"{" class=on aria-current=page" if s == slug else ""}>{f"<span class=ed>{d}</span>" if d else ""}{Z(labels[s])}</a>'
    out = ""
    for g in NAV[space]:
        if "pages" in g:
            out += f'<div class="sg"><div class="g">{t(*g["label"])}</div>' + "".join(link(x) for x in g["pages"]) + "</div>"
            continue
        # 可以折叠的一组:每个产品一组;原理一篇也按节分成单页,收成一组
        pj = g.get("proj") or g["fold"]
        name = Z(PROJ[pj]) if "proj" in g else t(*g["label"])
        body = "".join((f'<div class="g2">{t(*lab)}</div>' if lab else "") + "".join(link(x) for x in ss) for lab, ss in g["parts"])
        # 文章一组:滚轮窗,高 15 行,当前一篇居中,两头渐隐(site.js 的 wheelOf)
        if g.get("closed"): body = f'<div class="wheel"><div class="wheel-i">{body}</div></div>'

        shut = g.get("closed") and slug not in pages_of(g)
        out += (f'<div class="sp{"" if "proj" in g else " fold"}{" closed" if shut else ""}" data-proj="{pj}"><button class="sp-h" type="button" aria-expanded="{"false" if shut else "true"}" aria-controls="sp-{pj}">{name}{CHEV}</button>'
                f'<div class="sp-b" id="sp-{pj}"><div class="sp-c"><div class="sp-i">{body}</div></div></div></div>')
    return out
# 按产品分的选项卡:内容里写 <div class="proj"><section data-p="zikaron">…</section></div><!--/proj-->,生成时补上选项卡
def projtabs(body):
    def rep(m):
        inner = m.group(1); ids = re.findall(r'<section data-p="(\w+)">', inner)
        tabs = "".join(f'<button type="button" role="tab" id="t-{x}" aria-controls="p-{x}" aria-selected="{"true" if k == 0 else "false"}" tabindex="{0 if k == 0 else -1}" data-p="{x}">{Z(PROJ[x])}</button>' for k, x in enumerate(ids))
        inner = re.sub(r'<section data-p="(\w+)">', lambda y: f'<section class="pane" role="tabpanel" id="p-{y.group(1)}" aria-labelledby="t-{y.group(1)}" data-p="{y.group(1)}"{"" if y.group(1) == ids[0] else " hidden"}>', inner)
        return f'<div class="proj"><div class="ptabs pline" role="tablist" aria-label="{t("产品", "Product")}"><span class="pind" aria-hidden="true"></span>{tabs}</div>{inner}</div>'
    return re.sub(r'<div class="proj">(.*?)</div><!--/proj-->', rep, body, flags=re.S)
SPACE = {"wiki": ("Wiki", "Wiki"), "dev": ("开发者指南", "Developer guide"), "about": ("关于", "About")}
VARS = {"REPO": REPO, "CORE": CORE, "KIT": KIT, "CORE2": CORE2, "KIT2": KIT2, "FACE1": FACE1, "REVOKE": REVOKE[0], "REVOKE_SEP": REVOKE[1], "REVOKE_HASH": REVOKE_HASH, "BOOK": BOOK, "BOOK_HASH": BOOK_HASH, "CODEHASH": CODEHASH, "VER": VER, "FILE0": FILES[0][0], "MAINNET": MAINNET[0], "SEPOLIA": SEPOLIA[0],
        "Z": '<b class="zk">Zikaron</b>', "G": '<b class="zk">Galeed</b>', "GREPO": GREPO, "E": '<b class="zk">Eravon</b>', "EREPO": EREPO, "E_TERMS": E_TERMS, "E_LINK": E_LINK, "E_DOSSIER": E_DOSSIER, "E_LOGIC": E_LOGIC, "E_LOGIC_INIT": E_LOGIC_INIT, "E_PROXY_HASH": E_PROXY_HASH, "E_PANEL": E_PANEL, "E_PANEL_HASH": E_PANEL_HASH, "E_VERIFIER": E_VERIFIER, "E_VERIFIER_HASH": E_VERIFIER_HASH, "E_BOARD": E_BOARD, "E_BOARD_HASH": E_BOARD_HASH, "E_SEPOLIA_START": E_SEPOLIA_START, "E_OP_START": E_OP_START, "E_MAINNET_START": E_MAINNET_START,
        "G_CORE": G_CORE, "G_ROSTER": G_ROSTER, "G_PAPERS": G_PAPERS, "G_EVIDENCE": G_EVIDENCE, "G_EVIDENCE2": G_EVIDENCE2, "G_VENUE": G_VENUE, "G_PAYOUT": G_PAYOUT, "G_REGISTRY": G_REGISTRY, "G_REGISTRY_HASH": G_REGISTRY_HASH, "G_SEPOLIA_START": G_SEPOLIA_START, "G_MAINNET_START": G_MAINNET_START, "G_ROUTER_HASH": G_ROUTER_HASH, "G_ROUTER_INIT": G_ROUTER_INIT}

def load(space, slug):
    raw = (HERE / "content" / space / f"{slug}.{L}.html").read_text(encoding="utf-8")
    m = re.match(r"<!--(.*?)-->\s*", raw, re.S)
    meta = {k.strip(): v.strip() for k, v in (ln.split(":", 1) for ln in m.group(1).strip().splitlines())}
    body = raw[m.end():]
    body = re.sub(r"\{\{(\w+)\}\}", lambda x: VARS[x.group(1)], body)
    # 短的表格格子与行内代码不折行:格子十二个字以内、代码二十四个字以内(按看得见的字数,实体算一个字)
    def seen(h): return len(re.sub(r"&[#\w]+;", "x", re.sub(r"<[^>]+>", "", h)).strip())
    body = re.sub(r"<td>(.*?)</td>", lambda x: f'<td class="nw">{x.group(1)}</td>' if seen(x.group(1)) <= 12 else x.group(0), body, flags=re.S)
    body = re.sub(r"<code>([^<]*)</code>", lambda x: f'<code class="nw">{x.group(1)}</code>' if seen(x.group(1)) <= 24 else x.group(0), body)
    body = re.sub(r"\{\{code:\n(.*?)\n\}\}", lambda x: cmd(x.group(1), True), body, flags=re.S)
    body = re.sub(r"\{\{cmd:(.*?)\}\}", lambda x: cmd(x.group(1)), body, flags=re.S)
    assert "{{" not in body, (space, slug, L, body[body.index("{{"):][:60])
    return meta, projtabs(grouped(body))

# 连排的分组表(组名一行、紧跟一张表)合成一张表:每组仍以组名与表头开头,各列在整串里对齐
GROUP = re.compile(r'<div class="g3">([^<]*)</div>\s*<div class="tw"><table><thead>(.*?)</thead><tbody>(.*?)</tbody></table></div>', re.S)
def grouped(body):
    out, last, run = [], 0, []
    def flush():
        if not run: return
        parts = []
        for k, (label, head, rows) in enumerate(run):
            n = head.count("<th")
            parts.append(f'<tbody><tr class="gl{" g0" if k == 0 else ""}"><th colspan="{n}">{label}</th></tr>{head.replace("<tr>", '<tr class="gh">', 1)}{rows}</tbody>')
        out.append('<div class="tw"><table class="grp">' + "".join(parts) + "</table></div>")
        run.clear()
    for m in GROUP.finditer(body):
        gap = body[last:m.start()]
        if run and gap.strip(): flush()
        if not run: out.append(gap)
        run.append(m.groups()); last = m.end()
    flush(); out.append(body[last:])
    return "".join(out)

def docpage(space, slug):
    depth, rel = 2, f"docs/{space}/{slug}.html"
    meta, inner = load(space, slug)
    # 原理各页:说明屏的画已经画好的(ill/principles/<名>.jpg),在这一屏末尾挂一个画框;还没画的一屏留白。
    # 只放画的一屏(全篇最后的蒲公英)不挂画框,画铺满全屏(清楚一些的 <名>.solo.jpg)
    def art(m):
        solo = "solo" in m.group(2)
        f = f"ill/principles/{m.group(3)}{'.solo' if solo else ''}.jpg"
        if not (HERE / f).exists(): return m.group(0)
        # 画的地址带内容指纹:换了画就换地址,浏览器不会沿用旧图
        if solo: return m.group(1) + f'<img class="pbg" src="{root(depth)}{ver(f)}" alt="" aria-hidden="true" loading="lazy" decoding="async"></section>'
        return m.group(1) + f'<figure class="fr"><span class="fr-m"><img src="{root(depth)}{ver(f)}" alt="" loading="lazy" decoding="async"></span></figure></section>'
    inner = re.sub(r'(<section class="ps pg([^"]*)" data-art="(\w+)">.*?)</section>', art, inner, flags=re.S)
    order = pages(space)
    metas = {x: load(space, x)[0] for x in order}
    titles = {x: m["title"] for x, m in metas.items()}
    labels = {x: m.get("nav", m["title"]) for x, m in metas.items()}
    dates = {x: m["date"] for x, m in metas.items() if "date" in m}
    # 本页目录:选项卡里的小标题带上所属产品,换产品时目录跟着换
    panes = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r'<section class="pane"[^>]*data-p="(\w+)"[^>]*>.*?</section>', inner, re.S)]
    # 目录取各节小标题;原理各页右侧不放目录,那一栏留给画框(各小节的 data-t 只作展签)
    toc = [(m.group(1), m.group(2), next((p for a, b, p in panes if a < m.start() < b), None)) for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', inner)]
    here = t("本页", "On this page")
    # 目录总占着右边一栏(小节不足两个时是空的),连读时换页只换里面的内容
    links = "".join(f'<a href="#{i}"{f" data-p={p}" if p else ""}{" hidden" if p and p != panes[0][2] else ""}>{plain(h)}</a>' for i, h, p in toc)
    # 文章页的目录是一个滚轮窗:只露 15 行,当前一章居中,两头渐隐;到了第一条或最后一条就停住(site.js 的 wheel)
    if space == "about" and slug.startswith("essay-"): links = f'<div class="wheel"><div class="wheel-i">{links}</div></div>'
    toc_html = (f'<nav class="toc" aria-label="{here}">' + ((f'<div class="g">{here}</div>' + links) if len(toc) > 1 else "") + '</nav>')
    i = order.index(slug)
    prev, nxt = (order[i - 1] if i else None), (order[i + 1] if i + 1 < len(order) else None)
    pn = ('<div class="pn">' + (f'<a href="{prev}.html"><span>{t("上一页", "Previous")}</span>{Z(titles[prev])}</a>' if prev else '<span></span>')
          + (f'<a class="nx" href="{nxt}.html"><span>{t("下一页", "Next")}</span>{Z(titles[nxt])}</a>' if nxt else '') + '</div>')
    h = home(depth)
    tabs = f'<div class="dtabs"><a href="../wiki/index.html"{" class=on" if space == "wiki" else ""}>Wiki</a><a href="../dev/index.html"{" class=on" if space == "dev" else ""}>{DEV()}</a><a href="../about/index.html"{" class=on" if space == "about" else ""}>{ABOUT()}</a></div>'
    lede = re.search(r'<p class="lede">(.*?)</p>', inner, re.S)
    # 折叠过的产品组在画出来之前就收起,不闪;当前页所在的一组总是展开
    keep = ("<script>(function(){try{var s=JSON.parse(localStorage.getItem('side:" + space + "')||'{}');"
            "document.querySelectorAll('.side .sp').forEach(function(g){var v=s[g.getAttribute('data-proj')];if(v===0&&!g.querySelector('a.on')){g.classList.add('closed');g.firstChild.setAttribute('aria-expanded','false')}else if(v===1){g.classList.remove('closed');g.firstChild.setAttribute('aria-expanded','true')}})}catch(e){}})()</script>")
    # 从文档以外的页进来(首页、下载页、直接打开):没有页面过渡,正文照文档页之间切换的样子从下方淡入浮上,侧栏与目录淡入。要在第一次绘制之前挂上,所以放在页头
    # 原理各页一屏一屏淡入:字先藏着,由 site.js 接手;脚本三秒还没来,照常显示
    enter = ("<script>(function(){var R=document.documentElement;R.classList.add('enter','ps-js');setTimeout(function(){if(!R.classList.contains('ps-live'))R.classList.remove('ps-js')},3000);"
             "addEventListener('pagereveal',function(e){if(e.viewTransition)R.classList.remove('enter')})})()</script>")
    # 文档页之间的跳转走浏览器的页面过渡(两头都要开这个开关):页眉与侧栏不动,正文淡出淡入
    return (head(f'{plain(meta["title"])} · {t(*SPACE[space])}', rel, depth, "doc-page", desc=lede.group(1) if lede else None).replace("</head>", "<style>@view-transition{navigation:auto}</style>" + enter + "</head>", 1)
            + f"""<header class="top dtop"><div class="frame-w">
  <div class="dleft"><a class="handle" href="{h}index.html">@kaptonia</a>{tabs}</div>
  <nav class="nav"><a href="{h}index.html">{t("回到首页", "Back to home")}</a>{lang_link(rel, depth)}</nav>
</div></header>
<div class="dwrap"><aside class="side" data-space="{space}"><button class="side-t" type="button" aria-expanded="false" data-side><span>{t("目录", "Contents")}</span><b>{Z(labels[slug])}</b>{CHEV}</button><div class="side-in"><div class="side-ii">{sidebar(space, slug, labels, dates)}</div></div></aside>{keep}
<div class="stream"><article class="art{' pa' if 'class="pr"' in inner else ''}" data-slug="{slug}"{f' data-prev="{prev}.html"' if prev else ""}{f' data-next="{nxt}.html"' if nxt else ""}><div class="kick">{kick_of(space, slug)}</div><h1>{Z(meta["title"])}</h1>{inner}{pn}</article></div>{toc_html}</div>
""" + close(depth, ("site.js",)))

# ───────── 站上通用的小脚本(两语的话都在里面,按页面的 lang 取) ─────────
JS = """(function(){
var en=document.documentElement.lang==='en',T=function(a,b){return en?b:a};
var tp=document.querySelector('.top');if(tp){var on=function(){tp.classList.toggle('scrolled',scrollY>8)};on();addEventListener('scroll',on,{passive:true});}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-copy]');if(!b)return;var t=b.getAttribute('data-copy'),ok=function(){b.classList.add('did');setTimeout(function(){b.classList.remove('did')},1600)},sel=function(){var c=b.parentNode.querySelector('code'),r=document.createRange(),s=getSelection();if(c){r.selectNodeContents(c);s.removeAllRanges();s.addRange(r)}var ta=document.createElement('textarea');ta.value=t;ta.setAttribute('readonly','');ta.style.cssText='position:fixed;opacity:0;top:0';document.body.appendChild(ta);ta.select();var done=false;try{done=document.execCommand('copy')}catch(x){}document.body.removeChild(ta);if(done){s.removeAllRanges();ok()}else if(c){s.removeAllRanges();s.addRange(r)}};if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,sel);else sel();});
document.addEventListener('click',function(e){if(document.documentElement.classList.contains('sand-on'))return;var o=e.target.closest&&e.target.closest('[data-etym]');if(!o)return;e.preventDefault();document.documentElement.classList.toggle('etym-open');});
// 滚轮窗(文章页的右侧目录与左栏的文章一组):高 15 行;当前一项停在正中,内容在窗里跟着滚;第一条或最后一条进了窗就停住,当前一项随之离开中线;
// 窗外还有条目的那一头渐隐、边上几条微微模糊;鼠标在窗上可以自己滚着看,当前一项换了再回到它;放不下时按屏幕剩下的高度收窄
function wheelOf(w,reset){var i=w.firstChild,as=i.querySelectorAll('a');if(!as.length||!w.offsetParent)return;
if(!w.__b){w.__b=1;w.addEventListener('wheel',function(e){var mx=Math.max(0,i.scrollHeight-w.clientHeight);if(!mx)return;e.preventDefault();w.__man=Math.max(0,Math.min(mx,(w.__o||0)+e.deltaY));wheelOf(w,false)},{passive:false})}
if(reset)w.__man=null;var cs=getComputedStyle(as[0]),row=parseFloat(cs.lineHeight)+10,pin=getComputedStyle(w.closest('.side,.toc')).position=='sticky',room=pin?innerHeight-w.getBoundingClientRect().top-28:1e9,H=Math.min(Math.round(15*row),i.scrollHeight,Math.max(Math.round(6*row),room)),mx=Math.max(0,i.scrollHeight-H),a=i.querySelector('a.on'),o=w.__man!=null?w.__man:(a?a.offsetTop+a.offsetHeight/2-H/2:0);
o=Math.max(0,Math.min(mx,o));w.__o=o;w.style.height=H+'px';i.style.transform='translateY('+(-o)+'px)';var mt=o>1,mb=o<mx-1,F=Math.min(64,H/4);w.classList.toggle('mt',mt);w.classList.toggle('mb',mb);
[].forEach.call(as,function(x){var y=x.offsetTop-o+x.offsetHeight/2,b=0;if(mt&&y<F)b=1-Math.max(0,y)/F;if(mb&&y>H-F)b=Math.max(b,1-Math.max(0,H-y)/F);x.style.filter=b>.05?'blur('+(b*1.4).toFixed(2)+'px)':''})}
var sd=document.querySelector('[data-side]');if(sd)sd.addEventListener('click',function(){var o=sd.parentNode.classList.toggle('open');sd.setAttribute('aria-expanded',o);if(o)setTimeout(function(){sideWheel(true)},330)});
// 文档侧栏:产品一组可折叠,折叠与否记在本机(每个空间各记各的);当前页所在的一组总是展开。当前一项在侧栏里露出来
var side=document.querySelector('.side[data-space]');function sideWheel(r){var w=side&&side.querySelector('.wheel');if(w)wheelOf(w,r)}
if(side){var sk='side:'+side.getAttribute('data-space');side.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.sp-h'))setTimeout(function(){sideWheel(true)},330)});addEventListener('resize',function(){sideWheel(false)});requestAnimationFrame(function(){sideWheel(true)});
side.addEventListener('click',function(e){var h=e.target.closest&&e.target.closest('.sp-h');if(!h)return;var g=h.parentNode,o=!g.classList.toggle('closed');h.setAttribute('aria-expanded',o);try{var m=JSON.parse(localStorage.getItem(sk)||'{}');m[g.getAttribute('data-proj')]=o?1:0;localStorage.setItem(sk,JSON.stringify(m))}catch(x){}});
var cur=side.querySelector('.side-ii a.on');if(cur&&side.scrollHeight>side.clientHeight+4){var r=cur.getBoundingClientRect(),q=side.getBoundingClientRect();if(r.bottom>q.bottom-24||r.top<q.top+24)side.scrollTop+=r.top-q.top-side.clientHeight*.4}}
// 按产品分的选项卡:选中的产品记在本机,各页共用;地址里带着产品名的,选中那一项;底下一块滑到选中的那一项;本页目录跟着换
var PK='proj';
function pmove(box,anim){var b=box.querySelector('.ptabs [role=tab][aria-selected=true]'),ind=box.querySelector('.pind');if(!b||!ind)return;if(!anim)ind.style.transition='none';ind.style.width=b.offsetWidth+'px';ind.style.transform='translateX('+b.offsetLeft+'px)';ind.style.opacity=1;if(!anim){void ind.offsetWidth;ind.style.transition=''}}
function pset(box,p,anim){var ts=[].slice.call(box.querySelectorAll('.ptabs [role=tab]'));if(!ts.some(function(b){return b.getAttribute('data-p')===p}))return;
ts.forEach(function(b){var s=b.getAttribute('data-p')===p;b.setAttribute('aria-selected',s);b.tabIndex=s?0:-1});
[].forEach.call(box.querySelectorAll('.pane'),function(pn){var s=pn.getAttribute('data-p')===p;if(s&&pn.hidden){pn.hidden=false;if(anim){pn.classList.remove('in');void pn.offsetWidth;pn.classList.add('in')}}else if(!s)pn.hidden=true});
[].forEach.call(document.querySelectorAll('.toc a[data-p]'),function(a){a.hidden=a.getAttribute('data-p')!==p});pmove(box,anim)}
function pfixed(box){var fx=box.getAttribute('data-fixed');try{localStorage.setItem(PK,fx)}catch(e){}pmove(box,false);box.querySelector('.ptabs').addEventListener('click',function(e){var b=e.target.closest('[role=tab]');if(!b||b.getAttribute('data-p')===fx)return;var h=location.hash.slice(1);location.href=b.getAttribute('data-href')+(/^(agent|desktop|macos|windows|linux)$/.test(h)?'#'+h:'')})}
function pinit(root){[].forEach.call(root.querySelectorAll('.proj'),function(box){if(box.hasAttribute('data-fixed'))return pfixed(box);var st=null;try{st=localStorage.getItem(PK)}catch(e){}var first=box.querySelector('.ptabs [role=tab]'),hp=location.hash.slice(1),he=hp&&document.getElementById(hp),hpn=he&&he.closest&&he.closest('.pane');if(!first)return;var hs=hp&&box.querySelector('.ptabs [role=tab][data-p="'+hp+'"]')?hp:hpn&&box.contains(hpn)?hpn.getAttribute('data-p'):null;if(hs){st=hs;try{localStorage.setItem(PK,hs)}catch(e){}}pset(box,st||first.getAttribute('data-p'),false);
var bar=box.querySelector('.ptabs');bar.addEventListener('click',function(e){var b=e.target.closest('[role=tab]');if(!b)return;var p=b.getAttribute('data-p');pset(box,p,true);try{localStorage.setItem(PK,p)}catch(x){}});
bar.addEventListener('keydown',function(e){var ts=[].slice.call(bar.querySelectorAll('[role=tab]')),i=ts.indexOf(document.activeElement);if(i<0)return;var j=e.key==='ArrowRight'?i+1:e.key==='ArrowLeft'?i-1:e.key==='Home'?0:e.key==='End'?ts.length-1:null;if(j==null)return;e.preventDefault();j=(j+ts.length)%ts.length;ts[j].focus();ts[j].click()})})}
pinit(document);
// 原理各页:一屏主干,一屏说明。视口正中落在哪一屏,那一屏的字淡入,离开时淡出;说明屏的画框挂在字的右边
var PIO=null;
function psInit(root){var ss=root.querySelectorAll('.ps');if(!ss.length)return;
if(!('IntersectionObserver' in window)){[].forEach.call(ss,function(x){x.classList.add('on')});return}
if(!PIO)PIO=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('on',e.isIntersecting)})},{rootMargin:'-50% 0px -50% 0px'});
[].forEach.call(ss,function(x){PIO.observe(x)})}
// 画框挂在字的右沿与窗口右沿之间的正中,中心对齐顶栏下沿到窗口底边的正中;两边各留至少 48,宽度最多 340;放不下 220 的窄窗口,画框改放在字的下面
function psGeo(){var R=document.documentElement,i=document.querySelector('.ps-i');if(!i)return;var r=i.getBoundingClientRect(),x0=r.left+r.width,gap=innerWidth-x0,w=Math.min(340,Math.round(gap-96));R.classList.toggle('fr-side',w>=220);R.style.setProperty('--gw',w+'px');R.style.setProperty('--gx',Math.round(x0+(gap-w)/2)+'px')}
document.documentElement.classList.add('ps-live');psInit(document);psGeo();addEventListener('resize',psGeo);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(psGeo);
function prelay(){[].forEach.call(document.querySelectorAll('.proj'),function(b){pmove(b,false)})}
addEventListener('resize',prelay);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(prelay);
// 文档连读:读到一页末尾之前,把下一页取来接在后面,中间留一段空白;滑进哪一页,地址、标题、侧栏、语言键就换成哪一页,右侧目录淡出换新再淡入
var stream=document.querySelector('.stream');if(stream&&window.fetch&&window.DOMParser&&'IntersectionObserver' in window)(function(){
var first=stream.querySelector('.art'),tocEl=document.querySelector('.toc'),langA=document.querySelector('.dtop .lang'),sideT=document.querySelector('.side-t b');if(!first)return;
first.__toc=tocEl?tocEl.innerHTML:'';first.__title=document.title;first.__lang=langA?langA.getAttribute('href'):null;
var arts=[first],curA=first,busy=false,done=!first.getAttribute('data-next'),busyUp=false,doneUp=!first.getAttribute('data-prev'),tocOn=null;
if('scrollRestoration' in history)history.scrollRestoration='manual';
document.body.classList.add('streaming');
function tocMark(id){if(!tocEl)return;var a=tocEl.querySelector('a[href="#'+id+'"]');if(a===tocOn)return;if(tocOn)tocOn.classList.remove('on');tocOn=a;if(a)a.classList.add('on');wheel(true)}
function tocNow(){var hs=curA.querySelectorAll('h2[id]'),id=null;for(var i=0;i<hs.length;i++){if(hs[i].getBoundingClientRect().top<innerHeight*.3)id=hs[i].id}if(id)tocMark(id);else{if(tocOn){tocOn.classList.remove('on');tocOn=null}wheel(true)}}
// 文章页的目录滚轮窗:高 15 行;当前一章停在正中,目录在窗里跟着滚;第一条或最后一条进了窗就停住,当前一章随之离开中线;
// 窗外还有条目的那一头渐隐、边上几条微微模糊;鼠标在窗上可以自己滚着看,换章时回到当前一章
function wheel(reset){if(!tocEl)return;var w=tocEl.querySelector('.wheel');if(w)wheelOf(w,reset)}
function tocProj(){var b=curA.querySelector('.proj .ptabs [role=tab][aria-selected=true]'),p=b&&b.getAttribute('data-p');if(p&&tocEl)[].forEach.call(tocEl.querySelectorAll('a[data-p]'),function(x){x.hidden=x.getAttribute('data-p')!==p})}
function setCur(a){if(a===curA)return;curA=a;var slug=a.getAttribute('data-slug');
try{history.replaceState(null,'',slug+'.html')}catch(e){}
document.title=a.__title;if(langA&&a.__lang)langA.setAttribute('href',a.__lang);
if(side){var on=side.querySelector('.side-ii a.on');if(on){on.classList.remove('on');on.removeAttribute('aria-current')}
var n=side.querySelector('.side-ii a[href="'+slug+'.html"]');if(n){n.classList.add('on');n.setAttribute('aria-current','page');if(sideT){var nc=n.cloneNode(true),ne=nc.querySelector('.ed');if(ne)ne.remove();sideT.innerHTML=nc.innerHTML}
var g=n.closest('.sp');if(g&&g.classList.contains('closed')){g.classList.remove('closed');g.firstChild.setAttribute('aria-expanded','true')}sideWheel(true);
if(side.scrollHeight>side.clientHeight+4){var r=n.getBoundingClientRect(),q=side.getBoundingClientRect();if(r.bottom>q.bottom-24||r.top<q.top+24)side.scrollTo({top:side.scrollTop+r.top-q.top-side.clientHeight*.4,behavior:'smooth'})}}}
if(tocEl){tocEl.classList.add('fade');clearTimeout(tocEl.__t);tocEl.__t=setTimeout(function(){tocEl.innerHTML=curA.__toc;tocOn=null;tocProj();tocNow();tocEl.scrollTop=0;void tocEl.offsetWidth;tocEl.classList.remove('fade')},230)}}
// 换页的淡出淡入,跟着滚动走:上一页正文的末尾从屏高四成处滑到顶端,整页由实到透明;下一页的页眉从屏底升到屏高五成半处,由透明到实,并从下方轻轻浮上来
var calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
function sm(x){x=x<0?0:x>1?1:x;return x*x*(3-2*x)}
function endOf(a){for(var c=a.lastElementChild;c;c=c.previousElementSibling)if(c.offsetHeight)return c.getBoundingClientRect().bottom;return a.getBoundingClientRect().bottom}
function fade(){if(calm)return;var H=innerHeight;for(var i=0;i<arts.length;i++){var a=arts[i],r=a.getBoundingClientRect(),o=1,ty=0;if(r.bottom<-H||r.top>2*H){if(a.__o!==1){a.__o=1;a.style.opacity='';a.style.transform=''}continue}
if(i>0){var f=sm((H*.95-a.querySelector('.kick').getBoundingClientRect().top)/(H*.4));o=f;ty=(1-f)*28}
if(i<arts.length-1)o=Math.min(o,sm(endOf(a)/(H*.4)));
a.__ty=ty;o=Math.round(o*1000)/1000;if(o===a.__o&&!ty)continue;a.__o=o;a.style.opacity=o<1?o:'';a.style.transform=ty>.2?'translateY('+ty.toFixed(1)+'px)':''}}
function pick(){fade();var y=innerHeight*.35,c=arts[0];for(var i=0;i<arts.length;i++)if(arts[i].getBoundingClientRect().top<=y)c=arts[i];setCur(c);if(!tocEl||!tocEl.classList.contains('fade'))tocNow();if(!busy&&!done&&sent.getBoundingClientRect().top<innerHeight+1600)more();if(!busyUp&&!doneUp&&arts[0].getBoundingClientRect().top>-2*innerHeight)less()}
// 前后几页:先取来接上;页内的 id 与页内链接加上页名作前缀,免得和别的页重名
var sent=document.createElement('div');sent.className='sent';stream.appendChild(sent);
var raf=0;addEventListener('scroll',function(){if(!raf)raf=requestAnimationFrame(function(){raf=0;pick()})},{passive:true});addEventListener('resize',function(){fade();wheel(false)});tocNow();wheel(true);
function grab(url){return fetch(url).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){var d=new DOMParser().parseFromString(h,'text/html'),a=d.querySelector('.stream .art');if(!a)throw 0;
var pre=a.getAttribute('data-slug')+'--',fix=function(root){[].forEach.call(root.querySelectorAll('a[href^="#"]'),function(x){x.setAttribute('href','#'+pre+x.getAttribute('href').slice(1))})};
[].forEach.call(a.querySelectorAll('[id]'),function(x){x.id=pre+x.id});
[].forEach.call(a.querySelectorAll('[aria-controls],[aria-labelledby]'),function(x){['aria-controls','aria-labelledby'].forEach(function(k){var v=x.getAttribute(k);if(v)x.setAttribute(k,pre+v)})});
fix(a);var t=d.querySelector('.toc');if(t)fix(t);var l=d.querySelector('.dtop .lang');
a=document.adoptNode(a);a.__toc=t?t.innerHTML:'';a.__title=d.title;a.__lang=l?l.getAttribute('href'):null;return a})}
function jump(y){try{scrollTo({top:y,behavior:'instant'})}catch(e){scrollTo(0,y)}}
// 地址带小节的:先落到那一节,再接前后页;接页、字体载入与浏览器自己的那次滚动都会挪开,随即校回;读者一动手,或载入后两秒,就不再校。位置照版面量,不受入场动画的位移影响
var goal=null;try{goal=document.getElementById(decodeURIComponent(location.hash.slice(1)))}catch(e){}if(goal&&!first.contains(goal))goal=null;
function land(){if(!goal||!goal.getClientRects().length)return;var y=-(parseFloat(getComputedStyle(goal).scrollMarginTop)||0);for(var e=goal;e;e=e.offsetParent)y+=e.offsetTop;if(Math.abs(y-scrollY)>1)jump(y)}
if(goal){['wheel','touchstart','pointerdown','keydown'].forEach(function(t){addEventListener(t,function(){goal=null},{passive:true,once:true,capture:true})});addEventListener('scroll',land,{passive:true});addEventListener('load',function(){land();setTimeout(function(){goal=null},2000)});if(document.fonts&&document.fonts.ready)document.fonts.ready.then(land)}
function more(){if(busy||done)return;var last=arts[arts.length-1],nx=last.getAttribute('data-next');if(!nx){done=true;return}busy=true;
grab(nx).then(function(a){last.classList.add('gap');stream.insertBefore(a,sent);arts.push(a);pinit(a);psInit(a);psGeo();prelay();fade();land();busy=false;if(!a.getAttribute('data-next'))done=true;
if(sent.getBoundingClientRect().top<innerHeight+1600)more()}).catch(function(){busy=false;done=true;last.classList.add('keep')})}
// 前一页接在上方:插进去之后把滚动位置补回来,眼前的画面一动不动
function less(){if(busyUp||doneUp)return;var f=arts[0],pv=f.getAttribute('data-prev');if(!pv){doneUp=true;return}busyUp=true;
grab(pv).then(function(a){var k=f.querySelector('.kick'),ref=k.getBoundingClientRect().top;a.classList.add('gap');stream.insertBefore(a,f);arts.unshift(a);pinit(a);psInit(a);psGeo();prelay();var dy=k.getBoundingClientRect().top-ref;if(dy)jump(scrollY+dy);fade();land();busyUp=false;if(!a.getAttribute('data-prev'))doneUp=true;
if(arts[0].getBoundingClientRect().top>-2*innerHeight)less()}).catch(function(){busyUp=false;doneUp=true})}
new IntersectionObserver(function(es){if(es[0].isIntersecting)more()},{rootMargin:'0px 0px 1600px 0px'}).observe(sent);
// 目录里点一节:平滑滚过去,地址写成那一页自己的锚点;侧栏里点已接上来的页,滚过去,不重新打开
function goTo(el){var a=el.closest('.art'),t=(a&&a.__ty)||0,y=el.getBoundingClientRect().top,off=el.classList.contains('ps')?60:76;if(el.classList.contains('kick')&&a&&a.querySelector('.pr')){y=a.getBoundingClientRect().top;off=60}scrollTo({top:y-t+scrollY-off,behavior:'smooth'})}
if(tocEl)tocEl.addEventListener('click',function(e){var x=e.target.closest('a[href^="#"]');if(!x)return;var id=x.getAttribute('href').slice(1),el=document.getElementById(id);if(!el)return;e.preventDefault();goTo(el);var slug=curA.getAttribute('data-slug'),pre=slug+'--';try{history.replaceState(null,'',slug+'.html#'+(id.indexOf(pre)===0?id.slice(pre.length):id))}catch(z){}});
// 点侧栏、卡片或正文里指向本空间别的页的链接:那一页已接在阅读流里,就平滑滚过去;还没接上的,照常打开,由页面过渡淡出淡入
document.addEventListener('click',function(e){if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;var x=e.target.closest&&e.target.closest('a[href]');if(!x||x.target)return;var h=x.getAttribute('href')||'';if(!h||h.charAt(0)==='#'||h.indexOf('/')>=0||h.indexOf(':')>=0)return;
var q=h.split('#'),slug=q[0].replace('.html',''),frag=q[1]||'';for(var i=0;i<arts.length;i++)if(arts[i].getAttribute('data-slug')===slug){e.preventDefault();if(side)side.classList.remove('open');var el=frag?document.getElementById(arts[i]===first?frag:slug+'--'+frag):null;if(el)goTo(el);else if(i===0)scrollTo({top:0,behavior:'smooth'});else goTo(arts[i].querySelector('.kick'));return}});
land();pick();
})();
// 沙画的几页:一次手势翻一页,不论滑多滑少;同一次手势余下的惯性吞掉。页里只有固定在屏上的字与沙,翻页直接跳到下一页的位置。
// 最后一页就是页面的底;拖滚动条停在两页之间的,落到最近的一页
// 页与页之间可以夹一段照常滚动的正文(.flow):翻进来停在它的上沿(从下面翻回来停在下沿),在里面照常滚,滚到上下两头即停;下一次手势先让它淡出,再翻到相邻的一页
var th=document.querySelector('.theater');if(th)(function(){
var R=document.documentElement,bs=[].slice.call(th.children).filter(function(b){return b.classList.contains('beat')}),fl=th.querySelector('.flow'),F=null,FI=-1,out=0,wasIn=false,tT=0,turnAt=-1e9,stops=null,cur=0,prevY=scrollY,gT=0,used=false,acc=0,peak=0,last=0,rs=false,sg=0,hq=[],t0=null,tDir=0,tMode=0,st=null,pT=-1e9,pDt=1e9;
if(!bs.length)return;
function on(){return R.classList.contains('sand-on')}
function S(){if(!stops){var y=scrollY;stops=bs.map(function(b,k){return k?Math.round(b.getBoundingClientRect().top+y):0});
if(fl){var r=fl.getBoundingClientRect(),a=Math.round(r.top+y);F=[a,Math.max(a,Math.round(r.bottom+y-innerHeight))];FI=0;while(FI<stops.length&&stops[FI]<a)FI++}}return stops}
function L(){var s=S();return s[s.length-1]}
function inF(y){S();return !!F&&y>F[0]-2&&y<F[1]+2}
function near(y){var s=S(),b=0;for(var k=1;k<s.length;k++)if(Math.abs(s[k]-y)<Math.abs(s[b]-y))b=k;return b}
function jump(y){try{scrollTo({top:y,behavior:'instant'})}catch(e){scrollTo(0,y)}}
function leave(k){var s=S();if(k<0||k>=s.length)return;out=1;fl.classList.add('away');setTimeout(function(){cur=k;wasIn=false;jump(S()[k]);prevY=scrollY;fl.classList.remove('away');out=0},460)}
function page(d){var s=S(),y=scrollY,k;
if(F){if(inF(y)){leave(d>0?FI:FI-1);return}k=near(y);if(d>0&&k===FI-1&&y<F[0]){cur=-1;jump(F[0]);return}if(d<0&&k===FI&&y>F[1]){cur=-1;jump(F[1]);return}}
k=Math.max(0,Math.min(s.length-1,near(y)+d));cur=k;jump(s[k])}
function inside(d){var y=scrollY,l=L();if(inF(y))return d>0?y>=F[1]-2:y<=F[0]+2;return y<l-2||(d<0&&y<=l+2)}
// 在正文一段里滚过它的上下两头:停在那一头,这次手势余下的吞掉
function edge(y,dy){if(!inF(y))return null;if(dy>0&&y<F[1]-2&&y+dy>F[1])return F[1];if(dy<0&&y>F[0]+2&&y+dy<F[0])return F[0];return null}
addEventListener('wheel',function(e){
if(!on()||e.ctrlKey)return;var dy=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?innerHeight:1);if(!dy)return;
// 新的一次手势:真停了一下;或翻页之后先停住,又重新快起来(惯性里再划一下)。停住有三种:慢到几乎不动;换了方向;事件突然断开(比上一个间隔长三倍以上、速度掉到一半以下,是手指搭上去按停了惯性)。
// 时刻取事件自己的时间戳(手指与滚轮实际动的那一刻)。翻页时沙画备下一幕,主线程忙,浏览器把这段时间的事件并成一个、位移相加:隔得久,速度却接着上一个;真停下来的,隔得久且速度掉下去。
// 所以「停了」要隔 0.18 秒以上、且速度(位移除以相隔的时间)不到上一个的一半;隔一秒以上的、或事件本来就稀疏的(鼠标滚轮一格一格拨)一律算停。翻页后 0.7 秒内、以及 1.6 秒内比这次峰值弱一截的,都算这次手势的惯性
// 快慢看最近 50 毫秒里滚过的总量:触控板每秒上百个事件,手指刚动时一个大一个小,逐个比会把同一下错认成两下;合在一段里看,只有真停住又快起来才算。最近 50 毫秒里滚得太慢的(手指刚搭上去的轻微挪动、惯性的尾巴)不翻页
var now=e.timeStamp||performance.now(),dt=now-pT,a=Math.abs(dy)*16/Math.max(8,dt),v=0,k;pT=now;
hq.push([now,Math.abs(dy)]);while(hq[0][0]<=now-50)hq.shift();for(k=0;k<hq.length;k++)v+=hq[k][1];v=v*16/50;
var paused=dt>180&&(dt>1000||a<last*.5||pDt>100),tailing=used&&(now-turnAt<700||(now-turnAt<1600&&a<peak*.6));
if(used&&(v<2||(dy>0)!==(sg>0)||(dt>=30&&dt>=3*pDt&&a<last*.5)))rs=true;
if((paused&&!tailing)||(used&&rs&&v>=8)){used=false;acc=0;peak=0;rs=false}
gT=now;pDt=dt;peak=Math.max(peak,a);last=a;
// 正文一段淡出、还没翻过去:这次手势照样记着,余下的惯性吞掉,翻过去以后也不会再翻一页
if(out){e.preventDefault();used=true;return}
var y=scrollY,l=L(),cross=dy<0&&y>l+2&&y+dy<l,ed=edge(y,dy);
if(!inside(dy)&&!cross&&ed==null&&!used)return;
e.preventDefault();if(used)return;
if(cross){cur=S().length-1;jump(l);used=true;return}
if(ed!=null){jump(ed);used=true;return}
acc+=dy;if(Math.abs(acc)<12||v<4)return;page(acc>0?1:-1);used=true;turnAt=now;rs=false;sg=acc>0?1:-1;
},{passive:false});
addEventListener('touchstart',function(e){t0=on()&&e.touches.length===1?e.touches[0].clientY:null;tDir=0;tMode=0;tT=performance.now()},{passive:true});
addEventListener('touchmove',function(e){
if(t0==null||e.touches.length!==1)return;var d=t0-e.touches[0].clientY;
if(out){if(e.cancelable)e.preventDefault();return}
if(!tMode){var y=scrollY,l=L();if(y<l-2&&!inF(y))tMode=1;else{if(Math.abs(d)<6)return;tMode=inside(d)?1:2}}
if(tMode===1){if(e.cancelable)e.preventDefault();tDir=d}
},{passive:false});
addEventListener('touchend',function(){if(tMode===1&&Math.abs(tDir)>30)page(tDir>0?1:-1);t0=null;tMode=0;tT=performance.now()});
addEventListener('keydown',function(e){
if(!on()||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey)return;var g=e.target;if(g&&(g.isContentEditable||/^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(g.tagName)))return;
var k=e.key,d=k==='ArrowDown'||k==='PageDown'||(k===' '&&!e.shiftKey)?1:k==='ArrowUp'||k==='PageUp'||(k===' '&&e.shiftKey)?-1:0;
if(d&&out){e.preventDefault();return}
if(d&&inside(d)){e.preventDefault();page(d)}
});
function settle(){if(!on()||out)return;var s=S(),y=scrollY,l=s[s.length-1];
if(y>=l-2||y<=2){if(y<=2)cur=0;else if(y<=l+2)cur=s.length-1;prevY=y;return}
if(inF(y)){cur=-1;prevY=y;return}
var b=prevY>l+2?s.length-1:near(y),to=s[b];cur=b;
if(F){[F[0],F[1]].forEach(function(f){if(Math.abs(f-y)<Math.abs(to-y)){to=f;cur=-1}})}
if(Math.abs(to-y)>2)jump(to);prevY=scrollY}
// 滚轮与手指带着的滚动(浏览器平滑滚动、惯性)冲过正文一段的上下沿:停在沿上,这次手势余下的吞掉;拖滚动条的不管,由 settle 落位
addEventListener('scroll',function(){if(F&&on()&&!out){var y=scrollY,now=performance.now();if(wasIn&&(now-gT<400||now-tT<1200)&&(y>F[1]+2||y<F[0]-2)){jump(y>F[1]?F[1]:F[0]);used=true;gT=now}wasIn=inF(scrollY)}clearTimeout(st);st=setTimeout(settle,160)},{passive:true});
var rt=null;addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(function(){var was=scrollY<=L()+2;stops=null;if(on()&&was&&cur>=0)jump(S()[cur])},220)});
if(window.ResizeObserver)new ResizeObserver(function(){stops=null}).observe(th);
setTimeout(function(){cur=inF(scrollY)?-1:near(scrollY);settle()},300);
})();
// 下载页:三个系统的标志切换整页;macOS 里再在 dmg 与 pkg 之间切换,安装步骤跟着换
// 使用页:两种用法。地址带 #agent 或 #desktop 选中那一种;带系统名的进桌面客户端;默认通过 AI Agent
var mm=document.querySelector('main[data-mode]');if(mm)(function(){var mb=mm.querySelectorAll('.modes [data-mode]'),bars=mm.querySelectorAll('.modes'),plat=['macos','windows','linux','android'];
function xin(els){[].forEach.call(els,function(x){x.classList.remove('x-out','x-in');void x.offsetWidth;x.classList.add('x-in')})}
var busy=0;function setm(m,mark,anim){[].forEach.call(mb,function(b){b.setAttribute('aria-selected',b.getAttribute('data-mode')===m)});[].forEach.call(bars,function(x){x.style.setProperty('--i',m==='desktop'?1:0)});if(mark&&location.hash!=='#'+m)history.replaceState(null,'','#'+m);
var cur=mm.getAttribute('data-low');mm.setAttribute('data-mode',m);clearTimeout(busy);
if(!anim||cur===m||!cur){mm.setAttribute('data-low',m);return}
var lo=mm.querySelectorAll('.mlow[data-m="'+cur+'"]');[].forEach.call(lo,function(x){x.classList.add('x-out')});
busy=setTimeout(function(){mm.setAttribute('data-low',m);[].forEach.call(lo,function(x){x.classList.remove('x-out')});xin(mm.querySelectorAll('.mlow[data-m="'+m+'"]'))},170)}
function fromHash(){var h=location.hash.slice(1);h=h.slice(h.lastIndexOf('-')+1);if(h==='desktop'||plat.indexOf(h)>=0||h==='files'||h==='install'||h==='check')return'desktop';if(h==='agent')return'agent';return null}
setm(fromHash()||'agent',false);
mm.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-mode]');if(!b||b===mm)return;setm(b.getAttribute('data-mode'),true,true);if(b.classList.contains('tomode'))scrollTo({top:0,behavior:'smooth'})});
addEventListener('hashchange',function(){var m=fromHash();if(m)setm(m,false)})})();
// 使用页:模拟和 AI Agent 的一段对话,一句句浮现,旧的往上推走;看不见时停,播完一轮从头再来;偏好减少动效的只给静态的几句
(function(){var ws=[].slice.call(document.querySelectorAll('.chatw'));if(!ws.length)return;var still=matchMedia('(prefers-reduced-motion:reduce)').matches,gate=[];
function seen(w){var r=w.getBoundingClientRect();return r.height>0&&r.bottom>0&&r.top<innerHeight}
[].forEach.call(document.querySelectorAll('.chat2'),function(c){new IntersectionObserver(function(){flush()},{threshold:[0,.25]}).observe(c)});
function flush(){gate=gate.filter(function(g){if(g.w.classList.contains('on')&&seen(g.w)){g.r();return false}return true})}
function esc(s){return s.replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}
function play(w){var box=w.querySelector('.chat'),st=box.querySelector('.stream'),cv=JSON.parse(box.getAttribute('data-convo'));
function nap(ms){return new Promise(function(r){setTimeout(function(){gate.push({w:w,r:r});flush()},ms)})}
function el(cls,h){var d=document.createElement('div');d.className='msg '+cls;d.innerHTML=h;st.appendChild(d);void d.offsetWidth;d.classList.add('in');while(st.children.length>9)st.removeChild(st.firstElementChild);return d}
(async function(){await nap(400);for(;;){st.classList.add('out');await nap(500);st.innerHTML='';st.classList.remove('out');await nap(500);
for(var i=0;i<cv.length;i++){var u=cv[i];el('me','<p>'+esc(u[0])+'</p>'+u[1]);await nap(900);
var ty=el('ai typing','<span class="who">AI Agent</span><p><i></i><i></i><i></i></p>');await nap(1100+Math.min(1400,(u[2].length+u[3].length/12)*18));
ty.innerHTML='<span class="who">AI Agent</span><p>'+esc(u[2])+'</p>'+u[3];ty.classList.remove('typing');await nap(2000+Math.min(1800,(u[2].length+u[3].length/10)*22))}
await nap(1800)}})()}
function pick(w){[].forEach.call(w.parentNode.querySelectorAll('.chatw'),function(x){var on=x===w;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on)});flush()}
var narrow=matchMedia('(max-width:860px)');window.__chatPick=pick;
ws.forEach(function(w){w.addEventListener('click',function(){if(!narrow.matches&&!w.classList.contains('on'))pick(w)});w.addEventListener('keydown',function(e){if(!narrow.matches&&(e.key==='Enter'||e.key===' ')){e.preventDefault();pick(w)}})});
addEventListener('scroll',flush,{passive:true});addEventListener('resize',flush);document.addEventListener('click',function(){setTimeout(flush,60)});
[].forEach.call(document.querySelectorAll('.chat2.rail'),function(r){var wr=r.parentNode,c=r.querySelectorAll('.chatw'),f=c[0],l=c[c.length-1],t=0;
function upd(){var m=r.scrollWidth-r.clientWidth,p=m>1?r.scrollLeft/m:0;wr.style.setProperty('--a',m>1?p.toFixed(3):0);wr.style.setProperty('--b',m>1?(1-p).toFixed(3):0);f.classList.toggle('peek',m>1&&p>.5);l.classList.toggle('peek',m>1&&p<=.5)}
function end(){var m=r.scrollWidth-r.clientWidth;if(m<=1||narrow.matches)return;if(r.scrollLeft>=m-2){if(!l.classList.contains('on'))pick(l)}else if(r.scrollLeft<=2&&l.classList.contains('on'))pick(f)}
r.addEventListener('scroll',function(){upd();clearTimeout(t);t=setTimeout(end,160);flush()},{passive:true});
r.addEventListener('click',function(e){var w=e.target.closest&&e.target.closest('.chatw');if(!w||narrow.matches||!w.classList.contains('peek'))return;r.scrollTo({left:w===l?r.scrollWidth:0,behavior:'smooth'})});
addEventListener('resize',upd);upd()});
if(!still)ws.forEach(play)})();
// 使用页:视口里正在看的那一节实,其余几节淡成半透明;按视口 45% 那条线落在哪一节判断,滚到底时取最后一节
(function(){var main=document.querySelector('main.dl');if(!main)return;main.classList.add('focus');var cur=null,tk=0;
main.addEventListener('animationend',function(e){if(e.target.classList.contains('rise'))e.target.classList.add('done')});
function S(x){return x.getAttribute('data-s')}
function pick(){tk=0;var nar=matchMedia('(max-width:860px)').matches,all=[].filter.call(main.querySelectorAll('.herog,.sec'),function(x){return x.offsetParent}),ss=[];all.forEach(function(x){if(S(x)==='next'||S(x)==='files')return;if(nar&&S(x)==='talk')[].push.apply(ss,x.querySelectorAll('.chatw'));else ss.push(x)});if(!ss.length)return;var y=innerHeight*.45,best=ss[0],bd=1e9;
if(innerHeight+scrollY>=document.documentElement.scrollHeight-4)best=ss[ss.length-1];else var fl=all.filter(function(x){return S(x)==='files'})[0],nx=all.filter(function(x){return S(x)==='next'})[0];ss.forEach(function(x,i){var r=x.getBoundingClientRect(),top=r.top,bot=r.bottom;if(i===0&&fl)bot=fl.getBoundingClientRect().bottom;if(i===ss.length-1&&nx)bot=nx.getBoundingClientRect().bottom;var d=top>y?top-y:bot<y?y-bot:0;if(d<bd){bd=d;best=x}});
if(best!==cur){var tail=ss[ss.length-1],chat=best.classList.contains('chatw');all.forEach(function(x){x.classList.toggle('cur',x===best||(S(x)==='next'&&best===tail)||(S(x)==='files'&&best===ss[0])||(S(x)==='talk'&&chat))});if(chat&&window.__chatPick)window.__chatPick(best);cur=best}}
function ask(){if(!tk)tk=requestAnimationFrame(pick)}
addEventListener('scroll',ask,{passive:true});addEventListener('resize',ask);main.addEventListener('click',function(){setTimeout(function(){cur=null;pick()},260)});pick()})();
// 使用页:提示词分云端电脑与本机两份,卡片上切换,全文跟着换;选中的记在本机
(function(){var m=document.querySelector('main[data-pv]');if(!m)return;var k='pv';function set(v){m.setAttribute('data-pv',v);[].forEach.call(m.querySelectorAll('.pvsw [data-pv]'),function(b){b.setAttribute('aria-selected',b.getAttribute('data-pv')===v)})}
try{var s=localStorage.getItem(k);if(s==='local'||s==='cloud')set(s)}catch(e){}
m.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.pvsw [data-pv]');if(!b)return;e.stopPropagation();set(b.getAttribute('data-pv'));try{localStorage.setItem(k,b.getAttribute('data-pv'))}catch(x){}})})();
var pb=document.querySelectorAll('.plats [data-plat]');if(pb.length)(function(){
var have=[].map.call(pb,function(b){return b.getAttribute('data-plat')});
function guess(){var u=((navigator.userAgentData&&navigator.userAgentData.platform)||navigator.platform||'')+' '+navigator.userAgent;if(/android/i.test(u))return'android';if(/mac|iphone|ipad/i.test(u))return'macos';if(/win/i.test(u))return'windows';return'linux'}
var pt=0;function set(p,mark,anim){if(have.indexOf(p)<0)p=p==='android'&&have.indexOf('linux')>=0?'linux':have[0];[].forEach.call(pb,function(b){b.setAttribute('aria-selected',b.getAttribute('data-plat')===p)});[].forEach.call(document.querySelectorAll('.plats'),function(bar){var bs=[].map.call(bar.querySelectorAll('[data-plat]'),function(b){return b.getAttribute('data-plat')});bar.style.setProperty('--i',Math.max(0,bs.indexOf(p)))});var all=document.querySelectorAll('.pl[data-plat]');
if(anim){var out=[].filter.call(all,function(x){return !x.hidden&&x.getAttribute('data-plat')!==p});out.forEach(function(x){x.classList.add('x-out')});clearTimeout(pt);pt=setTimeout(function(){[].forEach.call(all,function(x){x.classList.remove('x-out');var s=x.getAttribute('data-plat')===p;if(s&&x.hidden){x.hidden=false;x.classList.remove('x-in');void x.offsetWidth;x.classList.add('x-in')}else if(!s)x.hidden=true})},170)}
else[].forEach.call(all,function(x){x.hidden=x.getAttribute('data-plat')!==p});if(mark&&location.hash!=='#'+p)history.replaceState(null,'','#'+p)}
var h=location.hash.slice(1);set(have.indexOf(h)>=0?h:guess(),false);
[].forEach.call(pb,function(b){b.addEventListener('click',function(){set(b.getAttribute('data-plat'),true,true)})});
addEventListener('hashchange',function(){var h=location.hash.slice(1);if(have.indexOf(h)>=0)set(h,false)});
})();
var gv=document.querySelectorAll('.get [data-f]');if(gv.length)(function(){
function pk(o){var q=o.split(':')[0];[].forEach.call(document.querySelectorAll('.seg'),function(g){if(!g.querySelector('[data-pk="'+q+'"]'))return;[].forEach.call(g.querySelectorAll('[data-pk]'),function(b){b.setAttribute('aria-selected',b.getAttribute('data-pk')===q)});[].forEach.call(g.parentNode.querySelectorAll('.osp[data-pk]'),function(p){p.hidden=p.getAttribute('data-pk')!==q})});
[].forEach.call(document.querySelectorAll('.get .pl'),function(pl){var v=pl.querySelector('.get-v[data-pk="'+o+'"]');if(v)[].forEach.call(pl.querySelectorAll('.get-v'),function(x){x.hidden=x!==v})})}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-to]');if(b){e.preventDefault();var v=document.querySelector('.get [data-f="'+b.getAttribute('data-to')+'"]');if(v)pk(v.getAttribute('data-pk'));return}
var s=e.target.closest&&e.target.closest('.seg [data-pk]');if(s)pk(s.getAttribute('data-pk'))});
})();
[].forEach.call(document.querySelectorAll('.drop[data-verify]'),function(z){
var inp=z.querySelector('input'),out=z.parentNode.querySelector('.out'),list={};
[].forEach.call((z.closest('.pane')||document).querySelectorAll('[data-sha]'),function(e){list[e.getAttribute('data-file')]=e.getAttribute('data-sha')});
z.addEventListener('dragover',function(e){e.preventDefault();z.classList.add('hot')});
z.addEventListener('dragleave',function(){z.classList.remove('hot')});
z.addEventListener('drop',function(e){e.preventDefault();z.classList.remove('hot');if(e.dataTransfer.files[0])run(e.dataTransfer.files[0])});
inp.addEventListener('change',function(){if(inp.files[0])run(inp.files[0])});
function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function row(k,v){return '<div><span class="k">'+k+'</span>'+v+'</div>'}
function run(f){out.hidden=false;out.innerHTML=row(T('结果','Result'),'<span>'+T('正在计算…','Computing…')+'</span>');
f.arrayBuffer().then(function(b){return crypto.subtle.digest('SHA-256',b)}).then(function(d){var h=Array.prototype.map.call(new Uint8Array(d),function(x){return('0'+x.toString(16)).slice(-2)}).join(''),w=list[f.name],same=Object.keys(list).filter(function(k){return list[k]===h})[0];
var v=w===h?'<span class="ok">'+T('与发布清单一致','Matches the release list')+'</span>':same?'<span class="ok">'+T('与发布清单里的 ','Matches ')+esc(same)+T(' 一致',' in the release list')+'</span>':w===undefined?'<span class="bad">'+T('这个文件在发布清单之外','This file is outside the release list')+'</span>':'<span class="bad">'+T('与发布清单不一致。请删掉它，重新下载。','Does not match the release list. Delete it and download again.')+'</span>';
out.innerHTML=row(T('结果','Result'),v)+row(T('文件','File'),'<span>'+esc(f.name)+'</span>')+row('SHA-256','<span class="hash">'+h+'</span>');},function(){out.innerHTML=row(T('结果','Result'),'<span class="bad">'+T('这个文件读取失败','This file could not be read')+'</span>');});}
});
})();
"""

def zh(s):
    """中文页:挨着汉字的半角标点与括号换成全角;代码、脚本、样式里的不动"""
    FULL = {",": "，", ":": "：", ";": "；", "?": "？", "!": "！"}
    def fix(x):
        x = re.sub(r'(?<=[一-鿿」』》）])([,:;?!])', lambda m: FULL[m.group(1)], x)
        x = re.sub(r'([,:;?!])(?=[一-鿿「『《（“])', lambda m: FULL[m.group(1)], x)
        return x.replace("(", "（").replace(")", "）")
    out, skip = [], 0
    for part in re.split(r"(<[^>]+>)", s):
        if part.startswith("<"):
            if re.match(r"<(code|script|style|pre)\b", part): skip += 1
            if re.match(r"</(code|script|style|pre)>", part): skip -= 1
            out.append(re.sub(r'((?:aria-label|title|content)=")([^"]*)', lambda m: m.group(1) + fix(m.group(2)), part))
        else:
            out.append(part if skip else fix(part))
    return "".join(out)

def write(rel, page):
    p = HERE / ("en/" + rel if L == "en" else rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(zh(page) if L == "zh" else page, encoding="utf-8")

def moved(to, title=("使用", "Use")):
    """改名后的旧地址:带着地址里的 # 跳到新页"""
    return (f'<!doctype html><html lang="{t("zh-CN", "en")}"><head><meta charset="utf-8"><title>{t(*title)}</title>'
            f'<meta name="robots" content="noindex"><link rel="canonical" href="{to}"><meta http-equiv="refresh" content="0; url={to}">'
            f'<script>location.replace("{to}"+location.hash)</script></head><body><p><a href="{to}">{to}</a></p></body></html>\n')

def lost():
    """找不到的页:两语各一句,各给一条回去的路。GitHub Pages 对任何找不到的地址都回这一页,所以链接用绝对路径"""
    global L
    L = "zh"
    return (head("404 · " + TITLE[0], "index.html", 0).replace('href="style.css', f'href="{BASE}style.css').replace('href="icon.svg', f'href="{BASE}icon.svg').replace('href="favicon-32.png', f'href="{BASE}favicon-32.png').replace('href="apple-touch-icon.png', f'href="{BASE}apple-touch-icon.png').replace('hreflang="en" href="en/index.html"', f'hreflang="en" href="{BASE}en/index.html"')
            + f"""<main class="lost"><div class="frame-w">
<span class="pno">404</span>
<h1>这一页走散了</h1>
<p>地址可能已经更换。<a href="{BASE}index.html">回到首页</a>,或去 <a href="{BASE}docs/wiki/index.html">Wiki</a> 找找看。</p>
<h1 lang="en">This page has wandered off</h1>
<p lang="en">The address may have changed. <a href="{BASE}en/index.html">Return home</a>, or look for it in the <a href="{BASE}en/docs/wiki/index.html">Wiki</a>.</p>
</div></main>
</body>
</html>
""")

if __name__ == "__main__":
    (HERE / "site.js").write_text(JS, encoding="utf-8")
    for L in LANGS:
        write("index.html", index())
        for key in PRODUCTS:
            write(f"{key}.html", product(key))
        for key in PRODUCTS:
            write(f"use/{key}.html", download(key))
        write("use.html", use_hub())
        write("download.html", moved("use.html"))
        for space in NAV:
            for slug in pages(space):
                write(f"docs/{space}/{slug}.html", docpage(space, slug))
        # Zikaron 的法文与分叉两页改名带上产品名;旧地址带着 # 跳过去
        write("docs/dev/law.html", moved("zikaron-law.html", ("法文与一致性套件", "The law and the conformance suite")))
        write("docs/dev/fork.html", moved("zikaron-fork.html", ("分叉与另起实现", "Forks and independent implementations")))
    (HERE / "404.html").write_text(zh(lost()), encoding="utf-8")
    print("ok")
