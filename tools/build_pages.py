#!/usr/bin/env python3
"""Generate the static HTML pages for wellspring-consultancy.com.

Run from the project root:  python3 tools/build_pages.py
Pages are written into site/. Shared header, footer and SEO tags live here
so every page stays consistent. Edit the text in this file, run it, then
upload the contents of site/ to the web host.
Needs Python 3.8+ and Pillow (only to read image sizes).
"""
import base64
import hashlib
import json
import os
import re
from datetime import date
from html import escape
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
IMG_DIR = SITE_DIR / "assets" / "img"

# Public address of the site. Override with the SITE_URL environment variable, e.g. for GitHub Pages:
#   SITE_URL=https://user.github.io/repo-name python3 tools/build_pages.py
# Any path in it (here "/repo-name") is added in front of every internal link.
SITE = os.environ.get("SITE_URL", "https://wellspring-consultancy.com").rstrip("/")
BASE_PATH = re.sub(r"^https?://[^/]+", "", SITE)
NAME = "Wellspring Consultancy LLC"
PHONE_DISPLAY = "+1 (320) 292-2730"
PHONE_TEL = "+13202922730"
PHONE_HTML = "+1&nbsp;(320)&nbsp;292&#8209;2730"  # non-breaking, so the number never wraps
EMAIL = "info@wellspring-consultancy.com"
LOCATION = "St. Cloud, Minnesota"
SOCIAL = {
    "LinkedIn": "https://www.linkedin.com/company/wellspring-consulting-llc",
    "Facebook": "https://www.facebook.com/wellspringmn",
    "Instagram": "https://www.instagram.com/wellspringmn",
    "X (Twitter)": "https://twitter.com/wellspringmn",
}
MAP_SRC = ("https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d178908.1299614885!2d-94.31334137460661!3d45.521360005193024"
           "!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x52b48aa982cb02f5%3A0x55b4e60ed08b7f44!2sSt%20Cloud%2C%20MN%2C%20USA"
           "!5e0!3m2!1sen!2sus!4v1752562706424!5m2!1sen!2sus")
TODAY = date.today()


def asset_version(rel):
    """Short content hash, so browsers fetch CSS/JS again whenever the file changes."""
    return hashlib.sha256((SITE_DIR / rel).read_bytes()).hexdigest()[:10]


# Inline script that marks JS as available before first paint (its hash goes into the CSP in .htaccess).
JS_FLAG = "document.documentElement.classList.add('js')"
JS_FLAG_HASH = "sha256-" + base64.b64encode(hashlib.sha256(JS_FLAG.encode()).digest()).decode()

# ---------------------------------------------------------------------------
# Icons (24x24, stroke-based, drawn for this site)
# ---------------------------------------------------------------------------
ICON_PATHS = {
    "education": '<path d="M2 9.5 12 5l10 4.5-10 4.5L2 9.5Z"/><path d="M6 11.3V16c0 1.4 2.7 3 6 3s6-1.6 6-3v-4.7"/><path d="M22 9.5V15"/>',
    "healthcare": '<path d="M12 20s-7.5-4.4-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.6-7.5 10-7.5 10Z"/><path d="M8 12h2l1.2-2.2L13 14l1.2-2H16"/>',
    "multilingual": '<path d="M4 5h9M8.5 3v2M6 5c.6 3 2.6 5.4 5.5 6.5"/><path d="M11 5c-.6 3.4-3 6.2-6.5 7.3"/><path d="m13 21 3.8-9 3.7 9M14.2 18.2h5.2"/>',
    "compliance": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.2 7.5 9.5 4.3-1.3 7.5-4.9 7.5-9.5V6L12 3Z"/><path d="m8.8 12.2 2.2 2.2 4.3-4.6"/>',
    "monitoring": '<path d="M4 4v16h16"/><path d="m7.5 14.5 3.5-4 3 2.5 5-6"/><circle cx="19" cy="7" r=".6"/>',
    "expertise": '<circle cx="12" cy="9" r="5"/><path d="m8.6 12.8-1.3 7.7L12 18l4.7 2.5-1.3-7.7"/>',
    "personal": '<circle cx="12" cy="12" r="8.5"/><path d="m15.5 8.5-2 5-5 2 2-5 5-2Z"/>',
    "inclusive": '<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="9" r="2.5"/><path d="M2.5 19.5c.6-3 2.8-5 5.5-5s4.9 2 5.5 5"/><path d="M14 14.6c.8-.4 1.6-.6 2.5-.6 2.4 0 4.3 1.7 4.9 4.5"/>',
    "evidence": '<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5.5 5.5"/><path d="M8 12.5v-2M10.5 12.5v-4M13 12.5V10"/>',
    "phone": '<path d="M5 3.5h3.2l1.6 4-2.1 1.3a10.5 10.5 0 0 0 5.5 5.5l1.3-2.1 4 1.6V17a2 2 0 0 1-2 2A15.5 15.5 0 0 1 3 5.5a2 2 0 0 1 2-2Z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>',
    "pin": '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.4"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "check": '<path d="m5 12.5 4.2 4.2L19 7"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "zoom": '<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5.5 5.5M10.5 8v5M8 10.5h5"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "users": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c.5-3.4 3-5.6 6-5.6s5.5 2.2 6 5.6"/><path d="M16 4.9a3.2 3.2 0 0 1 0 6.2M18 14.6c1.7.7 2.8 2.6 3 5.4"/>',
    "school": '<path d="M3 21h18M5 21V10l7-4 7 4v11"/><path d="M10 21v-5h4v5M12 6V3h3"/>',
    "building": '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2M10.5 21v-3h3v3"/>',
    "heart": '<path d="M12 20s-7.5-4.4-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.6-7.5 10-7.5 10Z"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8"/>',
}
SOCIAL_ICONS = {
    "LinkedIn": '<path fill="currentColor" stroke="none" d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.75h4V21H3V9.75Zm6.5 0h3.8v1.55h.06c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.77 2.65 4.77 6.1V21h-4v-4.95c0-1.18-.02-2.7-1.65-2.7-1.65 0-1.9 1.29-1.9 2.62V21h-3.85V9.75Z"/>',
    "Facebook": '<path fill="currentColor" stroke="none" d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.87.25-1.46 1.5-1.46h1.6V4.45A21 21 0 0 0 14.27 4.3c-2.3 0-3.87 1.4-3.87 3.98v2.22H7.8v3h2.6V21h3.1Z"/>',
    "Instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".8" fill="currentColor"/>',
    "X (Twitter)": '<path fill="currentColor" stroke="none" d="M17.75 3h3.07l-6.7 7.66L22 21h-6.17l-4.83-6.32L5.47 21H2.4l7.17-8.2L2 3h6.33l4.37 5.77L17.75 3Zm-1.08 16.17h1.7L7.4 4.74H5.58l11.09 14.43Z"/>',
}


def icon(name, cls=""):
    paths = ICON_PATHS.get(name) or SOCIAL_ICONS[name]
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{paths}</svg>')


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------
_size_cache = {}


def img_size(filename):
    if filename not in _size_cache:
        with Image.open(IMG_DIR / filename) as im:
            _size_cache[filename] = im.size
    return _size_cache[filename]


def picture(name, alt, sizes="(min-width: 960px) 50vw, 100vw", eager=False, cls=""):
    w, h = img_size(f"{name}-1024.jpg")
    srcset = ", ".join(f"/assets/img/{name}-{x}.webp {x}w" for x in (640, 1024, 1600))
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return (f'<picture{c}><source type="image/webp" srcset="{srcset}" sizes="{sizes}">'
            f'<img src="/assets/img/{name}-1024.jpg" width="{w}" height="{h}" alt="{escape(alt)}" {load} decoding="async"></picture>')


