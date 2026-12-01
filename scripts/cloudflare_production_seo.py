"""Production-only SEO overlay for the audited static Cloudflare bundle."""
from html import escape, unescape
import os
import re
from pathlib import Path

ORIGIN = "https://ai-tools-ecosystem.pages.dev"
DESCRIPTIONS = {
    "index.html": "AI Tools Ecosystem develops local AI software for media, software engineering and AI management. Explore our prototypes, concepts and partnership opportunities.",
    "cvlm/index.html": "CVLM Platform is a software engineering and testing platform concept covering requirements, architecture, development and quality assurance with AI.",
    "docs/index.html": "Product scope, planned functionality and technical constraints for Local Media AI, CVLM Platform and LocalAIDevManager.",
    "localaidevmanager/index.html": "LocalAIDevManager is a concept for managing local AI models, agents, computing resources and task orchestration.",
    "partners/index.html": "Explore investment, grants, sponsorship and partnership opportunities for the development and commercialization of AI Tools Ecosystem products.",
    "product/index.html": "Local Media AI: a working local English-to-Russian video translation and dubbing prototype. Explore the demonstration and planned multilingual development.",
    "security/index.html": "Privacy and security information for the AI Tools Ecosystem informational website, including publication controls and audit limitations.",
    "status/index.html": "Current development status of Local Media AI, CVLM Platform and LocalAIDevManager, including prototype progress and public release limitations.",
    "ru/index.html": "AI Tools Ecosystem — локальные ИИ-продукты для перевода видео, разработки ПО и управления ИИ. Прототипы, концепции и возможности сотрудничества.",
    "ru/cvlm/index.html": "CVLM Platform — концепция ИИ-платформы для анализа требований, проектирования, разработки и тестирования программного обеспечения.",
    "ru/docs/index.html": "Область применения, планируемые функции и технические ограничения Local Media AI, CVLM Platform и LocalAIDevManager.",
    "ru/localaidevmanager/index.html": "LocalAIDevManager — концепция управления локальными ИИ-моделями, агентами, вычислительными ресурсами и распределением задач.",
    "ru/partners/index.html": "Инвестиции, гранты, спонсорство и партнёрство для развития и коммерциализации продуктов AI Tools Ecosystem.",
    "ru/product/index.html": "Local Media AI — работающий прототип локального перевода и озвучивания видео с английского на русский. Демонстрация и планы развития.",
    "ru/security/index.html": "Конфиденциальность и безопасность информационного сайта AI Tools Ecosystem: контроль публикаций и ограничения проведённых проверок.",
    "ru/status/index.html": "Текущий статус Local Media AI, CVLM Platform и LocalAIDevManager: этапы разработки, работающий прототип и ограничения публичного выпуска.",
}
OLD_META = '<meta name="robots" content="noindex,nofollow"/>'
NEW_META = '<meta name="robots" content="index,follow"/>'
OLD_HEADER = "  X-Robots-Tag: noindex, nofollow\n"
ROBOTS = ("User-agent: *\nAllow: /\nSitemap: " + ORIGIN + "/sitemap.xml\n").encode()

def is_production(env=None):
    env = os.environ if env is None else env
    return env.get("CF_PAGES") == "1" and env.get("CF_PAGES_BRANCH") == "main"

def url(path):
    return ORIGIN + "/" + path.removesuffix("index.html")

def sitemap():
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join('  <url><loc>' + url(p) + '</loc></url>\n' for p in sorted(DESCRIPTIONS))
            + '</urlset>\n').encode()

def render(path, data):
    if path == "robots.txt":
        if data != b"User-agent: *\nDisallow: /\n":
            raise ValueError("Unexpected robots source")
        return ROBOTS
    if path not in DESCRIPTIONS:
        if path.endswith(".html") and OLD_META.encode() not in data:
            raise ValueError("Missing draft noindex: " + path)
        return data
    text = data.decode("utf-8")
    if text.count(OLD_META) != 1 or text.count("</head>") != 1:
        raise ValueError("Unexpected HTML head: " + path)
    head, body = text.split("</head>", 1)
    if OLD_META not in head or re.search(r'(?:name|property)="(?:description|og:[^"]+)"|rel="canonical"|rel="alternate"', head, re.I):
        raise ValueError("Existing SEO metadata requires review: " + path)
    titles = re.findall(r"<title>([^<]+)</title>", head)
    if len(titles) != 1:
        raise ValueError("Missing or ambiguous title: " + path)
    title = escape(unescape(titles[0]), quote=True)
    desc = escape(DESCRIPTIONS[path], quote=True)
    en = path.removeprefix("ru/")
    ru = "ru/" + en
    tags = [
        f'<meta name="description" content="{desc}"/>',
        f'<link rel="canonical" href="{url(path)}"/>',
        f'<link rel="alternate" hreflang="en" href="{url(en)}"/>',
        f'<link rel="alternate" hreflang="ru" href="{url(ru)}"/>',
        f'<link rel="alternate" hreflang="x-default" href="{url(en)}"/>',
        '<meta property="og:type" content="website"/>',
        f'<meta property="og:title" content="{title}"/>',
        f'<meta property="og:description" content="{desc}"/>',
        f'<meta property="og:url" content="{url(path)}"/>',
    ]
    return (head.replace(OLD_META, NEW_META, 1) + "\n" + "\n".join(tags) + "\n</head>" + body).encode("utf-8")

def production_headers(data):
    if data.count(OLD_HEADER.encode()) != 1:
        raise ValueError("Unexpected staging robots header")
    result = data.replace(OLD_HEADER.encode(), b"", 1)
    if b"x-robots-tag" in result.lower():
        raise ValueError("Unexpected additional robots header")
    return result

def apply(root: Path, expected):
    """Called only after the original frozen bundle and headers have passed."""
    if not set(DESCRIPTIONS) <= expected or "robots.txt" not in expected or "sitemap.xml" in expected:
        raise ValueError("Unexpected approved inventory")
    changes = {p: render(p, (root / p).read_bytes()) for p in expected}
    headers = production_headers((root / "_headers").read_bytes())
    for p, content in changes.items():
        if p in DESCRIPTIONS or p == "robots.txt":
            (root / p).write_bytes(content)
    (root / "_headers").write_bytes(headers)
    (root / "sitemap.xml").write_bytes(sitemap())