# ---------------------------------------------------------------------------
# Services (wording comes from the existing website)
# ---------------------------------------------------------------------------
SERVICES = [
    {
        "slug": "education",
        "short": "Education Consulting",
        "title": "Holistic Education Consulting & Strategic Academic Planning",
        "icon": "education",
        "img": "education",
        "img_alt": "Two education professionals reviewing planning documents together at a table",
        "card": "Creating inclusive and equitable environments in schools through professional development and academic programs.",
        "seo_title": "Education Consulting in St. Cloud, MN | Wellspring Consultancy",
        "seo_desc": "Education consulting in St. Cloud, MN: academic planning, equity and inclusion training, classroom management, attendance strategies and staff development.",
        "lead": "Strategic academic planning and institutional support designed to empower schools and organizations to adapt, innovate, and excel in a rapidly evolving educational landscape.",
        "intro": [
            "Our holistic education consulting services provide strategic academic planning and institutional support designed to empower schools and organizations to adapt, innovate, and excel in a rapidly evolving educational landscape.",
            "We focus on creating inclusive and equitable environments in schools through professional development and academic programs, working alongside your leaders, teachers and staff.",
        ],
        "features": [
            ("Academic Planning & Excellence Strategies", "Strategic academic planning and institutional support, including mentorship programs for struggling students and enrichment for high achievers."),
            ("Equity & Inclusion Training", "Professional development workshops focused on cultural competency and unconscious bias."),
            ("Classroom Management & Behavioral Interventions", "Strategies such as PBIS (Positive Behavioral Interventions and Supports) and restorative practices."),
            ("Student Attendance Strategies", "Attendance programs with strategies to reduce absenteeism and increase student engagement."),
            ("Professional Development", "Workshops and training for educators and staff, shaped around your school's goals and community."),
        ],
        "extra": {
            "eyebrow": "Inclusion training",
            "title": "Diversity, Equity & Inclusion Training",
            "img": "inclusion-training",
            "img_alt": "A facilitator leading a group discussion with colleagues around a table",
            "text": "We believe inclusive workplaces are more productive, resilient, and future-ready. Our programs are crafted to build respectful, inclusive, and equitable cultures that allow every voice to be heard.",
            "points": [
                "Address unconscious bias and build awareness",
                "Improve inclusive communication and leadership",
                "Identify systemic barriers to equity",
                "Cultivate belonging and psychological safety",
            ],
        },
        "audience": "Schools and education-focused organizations",
    },
    {
        "slug": "healthcare",
        "short": "Healthcare Consulting",
        "title": "Healthcare Operations & Compliance Consulting",
        "icon": "healthcare",
        "img": "healthcare",
        "img_alt": "A healthcare professional with a clipboard talking with a colleague",
        "card": "Helping organizations streamline operations and support quality patient care through compliance and optimization.",
        "seo_title": "Healthcare Consulting & Compliance, Minnesota | Wellspring",
        "seo_desc": "Healthcare operations and compliance consulting in Minnesota: regulatory guidance, HIPAA and cultural-competency training, and program optimization.",
        "lead": "Strategic support for healthcare organizations seeking operational efficiency and regulatory compliance.",
        "intro": [
            "We provide strategic support for healthcare systems seeking operational efficiency and regulatory compliance. We help you improve processes, meet standards, and deliver care with confidence.",
            "Our work helps organizations streamline operations and support quality patient care through compliance and optimization.",
        ],
        "features": [
            ("Healthcare Operations", "Reviewing and improving day-to-day processes so your teams can work more efficiently."),
            ("State & Federal Regulatory Compliance", "Guidance on medical billing, coding, and regulatory requirements."),
            ("Staff Training & Development", "Tailored training on HIPAA compliance and cultural competency."),
            ("Healthcare Program Optimization", "Enhancing service delivery and reducing operational inefficiencies."),
        ],
        "note": "Wellspring Consultancy provides consulting and training. We are not a law firm and do not provide legal advice; for legal questions about your obligations, please consult a qualified attorney.",
        "audience": "Healthcare providers and healthcare-related organizations",
    },
    {
        "slug": "multilingual-communication",
        "short": "Multilingual Communication",
        "title": "Cross-Cultural & Multilingual Communication",
        "icon": "multilingual",
        "img": "interpretation",
        "img_alt": "Two professionals in conversation beside a laptop",
        "card": "Cross-cultural and multilingual solutions for inclusive, accessible communication across communities.",
        "seo_title": "Translation & Interpretation Services, Minnesota | Wellspring",
        "seo_desc": "Translation, interpretation and cross-cultural communication from St. Cloud, MN, helping organizations deliver accessible, culturally sensitive services.",
        "lead": "Effective communication across diverse languages and cultures, so your services reach everyone in your community.",
        "intro": [
            "Our cross-cultural and multilingual services facilitate effective communication across diverse languages and cultures.",
            "We support organizations in delivering accessible, inclusive, and culturally sensitive services to the communities they serve.",
        ],
        "features": [
            ("Translation", "Written materials prepared so the people you serve can read them in their own language."),
            ("Interpretation", "Spoken-language support so people who do not share a language can communicate clearly."),
            ("Cross-Cultural Communication", "Helping teams understand cultural context and communicate with respect and care."),
            ("Accessible Communication", "Clear, inclusive and culturally sensitive communication that makes services easier to use."),
        ],
        "note": "Please contact us to discuss the languages, formats and timing you need.",
        "audience": "Schools, healthcare providers, non-profits and community organizations",
    },
    {
        "slug": "compliance",
        "short": "Compliance & Optimization",
        "title": "Compliance & Optimization",
        "icon": "compliance",
        "img": "compliance",
        "img_alt": "Colleagues discussing charts on a computer screen during a meeting",
        "card": "Consulting to strengthen compliance programs and optimize operations across healthcare and homecare.",
        "seo_title": "Healthcare & Homecare Compliance Consulting | Wellspring",
        "seo_desc": "Compliance consulting and program optimization for non-profits, emerging businesses and homecare organizations in Minnesota.",
        "lead": "Comprehensive compliance consulting and program optimization for non-profit organizations and emerging businesses.",
        "intro": [
            "We offer comprehensive compliance consulting and program optimization services designed for non-profit organizations and emerging businesses.",
            "Our solutions help you navigate regulatory requirements confidently while enhancing operational effectiveness to support your growth and mission.",
        ],
        "features": [
            ("Organizational Compliance", "Helping you understand and navigate the regulatory requirements that apply to your programs."),
            ("Compliance Consulting for Homecare Services", "Support for homecare organizations working toward regulatory compliance and enhanced service delivery."),
            ("Program Efficiency Optimization", "Streamlining operations for better performance."),
        ],
        "note": "Wellspring Consultancy provides consulting and training. We are not a law firm and do not provide legal advice.",
        "audience": "Non-profits, emerging businesses, and healthcare and homecare organizations",
    },
    {
        "slug": "monitoring-evaluation",
        "short": "Monitoring & Evaluation",
        "title": "Monitoring & Evaluation",
        "icon": "monitoring",
        "img": "monitoring-evaluation",
        "img_alt": "Two people reviewing a report with charts at a desk",
        "card": "Designing and implementing monitoring and evaluation frameworks to measure impact and drive improvement.",
        "seo_title": "Monitoring & Evaluation Consulting, Minnesota | Wellspring",
        "seo_desc": "Monitoring and evaluation (M&E) frameworks for programs and projects: impact measurement, performance tracking and evidence-based improvement.",
        "lead": "Effective Monitoring & Evaluation frameworks that help organizations measure impact, track progress, and make better decisions.",
        "intro": [
            "We design and implement effective Monitoring & Evaluation (M&E) frameworks to help organizations measure impact, track progress, and enhance decision-making.",
            "Our M&E services support accountability, efficiency, and continuous improvement across programs and projects.",
        ],
        "features": [
            ("Impact Measurement", "Assessing the effectiveness of programs and interventions."),
            ("Performance Tracking", "Building data-driven systems to monitor progress over time."),
            ("Evidence-Based Improvement", "Using insights to refine strategies and strengthen outcomes."),
        ],
        "audience": "Programs, projects, non-profits and public-serving organizations",
    },
]

STEPS = [
    ("Discover", "Understand the organization's needs.",
     "We start by listening: your goals, the people you serve, and what is and is not working today."),
    ("Assess", "Identify challenges and opportunities.",
     "We review processes, programs and information with you to pinpoint gaps, risks and strengths to build on."),
    ("Strategize", "Develop tailored solutions.",
     "Together we shape a practical plan that fits your context, capacity and community."),
    ("Implement", "Support meaningful improvements.",
     "We work side-by-side with your team through training, tools and hands-on support as changes take hold."),
    ("Evaluate", "Measure progress and impact.",
     "We look at what changed, learn from the results and refine the approach for lasting impact."),
]

PILLARS = [
    ("expertise", "Professional Expertise", "Industry knowledge across education, healthcare, compliance and multilingual communication."),
    ("personal", "Personalized Solutions", "Guidance tailored to your organization, your people and your goals; never one-size-fits-all."),
    ("inclusive", "Inclusive Practices", "Equity and cultural sensitivity built into how we work and what we recommend."),
    ("evidence", "Evidence-Based Strategies", "Decisions grounded in assessment, data and measurable progress."),
]

CERTS = [
    {
        "img": "cert-ctg", "w": 300, "h": 300,
        "title": "Certified Targeted Group Business",
        "alt": "Minnesota Certified Targeted Group Business badge: Women, Minorities, Individuals with Disabilities",
        "caption": "Minnesota “Certified Targeted Group Business” badge (Women | Minorities | Individuals with Disabilities).",
    },
    {
        "img": "cert-mnucp", "w": 300, "h": 78,
        "title": "Minnesota Unified Certification Program",
        "alt": "MNUCP, Minnesota Unified Certification Program logo",
        "caption": "Minnesota Unified Certification Program (MNUCP).",
    },
]


# ---------------------------------------------------------------------------
# Shared page parts
# ---------------------------------------------------------------------------
NAV = [
    ("/", "Home"),
    ("/about/", "About Us"),
    ("/services/", "Services"),
    ("/approach/", "Our Approach"),
    ("/certifications/", "Certifications"),
    ("/contact/", "Contact"),
]


def header(path):
    items = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == path else ""
        if href == "/services/":
            in_services = path.startswith("/services/")
            sub = "".join(
                f'<li><a href="/services/{s["slug"]}/"{" aria-current=\"page\"" if path == f"/services/{s["slug"]}/" else ""}>{escape(s["short"])}</a></li>'
                for s in SERVICES)
            sub += f'<li><a class="submenu-all" href="/services/"{cur}>All services overview</a></li>'
            items.append(
                '<li class="has-sub">'
                f'<button class="nav-link" type="button" data-submenu-toggle aria-expanded="false" aria-controls="submenu-services"'
                f'{" aria-current=\"page\"" if in_services else ""}>Services {icon("chev", "chev")}</button>'
                f'<ul class="submenu" id="submenu-services" hidden>{sub}</ul></li>')
        else:
            items.append(f'<li><a class="nav-link" href="{href}"{cur}>{label}</a></li>')
    return f"""<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="/">
      <picture><source type="image/webp" srcset="/assets/img/logo-mark.webp"><img src="/assets/img/logo-mark.png" width="{round(img_size('logo-mark.png')[0] * 44 / img_size('logo-mark.png')[1])}" height="44" alt=""></picture>
      <span class="brand-text"><span class="brand-name">Wellspring</span><span class="brand-sub">Consultancy LLC</span></span><span class="visually-hidden"> (home)</span>
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">
      <span class="nav-toggle-bars" aria-hidden="true"><span></span><span></span><span></span></span>
    </button>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul>{''.join(items)}</ul>
      <div class="nav-cta"><a class="btn btn--sm" href="/contact/#consultation-form">Book a Consultation</a></div>
    </nav>
  </div>
</header>"""


def footer():
    svc = "".join(f'<li><a href="/services/{s["slug"]}/">{escape(s["short"])}</a></li>' for s in SERVICES)
    soc = "".join(f'<li><a href="{u}" rel="noopener" target="_blank" aria-label="{NAME} on {n} (opens in a new tab)">{icon(n)}</a></li>' for n, u in SOCIAL.items())
    w, h = img_size("logo-full.png")
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand-logo" href="/" aria-label="{NAME}, home"><picture><source type="image/webp" srcset="/assets/img/logo-full.webp"><img src="/assets/img/logo-full.png" width="{w // 2}" height="{h // 2}" alt="Wellspring logo" loading="lazy"></picture></a>
        <p>Strategic consulting in education, healthcare, compliance and multilingual communication for organizations across Minnesota.</p>
        <ul class="social">{soc}</ul>
      </div>
      <div>
        <h2>Explore</h2>
        <ul class="footer-links">
          <li><a href="/about/">About Us</a></li>
          <li><a href="/services/">Services</a></li>
          <li><a href="/approach/">Our Approach</a></li>
          <li><a href="/certifications/">Certifications</a></li>
          <li><a href="/contact/">Contact</a></li>
        </ul>
      </div>
      <div>
        <h2>Services</h2>
        <ul class="footer-links">{svc}</ul>
      </div>
      <div>
        <h2>Contact</h2>
        <ul class="footer-links footer-contact">
          <li>{icon("phone")}<a href="tel:{PHONE_TEL}">{PHONE_HTML}</a></li>
          <li>{icon("mail")}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li>{icon("pin")}<span>{LOCATION}</span></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <p class="mb-0">&copy; <span data-year>{TODAY.year}</span> {NAME}. All rights reserved.</p>
      <ul>
        <li><a href="/privacy/">Privacy Policy</a></li>
        <li><a href="/terms/">Terms &amp; Conditions</a></li>
      </ul>
    </div>
  </div>
</footer>
<button class="to-top" type="button" aria-label="Back to top">{icon("up")}</button>"""


ORG_ID = f"{SITE}/#organization"


def org_schema():
    return {
        "@type": "ProfessionalService",
        "@id": ORG_ID,
        "name": NAME,
        "alternateName": "Wellspring Consulting LLC",
        "url": f"{SITE}/",
        "logo": f"{SITE}/assets/img/logo-full-large.png",
        "image": f"{SITE}/assets/img/og-image.jpg",
        "description": "Strategic consulting in education, healthcare, compliance, multilingual communication and monitoring and evaluation, based in St. Cloud, Minnesota.",
        "telephone": "+1-320-292-2730",
        "email": EMAIL,
        "address": {"@type": "PostalAddress", "addressLocality": "St. Cloud", "addressRegion": "MN", "addressCountry": "US"},
        "areaServed": {"@type": "State", "name": "Minnesota"},
        "sameAs": list(SOCIAL.values()),
        "knowsAbout": ["Education consulting", "Healthcare consulting", "Healthcare compliance", "Cross-cultural communication",
                       "Translation", "Interpretation", "Monitoring and evaluation", "Diversity, equity and inclusion training"],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Consulting services",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@id": f"{SITE}/services/{s['slug']}/#service"}} for s in SERVICES],
        },
    }


def breadcrumbs_html(crumbs):
    if not crumbs:
        return ""
    lis = []
    for i, (label, href) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            lis.append(f'<li aria-current="page">{escape(label)}</li>')
        else:
            lis.append(f'<li><a href="{href}">{escape(label)}</a></li>')
    return f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'


def breadcrumbs_schema(crumbs):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": label, "item": f"{SITE}{href}"} for i, (label, href) in enumerate(crumbs)],
    }


def page(path, title, desc, body, crumbs=None, schema=None, noindex=False, og_image="og-image.jpg"):
    url = f"{SITE}{path}"
    graph = [{"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": NAME, "publisher": {"@id": ORG_ID}, "inLanguage": "en-US"},
             org_schema(),
             {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": title, "description": desc,
              "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": ORG_ID}, "inLanguage": "en-US"}]
    if crumbs:
        graph.append(breadcrumbs_schema(crumbs))
    if schema:
        graph.extend(schema)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    return f"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="{robots}">
{'' if noindex else f'<link rel="canonical" href="{url}">'}
<meta name="theme-color" content="#0c1a36">
<meta name="format-detection" content="telephone=no">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{NAME}: Empowering Organizations. Transforming Communities.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(desc)}">
<meta name="twitter:image" content="{SITE}/assets/img/{og_image}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/img/icon-192.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/fraunces-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/source-sans-3-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={asset_version("assets/css/site.css")}">
<script>{JS_FLAG}</script>
<script src="/assets/js/site.js?v={asset_version("assets/js/site.js")}" defer></script>
<script type="application/ld+json">{ld}</script>
</head>
<body>
{header(path)}
<main id="main" tabindex="-1">
{body}
</main>
{footer()}
</body>
</html>
"""


def page_hero(title, lead, crumbs, eyebrow=None, photo=None, photo_alt=""):
    eb = f'<p class="eyebrow">{escape(eyebrow)}</p>' if eyebrow else ""
    media = f'<div class="page-hero-media">{picture(photo, photo_alt, sizes="100vw", eager=True)}</div>' if photo else ""
    cls = "page-hero page-hero--photo" if photo else "page-hero"
    return f"""<section class="{cls}">
  {media}
  <div class="container">
    {breadcrumbs_html(crumbs)}
    {eb}
    <h1>{title}</h1>
    <p class="lead">{lead}</p>
  </div>
</section>"""


def cta_band(title="Let's talk about your organization's goals.",
             text="Whether you are in education, healthcare, a business or a non-profit organization, Wellspring is here to listen, guide and support your goals.",
             service_slug=None, anchor_id=None):
    q = f"?service={service_slug}" if service_slug else ""
    aid = f' id="{anchor_id}"' if anchor_id else ""
    return f"""<section class="section section--tight"{aid}>
  <div class="container">
    <div class="cta-band" data-reveal>
      <p class="eyebrow">Book a consultation</p>
      <h2>{title}</h2>
      <p>{text}</p>
      <div class="btn-row">
        <a class="btn btn--gold" href="/contact/{q}#consultation-form">Schedule a Consultation {icon("arrow")}</a>
        <a class="btn btn--ghost-light" href="tel:{PHONE_TEL}">{icon("phone")}Call&nbsp;{PHONE_HTML}</a>
      </div>
    </div>
  </div>
</section>"""


def service_cards(heading_level="h3"):
    cards = []
    for i, s in enumerate(SERVICES):
        cards.append(f"""<article class="service-card" data-reveal>
  <span class="service-num" aria-hidden="true">0{i + 1}</span>
  <span class="icon-badge">{icon(s["icon"])}</span>
  <{heading_level}><a href="/services/{s["slug"]}/">{escape(s["title"])}</a></{heading_level}>
  <p>{escape(s["card"])}</p>
  <span class="link-arrow" aria-hidden="true">Learn more {icon("arrow")}</span>
</article>""")
    return f'<div class="service-grid">{"".join(cards)}</div>'


def timeline(horizontal=False, detailed=False):
    cls = "timeline timeline--horizontal" if horizontal else "timeline"
    items = []
    for i, (verb, short, long_) in enumerate(STEPS):
        text = f"{escape(short)} {escape(long_)}" if detailed else escape(short)
        items.append(f"""<li class="timeline-step" data-reveal>
  <span class="timeline-marker" aria-hidden="true">0{i + 1}</span>
  <div><h3><span class="step-verb">Step {i + 1}</span>{verb}</h3><p>{text}</p></div>
</li>""")
    return f'<ol class="{cls}">{"".join(items)}</ol>'


def cert_cards():
    out = []
    for c in CERTS:
        out.append(f"""<figure class="cert-card" data-reveal>
  <button class="cert-open" type="button" data-cert-open data-full="/assets/img/{c["img"]}.jpg" data-title="{escape(c["title"])}" data-caption="{escape(c["caption"])}" aria-label="View larger: {escape(c["title"])}">
    <picture><source type="image/webp" srcset="/assets/img/{c["img"]}.webp"><img src="/assets/img/{c["img"]}.jpg" width="{c["w"]}" height="{c["h"]}" alt="{escape(c["alt"])}" loading="lazy" decoding="async"></picture>
  </button>
  <figcaption><h3>{escape(c["title"])}</h3><p>{escape(c["caption"])}</p><span class="cert-hint">{icon("zoom")} Select the badge to enlarge</span></figcaption>
</figure>""")
    return f'<div class="cert-grid">{"".join(out)}</div>'


LIGHTBOX = f"""<dialog class="lightbox" id="cert-lightbox" aria-labelledby="lightbox-title">
  <button class="lightbox-close" type="button" aria-label="Close">{icon("close")}</button>
  <div class="lightbox-body">
    <h2 id="lightbox-title" class="visually-hidden" data-lightbox-title>Certification</h2>
    <img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="">
    <p data-lightbox-caption></p>
  </div>
</dialog>"""


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def home():
    pillars = "".join(f"""<div class="pillar" data-reveal>
  <span class="icon-badge">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></div>""" for ic, t, d in PILLARS)
    body = f"""<section class="hero" aria-labelledby="hero-title">
  <div class="hero-media">{picture("consulting", "A Wellspring consultant presenting a report to a client in a bright office", sizes="100vw", eager=True)}</div>
  <svg class="hero-lines" viewBox="0 0 1440 800" preserveAspectRatio="none" aria-hidden="true" focusable="false">
    <path d="M-20 640 C 320 560, 520 720, 860 600 S 1300 420, 1460 470"/>
    <path d="M-20 700 C 300 640, 560 780, 900 660 S 1320 500, 1460 540"/>
  </svg>
  <div class="container">
    <div class="hero-content">
      <p class="eyebrow">Consulting &middot; {LOCATION}</p>
      <h1 id="hero-title">Empowering Organizations. <em>Transforming Communities.</em></h1>
      <p class="lead">Strategic consulting solutions in education, healthcare, compliance and multilingual communication, helping organizations create lasting impact.</p>
      <div class="btn-row">
        <a class="btn btn--gold" href="/services/">Explore Our Services {icon("arrow")}</a>
        <a class="btn btn--ghost-light" href="/contact/#consultation-form">{icon("calendar")} Schedule a Consultation</a>
      </div>
      <p class="hero-meta">{icon("pin")} Serving schools, healthcare providers, businesses and communities across Minnesota</p>
    </div>
  </div>
</section>

<section class="pillars" aria-labelledby="pillars-title">
  <div class="container">
    <h2 id="pillars-title" class="visually-hidden">Why organizations work with Wellspring</h2>
    <div class="pillar-grid">{pillars}</div>
  </div>
</section>

<section class="section" id="about" aria-labelledby="about-title">
  <div class="container split split--top">
    <div class="media-frame" data-reveal>
      {picture("cross-cultural", "A diverse team in discussion around a conference table")}
    </div>
    <div data-reveal>
      <p class="eyebrow">Who we are</p>
      <h2 id="about-title">A St. Cloud partner for positive, lasting change</h2>
      <p class="lead">At {NAME} in St. Cloud, we partner with schools, healthcare providers, and communities to deliver personalized, evidence-based solutions in education, healthcare, and interpretation services, helping Minnesotans thrive through positive change.</p>
      <div class="mvv">
        <div class="mvv-item"><span class="mvv-num">i.</span><div><h3>Our Mission</h3><p>To deliver transformative consulting solutions that empower organizations to grow with equity, strategy, and measurable success.</p></div></div>
        <div class="mvv-item"><span class="mvv-num">ii.</span><div><h3>Our Vision</h3><p>To be Minnesota's go-to partner for inclusive consulting, known for our insight, integrity, and lasting community impact.</p></div></div>
        <div class="mvv-item"><span class="mvv-num">iii.</span><div><h3>Our Values</h3><p>We champion transparency, equity, innovation, and excellence, building client relationships based on trust.</p></div></div>
      </div>
      <a class="link-arrow mt-2" href="/about/">More about Wellspring {icon("arrow")}</a>
    </div>
  </div>
</section>

<section class="section section--ivory" id="services" aria-labelledby="services-title">
  <div class="container">
    <div class="section-head section-head--center" data-reveal>
      <p class="eyebrow">Our expertise</p>
      <h2 id="services-title">Consulting services built around your mission</h2>
      <p class="lead">Five connected areas of expertise, each delivered with care for the people and communities you serve.</p>
    </div>
    {service_cards()}
  </div>
</section>

<section class="section section--navy" id="approach" aria-labelledby="approach-title">
  <div class="container">
    <div class="section-head" data-reveal>
      <p class="eyebrow">Our approach</p>
      <h2 id="approach-title">How we work with you</h2>
      <p class="lead">A clear, collaborative five-step process, from first conversation to measurable progress.</p>
    </div>
    {timeline(horizontal=True)}
    <p class="mt-2"><a class="btn btn--ghost-light" href="/approach/">See our approach in detail {icon("arrow")}</a></p>
  </div>
</section>

<section class="section" id="certification" aria-labelledby="cert-title">
  <div class="container split">
    <div data-reveal>
      <p class="eyebrow">Certifications</p>
      <h2 id="cert-title">Our certifications</h2>
      <p class="lead">These credentials reflect our ongoing commitment to recognized standards and inclusive practices.</p>
      <a class="btn btn--outline" href="/certifications/">View certifications {icon("arrow")}</a>
    </div>
    {cert_cards()}
  </div>
</section>

{cta_band(anchor_id="contact")}
{LIGHTBOX}"""
    return page("/", "Wellspring Consultancy | Education & Healthcare Consulting, MN",
                "Wellspring Consultancy LLC in St. Cloud, MN: education consulting, healthcare compliance, translation and interpretation, and monitoring and evaluation.",
                body)


def about():
    crumbs = [("Home", "/"), ("About Us", "/about/")]
    values = [
        ("Transparency", "Open, honest communication at every stage, so you always know where things stand."),
        ("Equity", "Fair, inclusive practices that consider everyone your organization serves."),
        ("Innovation", "Fresh, practical thinking to help you adapt in changing environments."),
        ("Excellence", "Careful, high-quality work that you can build on with confidence."),
    ]
    vals = "".join(f'<div class="feature" data-reveal><span class="tick">{icon("check")}</span><div><h3>{t}</h3><p>{d}</p></div></div>' for t, d in values)
    serve = [("school", "Schools and education organizations"), ("heart", "Healthcare and homecare providers"),
             ("building", "Non-profits and emerging businesses"), ("users", "Community organizations")]
    serve_html = "".join(f'<div class="pillar" data-reveal><span class="icon-badge">{icon(i)}</span><h3>{t}</h3></div>' for i, t in serve)
    pill = "".join(f'<div class="feature" data-reveal><span class="tick">{icon(ic)}</span><div><h3>{t}</h3><p>{d}</p></div></div>' for ic, t, d in PILLARS)
    body = f"""{page_hero("About Wellspring Consultancy", "Empowering organizations for lasting impact through strategy, equity and purpose.", crumbs, eyebrow="About us")}

<section class="section" aria-labelledby="who-title">
  <div class="container split">
    <div data-reveal>
      <p class="eyebrow">Who we are</p>
      <h2 id="who-title">Consulting rooted in community</h2>
      <p class="lead">At {NAME} in St. Cloud, we partner with schools, healthcare providers, and communities to deliver personalized, evidence-based solutions in education, healthcare, and interpretation services, helping Minnesotans thrive through positive change.</p>
      <p>Our consultants bring a unique mix of industry knowledge and personalized guidance to help you navigate complexity, innovate with clarity, and grow sustainably. Whether you are in education, a business or a non-profit organization, Wellspring is here to listen, guide and support your goals.</p>
    </div>
    <div class="media-frame media-frame--left" data-reveal>
      {picture("consulting", "A Wellspring consultant reviewing a report with a client")}
    </div>
  </div>
</section>

<section class="section section--ivory" aria-labelledby="mvv-title">
  <div class="container">
    <div class="section-head section-head--center" data-reveal>
      <p class="eyebrow">What guides us</p>
      <h2 id="mvv-title">Mission, vision and values</h2>
    </div>
    <div class="grid grid--2">
      <div class="aside-card" data-reveal><p class="eyebrow">Our mission</p><h3>To deliver transformative consulting solutions that empower organizations to grow with equity, strategy, and measurable success.</h3></div>
      <div class="aside-card" data-reveal><p class="eyebrow">Our vision</p><h3>To be Minnesota's go-to partner for inclusive consulting, known for our insight, integrity, and lasting community impact.</h3></div>
    </div>
    <h3 class="mt-2 text-center" data-reveal>Our values</h3>
    <div class="grid grid--4">{vals}</div>
  </div>
</section>

<section class="section" aria-labelledby="why-title">
  <div class="container">
    <div class="section-head" data-reveal>
      <p class="eyebrow">Why choose Wellspring</p>
      <h2 id="why-title">Partnership you can rely on</h2>
      <p class="lead">We work side-by-side with your team, from in-depth assessment to seamless implementation and lasting impact.</p>
    </div>
    <div class="grid grid--2">
      <div class="feature" data-reveal><span class="tick">{icon("evidence")}</span><div><h3>Strategic Analysis</h3><p>In-depth assessments that reveal opportunities and actionable insights tailored to your sector.</p></div></div>
      <div class="feature" data-reveal><span class="tick">{icon("users")}</span><div><h3>Partnership-Based Delivery</h3><p>We work side-by-side with your team, supporting implementation for lasting impact.</p></div></div>
      {pill}
    </div>
  </div>
</section>

<section class="section section--ivory section--tight" aria-labelledby="serve-title">
  <div class="container">
    <div class="section-head section-head--center" data-reveal>
      <p class="eyebrow">Who we serve</p>
      <h2 id="serve-title">Organizations we work with</h2>
    </div>
    <div class="pillar-grid">{serve_html}</div>
  </div>
</section>

{cta_band()}"""
    return page("/about/", "About Us | Wellspring Consultancy LLC, St. Cloud, Minnesota",
                "Learn about Wellspring Consultancy LLC in St. Cloud, MN: our mission, vision and values, and how we partner with schools, healthcare providers and communities.",
                body, crumbs)


def services_index():
    crumbs = [("Home", "/"), ("Services", "/services/")]
    rows = []
    for s in SERVICES:
        pts = "".join(f"<li>{escape(t)}</li>" for t, _ in s["features"])
        rows.append(f"""<article class="service-row" data-reveal>
  <div class="service-row-media">{picture(s["img"], s["img_alt"], sizes="(min-width: 900px) 45vw, 100vw")}</div>
  <div class="service-row-body">
    <span class="icon-badge">{icon(s["icon"])}</span>
    <h2 class="mt-2">{escape(s["title"])}</h2>
    <p>{escape(s["lead"])}</p>
    <ul>{pts}</ul>
    <a class="btn btn--outline btn--sm" href="/services/{s["slug"]}/">Learn more<span class="visually-hidden"> about {escape(s["title"])}</span> {icon("arrow")}</a>
  </div>
</article>""")
    schema = [{"@type": "ItemList", "name": "Wellspring Consultancy services",
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/services/{s['slug']}/", "name": s["title"]} for i, s in enumerate(SERVICES)]}]
    body = f"""{page_hero("Our Services", "Strategic consulting in education, healthcare, compliance, multilingual communication, and monitoring and evaluation.", crumbs, eyebrow="Our expertise")}
<section class="section">
  <div class="container service-index">{"".join(rows)}</div>
</section>
{cta_band()}"""
    return page("/services/", "Consulting Services in Minnesota | Wellspring Consultancy",
                "Education consulting, healthcare operations and compliance, translation and interpretation, compliance optimization, and monitoring and evaluation in Minnesota.",
                body, crumbs, schema)


def service_page(s):
    path = f"/services/{s['slug']}/"
    crumbs = [("Home", "/"), ("Services", "/services/"), (s["short"], path)]
    feats = "".join(f'<li class="feature" data-reveal><span class="tick">{icon("check")}</span><div><h3>{escape(t)}</h3><p>{escape(d)}</p></div></li>' for t, d in s["features"])
    intro = "".join(f"<p>{escape(p)}</p>" for p in s["intro"])
    note = f'<p class="notice mt-2">{escape(s["note"])}</p>' if s.get("note") else ""
    extra = ""
    if s.get("extra"):
        e = s["extra"]
        pts = "".join(f"<li>{icon('check')}<span>{escape(p)}</span></li>" for p in e["points"])
        extra = f"""<section class="section" aria-labelledby="extra-title">
  <div class="container split split--reverse">
    <div data-reveal>
      <p class="eyebrow">{escape(e["eyebrow"])}</p>
      <h2 id="extra-title">{escape(e["title"])}</h2>
      <p class="lead">{escape(e["text"])}</p>
      <ul class="check-list">{pts}</ul>
    </div>
    <div class="media-frame media-frame--left" data-reveal>{picture(e["img"], e["img_alt"])}</div>
  </div>
</section>"""
    related = "".join(f'<a href="/services/{o["slug"]}/"><span>{escape(o["title"])}</span><small>Learn more &rarr;</small></a>' for o in SERVICES if o is not s)
    steps = "".join(f"<li>{icon('check')}<span><strong>{v}:</strong> {escape(sh)}</span></li>" for v, sh, _ in STEPS)
    schema = [{"@type": "Service", "@id": f"{SITE}{path}#service", "name": s["title"], "serviceType": s["short"],
               "description": s["seo_desc"], "provider": {"@id": ORG_ID}, "areaServed": {"@type": "State", "name": "Minnesota"},
               "url": f"{SITE}{path}", "audience": {"@type": "Audience", "audienceType": s["audience"]}}]
    body = f"""{page_hero(escape(s["title"]), escape(s["lead"]), crumbs, eyebrow="Services", photo=s["img"], photo_alt="")}

<section class="section" aria-labelledby="overview-title">
  <div class="container split split--wide-text">
    <div data-reveal>
      <p class="eyebrow">Overview</p>
      <h2 id="overview-title">How we help</h2>
      {intro}
      <p><strong>Who it's for:</strong> {escape(s["audience"])}.</p>
      {note}
    </div>
    <div class="media-frame" data-reveal>{picture(s["img"], s["img_alt"], sizes="(min-width: 960px) 42vw, 100vw")}</div>
  </div>
</section>

<section class="section section--ivory" aria-labelledby="offer-title">
  <div class="container">
    <div class="section-head" data-reveal>
      <p class="eyebrow">What we offer</p>
      <h2 id="offer-title">Areas of support</h2>
    </div>
    <ul class="feature-list feature-list--2">{feats}</ul>
  </div>
</section>

{extra}

<section class="section" aria-labelledby="process-title">
  <div class="container split">
    <div data-reveal>
      <p class="eyebrow">Our approach</p>
      <h2 id="process-title">A clear process from start to finish</h2>
      <ul class="check-list">{steps}</ul>
      <a class="link-arrow" href="/approach/">Read about our approach {icon("arrow")}</a>
    </div>
    <aside class="aside-card" data-reveal aria-labelledby="discuss-title">
      <p class="eyebrow">Next step</p>
      <h3 id="discuss-title">Discuss your {escape(s["short"].lower())} needs</h3>
      <p>Tell us about your organization and what you would like to achieve. We will follow up to talk it through.</p>
      <div class="btn-row">
        <a class="btn btn--gold" href="/contact/?service={s["slug"]}#consultation-form">Request a consultation {icon("arrow")}</a>
      </div>
      <p class="mt-2 mb-0">Or call <a href="tel:{PHONE_TEL}">{PHONE_HTML}</a><br>or email <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </aside>
  </div>
</section>

<section class="section section--ivory section--tight" aria-labelledby="related-title">
  <div class="container">
    <h2 id="related-title" class="h3" data-reveal>Explore other services</h2>
    <div class="related">{related}</div>
  </div>
</section>"""
    return page(path, s["seo_title"], s["seo_desc"], body, crumbs, schema)


def approach():
    crumbs = [("Home", "/"), ("Our Approach", "/approach/")]
    pill = "".join(f'<div class="feature" data-reveal><span class="tick">{icon(ic)}</span><div><h3>{t}</h3><p>{d}</p></div></div>' for ic, t, d in PILLARS)
    body = f"""{page_hero("Our Approach", "A collaborative five-step process that turns understanding into meaningful, measurable improvement.", crumbs, eyebrow="How we work")}

<section class="section" aria-labelledby="steps-title">
  <div class="container split split--wide-text split--top">
    <div>
      <div class="section-head" data-reveal>
        <p class="eyebrow">Five steps</p>
        <h2 id="steps-title">From discovery to lasting impact</h2>
        <p class="lead">Every organization is different, so every engagement is tailored. These five steps keep our work focused, transparent and accountable.</p>
      </div>
      {timeline(detailed=True)}
    </div>
    <div class="media-frame" data-reveal>
      {picture("compliance", "Colleagues reviewing results together during a planning meeting", sizes="(min-width: 960px) 40vw, 100vw")}
    </div>
  </div>
</section>

<section class="section section--ivory" aria-labelledby="principles-title">
  <div class="container">
    <div class="section-head section-head--center" data-reveal>
      <p class="eyebrow">Principles</p>
      <h2 id="principles-title">What you can expect from us</h2>
    </div>
    <div class="grid grid--2">{pill}</div>
  </div>
</section>

{cta_band(title="Ready to start with a conversation?")}"""
    return page("/approach/", "Our Approach | Wellspring Consultancy LLC",
                "Our five-step consulting process: discover your needs, assess challenges, develop tailored strategies, support implementation and evaluate impact.",
                body, crumbs)


def certifications():
    crumbs = [("Home", "/"), ("Certifications", "/certifications/")]
    body = f"""{page_hero("Certifications", "These credentials reflect our ongoing commitment to recognized standards and inclusive practices.", crumbs, eyebrow="Credibility")}

<section class="section" aria-labelledby="certs-title">
  <div class="container">
    <div class="section-head" data-reveal>
      <h2 id="certs-title">Our certifications</h2>
      <p class="lead">We proudly display our certifications below. Select a badge to view it larger.</p>
    </div>
    {cert_cards()}
    <p class="notice mt-2">If you need certification details for procurement or contracting, please <a href="/contact/">contact us</a> and we will provide them.</p>
  </div>
</section>

{cta_band()}
{LIGHTBOX}"""
    return page("/certifications/", "Certifications | Wellspring Consultancy LLC, Minnesota",
                "Certifications of Wellspring Consultancy LLC: the Minnesota Certified Targeted Group Business badge and the Minnesota Unified Certification Program (MNUCP).",
                body, crumbs)


def contact():
    crumbs = [("Home", "/"), ("Contact", "/contact/")]
    opts = "".join(f'<option data-slug="{s["slug"]}" value="{escape(s["title"])}">{escape(s["title"])}</option>' for s in SERVICES)
    opts += '<option data-slug="other" value="Other / not sure yet">Other / not sure yet</option>'

    def fld(name, label, typ="text", req=True, auto="", full=False, hint="", extra=""):
        opt = "" if req else ' <span class="opt">(optional)</span>'
        r = ' required aria-required="true"' if req else ""
        a = f' autocomplete="{auto}"' if auto else ""
        h = f'<p class="field-hint" id="f-{name}-hint">{hint}</p>' if hint else ""
        desc = f"f-{name}-error" + (f" f-{name}-hint" if hint else "")
        c = "field field--full" if full else "field"
        return (f'<div class="{c}"><label for="f-{name}">{label}{opt}</label>'
                f'<input id="f-{name}" name="{name}" type="{typ}"{r}{a}{extra} aria-describedby="{desc}">{h}'
                f'<p class="field-error" id="f-{name}-error" aria-live="polite"></p></div>')

    form = f"""<form id="consultation-form" class="form-card" method="post" action="/contact/" novalidate aria-labelledby="form-title">
  <h2 id="form-title" class="h3">Consultation inquiry</h2>
  <p class="small">Fields marked (optional) can be left blank. Everything else is required.</p>
  <noscript><p class="form-status form-status--info">This form needs JavaScript. Please email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{PHONE_TEL}">{PHONE_HTML}</a>.</p></noscript>
  <div class="error-summary form-status form-status--error" tabindex="-1" role="alert" hidden></div>
  <div class="form-grid">
    {fld("name", "Full name", auto="name", extra=' maxlength="80"')}
    {fld("organization", "Organization", req=False, auto="organization", extra=' maxlength="120"')}
    {fld("email", "Email address", typ="email", auto="email", extra=' maxlength="120" inputmode="email"')}
    {fld("phone", "Phone number", typ="tel", req=False, auto="tel", extra=' maxlength="25" inputmode="tel"')}
    {fld("location", "Location", req=False, auto="address-level2", hint="City or region, for example St. Cloud, MN", extra=' maxlength="120"')}
    <div class="field">
      <label for="f-service">Service of interest</label>
      <select id="f-service" name="service" required aria-required="true" aria-describedby="f-service-error">
        <option value="">Choose a service…</option>{opts}
      </select>
      <p class="field-error" id="f-service-error" aria-live="polite"></p>
    </div>
    <div class="field field--full">
      <label for="f-message">Message</label>
      <textarea id="f-message" name="message" required aria-required="true" maxlength="2000" aria-describedby="f-message-hint f-message-error"></textarea>
      <p class="field-hint" id="f-message-hint">Tell us about your organization and what you would like help with.</p>
      <p class="field-error" id="f-message-error" aria-live="polite"></p>
    </div>
    <div class="hp-field" aria-hidden="true">
      <label for="f-website">Leave this field empty</label>
      <input id="f-website" name="website" type="text" tabindex="-1" autocomplete="off">
    </div>
  </div>
  <div class="form-actions">
    <button class="btn" type="submit"><span class="spinner" hidden></span><span class="btn-label">Send inquiry</span></button>
    <p class="form-note">We use your details only to reply. See our <a href="/privacy/">Privacy Policy</a>.</p>
  </div>
  <div class="form-status" role="status" aria-live="polite" hidden></div>
</form>"""
    body = f"""{page_hero("Contact &amp; Consultation", "Whether you are in education, healthcare, a business or a non-profit organization, Wellspring is here to listen, guide and support your goals.", crumbs, eyebrow="Get in touch")}

<section class="section">
  <div class="container contact-layout">
    <div>
      <h2 class="h3">Talk with us</h2>
      <p>Call, email, or send the consultation form. We will review your message and get back to you.</p>
      <ul class="contact-methods">
        <li class="contact-method"><span class="icon-badge">{icon("phone")}</span><div><small>Call us</small><a href="tel:{PHONE_TEL}">{PHONE_HTML}</a></div></li>
        <li class="contact-method"><span class="icon-badge">{icon("mail")}</span><div><small>Email us</small><a href="mailto:{EMAIL}">{EMAIL}</a></div></li>
        <li class="contact-method"><span class="icon-badge">{icon("pin")}</span><div><small>Location</small><span class="value">{LOCATION}</span></div></li>
      </ul>
      <div class="map-frame">
        <div class="map-placeholder">
          <div>
            <span class="icon-badge">{icon("pin")}</span>
            <p>The map is provided by Google and loads only if you choose to view it.</p>
            <button class="btn btn--outline btn--sm" type="button" data-load-map data-src="{escape(MAP_SRC)}">Show map of St. Cloud, MN</button>
          </div>
        </div>
      </div>
    </div>
    {form}
  </div>
</section>"""
    schema = [{"@type": "ContactPage", "url": f"{SITE}/contact/", "name": "Contact Wellspring Consultancy", "about": {"@id": ORG_ID}}]
    return page("/contact/", "Contact & Book a Consultation | Wellspring Consultancy",
                "Contact Wellspring Consultancy LLC in St. Cloud, Minnesota. Call +1 (320) 292-2730, email info@wellspring-consultancy.com, or send a consultation inquiry.",
                body, crumbs, schema)


def legal(path, title, h1, desc, content):
    crumbs = [("Home", "/"), (h1, path)]
    body = f"""{page_hero(escape(h1), f"Last updated: {TODAY.strftime('%B %-d, %Y')}", crumbs)}
<section class="section">
  <div class="container--narrow prose">
{content}
  </div>
</section>"""
    return page(path, title, desc, body, crumbs)


PRIVACY = f"""
<p class="lead">{NAME} ("Wellspring", "we", "us") respects your privacy. This policy explains what information we collect through this website, how we use it, and the choices you have.</p>

<h2>Information we collect</h2>
<h3>Information you give us</h3>
<p>When you send a consultation inquiry, email us or call us, we receive the details you choose to share, such as your name, organization, email address, phone number, location, the service you are interested in, and your message.</p>
<h3>Information collected automatically</h3>
<p>Like most websites, our hosting provider automatically records basic technical information when pages are requested, such as your IP address, browser type and the pages visited. These server logs are used to keep the site secure and working.</p>
<p>This website does <strong>not</strong> use analytics, advertising or social-media tracking scripts, and it does not set cookies. The contact form stores a single timestamp in your browser's session storage to prevent accidental duplicate submissions; it is deleted when you close the tab.</p>

<h2>How we use your information</h2>
<ul>
  <li>To respond to your inquiry and discuss our services.</li>
  <li>To provide services you request from us.</li>
  <li>To keep our website secure and prevent misuse.</li>
  <li>To meet legal and regulatory obligations.</li>
</ul>
<p>We do not sell or rent your personal information.</p>

<h2>Service providers</h2>
<p>We use trusted providers to operate this website and handle messages:</p>
<ul>
  <li><strong>Website hosting:</strong> our hosting provider stores the website and its server logs.</li>
  <li><strong>Form delivery:</strong> when the online consultation form is active, messages are delivered to our email inbox through EmailJS, an email delivery service.</li>
  <li><strong>Maps:</strong> the map on our Contact page is provided by Google Maps and loads only if you select "Show map". Once loaded, Google's own privacy policy applies to that map.</li>
</ul>
<p>Links to our social-media pages take you to websites run by other companies, which have their own privacy policies.</p>

<h2>How long we keep information</h2>
<p>We keep inquiry messages for as long as needed to respond and to maintain records of our business communications, and then delete them when they are no longer needed.</p>

<h2>Your choices</h2>
<p>You can ask us to access, correct or delete personal information you have shared with us by emailing <a href="mailto:{EMAIL}">{EMAIL}</a>. We will respond within a reasonable time.</p>

<h2>Security</h2>
<p>This website is served over a secure (HTTPS) connection. No method of transmission or storage is completely secure, but we take reasonable steps to protect the information you share with us. Please do not send sensitive health or financial information through the contact form.</p>

<h2>Children</h2>
<p>This website is intended for organizations and adults. We do not knowingly collect personal information from children under 13 through this website.</p>

<h2>Changes to this policy</h2>
<p>We may update this policy from time to time. The "Last updated" date above shows when it was last changed.</p>

<h2>Contact us</h2>
<p>{NAME}<br>{LOCATION}<br>Phone: <a href="tel:{PHONE_TEL}">{PHONE_HTML}</a><br>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
"""

TERMS = f"""
<p class="lead">These terms apply to your use of the {NAME} website (wellspring-consultancy.com). By using this website, you agree to them.</p>

<h2>Website content</h2>
<p>The content on this website is provided for general information about Wellspring and our services. It is not professional, legal, medical or regulatory advice, and it does not create a client relationship. Consulting services are provided only under a separate written agreement.</p>

<h2>Accuracy</h2>
<p>We work to keep the information on this website accurate and current, but we do not guarantee that it is complete or free of errors, and we may change it at any time without notice.</p>

<h2>Intellectual property</h2>
<p>Unless stated otherwise, the text, logo, graphics and design of this website belong to {NAME} or are used with permission. You may view and print pages for your own, non-commercial reference. Please do not copy, republish or use our name or logo without our written permission. Certification badges shown on this website belong to their issuing programs.</p>

<h2>Acceptable use</h2>
<p>Please do not misuse this website, including by attempting to disrupt it, gain unauthorized access, or send spam or harmful content through the contact form.</p>

<h2>Links to other websites</h2>
<p>This website links to other websites, such as our social-media pages and Google Maps. We are not responsible for the content or practices of those websites.</p>

<h2>Limitation of liability</h2>
<p>To the fullest extent permitted by law, {NAME} is not liable for any loss or damage arising from your use of this website or reliance on its content. This does not limit any liability that cannot be limited under applicable law.</p>

<h2>Governing law</h2>
<p>These terms are governed by the laws of the State of Minnesota, United States.</p>

<h2>Changes to these terms</h2>
<p>We may update these terms from time to time. The "Last updated" date above shows when they were last changed.</p>

<h2>Contact us</h2>
<p>Questions about these terms? Email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{PHONE_TEL}">{PHONE_HTML}</a>.</p>
"""


def not_found():
    body = f"""<section class="page-hero">
  <div class="container">
    <p class="eyebrow">Error 404</p>
    <h1>We couldn't find that page</h1>
    <p class="lead">The page may have moved. These links will help you find what you need.</p>
    <div class="btn-row mt-2">
      <a class="btn btn--gold" href="/">Go to the homepage {icon("arrow")}</a>
      <a class="btn btn--ghost-light" href="/services/">View our services</a>
      <a class="btn btn--ghost-light" href="/contact/">Contact us</a>
    </div>
  </div>
</section>"""
    return page("/404.html", "Page not found | Wellspring Consultancy LLC", "The page you requested could not be found.", body, noindex=True)


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
def with_base_path(html):
    """Prefix root-relative links ("/about/", "/assets/...") with BASE_PATH when the site lives in a sub-folder."""
    if not BASE_PATH:
        return html
    html = re.sub(r'((?:href|src|data-full|action)=")/(?!/)', rf"\1{BASE_PATH}/", html)
    html = re.sub(r'(srcset="[^"]*")', lambda m: re.sub(r'(^srcset="|, )/(?!/)', rf"\1{BASE_PATH}/", m.group(1)), html)
    return html


def write(path, html):
    out = SITE_DIR / (path.strip("/") + "/index.html" if path.endswith("/") and path != "/" else path.lstrip("/") or "index.html")
    if path == "/":
        out = SITE_DIR / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    html = "\n".join(line.rstrip() for line in html.splitlines()) + "\n"
    html = with_base_path(html)
    out.write_text(html, encoding="utf-8")
    return out


def main():
    pages = {
        "/": home(),
        "/about/": about(),
        "/services/": services_index(),
        "/approach/": approach(),
        "/certifications/": certifications(),
        "/contact/": contact(),
        "/privacy/": legal("/privacy/", "Privacy Policy | Wellspring Consultancy LLC", "Privacy Policy",
                           "How Wellspring Consultancy LLC collects, uses and protects information shared through this website.", PRIVACY),
        "/terms/": legal("/terms/", "Terms & Conditions | Wellspring Consultancy LLC", "Terms & Conditions",
                         "The terms that apply to your use of the Wellspring Consultancy LLC website.", TERMS),
        "/404.html": not_found(),
    }
    for s in SERVICES:
        pages[f"/services/{s['slug']}/"] = service_page(s)
    for p, html in pages.items():
        write(p, html)

    # sitemap.xml
    priority = {"/": "1.0", "/services/": "0.9", "/contact/": "0.8"}
    urls = [p for p in pages if p != "/404.html"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in urls:
        pr = priority.get(p, "0.5" if p in ("/privacy/", "/terms/") else "0.7")
        sm.append(f"  <url><loc>{SITE}{p}</loc><lastmod>{TODAY.isoformat()}</lastmod><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    (SITE_DIR / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (SITE_DIR / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    (SITE_DIR / "site.webmanifest").write_text(json.dumps({
        "name": NAME, "short_name": "Wellspring", "start_url": f"{BASE_PATH}/", "display": "browser",
        "background_color": "#ffffff", "theme_color": "#0c1a36",
        "icons": [{"src": f"{BASE_PATH}/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": f"{BASE_PATH}/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}],
    }, indent=2) + "\n", encoding="utf-8")
    # Keep the CSP hash in .htaccess in step with the inline script.
    ht = SITE_DIR / ".htaccess"
    if ht.exists():
        import re
        txt = ht.read_text(encoding="utf-8")
        txt = re.sub(r"'sha256-[A-Za-z0-9+/=]+'", f"'{JS_FLAG_HASH}'", txt)
        ht.write_text(txt, encoding="utf-8")
    print(f"Built {len(pages)} pages; inline script hash {JS_FLAG_HASH}")


if __name__ == "__main__":
    main()
