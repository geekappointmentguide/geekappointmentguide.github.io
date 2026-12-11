#!/usr/bin/env python3
"""Site customizations applied on top of the packaged generator.

Usage:
  python patches/patch_site.py prebuild  <generator_dir>   # adds Contact Us page + menu/footer links
  python patches/patch_site.py postbuild <site_dir>        # keeps only approved external links
"""
import os, re, sys

CONTACT_EMAIL = "accuraterakesh159@gmail.com"

# The only external websites the site links to: Best Buy's official booking and
# store pages, and the FTC's consumer protection pages.
ALLOWED_HOSTS = ("www.bestbuy.com", "bestbuy.com", "stores.bestbuy.com",
                 "consumer.ftc.gov", "reportfraud.ftc.gov")

CONTACT_FUNC = r'''

def build_contact():
    email = CONTACT_EMAIL
    body = f"""
<div class="callout warn"><p><strong>We are not Geek Squad or Best Buy.</strong> We can't book, change or cancel appointments, check repair status, answer billing or protection plan questions, or provide tech support. For any of those, use Best Buy directly.</p>
<p>{official_button("Official Appointment Booking", "btn btn-primary")}</p></div>

<h2>How to reach us</h2>
<p>Email: <a href="mailto:{email}">{email}</a></p>
<p>We read every message. Replies can take a few days.</p>

<h2>What you can contact us about</h2>
<ul>
<li><strong>Corrections:</strong> a guide, link or local detail that is out of date or wrong</li>
<li><strong>Suggestions:</strong> topics, cities or questions you'd like the guides to cover</li>
<li><strong>Website problems:</strong> a page that doesn't load or display properly</li>
<li><strong>Business and media inquiries</strong> about this website</li>
</ul>
<p>When reporting a correction, include the page address and what should change.</p>

<h2>Please don't send personal or account information</h2>
<p>Never email us passwords, payment details, order numbers or account information. We will never ask for them, never ask for remote access to your computer, and never ask for payment. If anyone claiming to be from this website, Geek Squad or Best Buy asks for these, it's a scam. See <a href="/appointment-guide/avoid-geek-squad-appointment-scams/">how to avoid appointment scams</a>.</p>

<h2>Looking for appointment help?</h2>
<ul>
<li><a href="/appointment-guide/how-to-schedule-a-geek-squad-appointment/">How to schedule a Geek Squad appointment</a></li>
<li><a href="/appointment-guide/reschedule-geek-squad-appointment/">How to reschedule</a> and <a href="/appointment-guide/cancel-geek-squad-appointment/">how to cancel</a></li>
<li><a href="/zip-code-search/">Find your local guide by ZIP code</a></li>
</ul>
"""
    crumbs = [("Home", ""), ("Contact Us", "contact/")]
    hero = crumbs_html(crumbs) + page_hero("Contact Us", "Questions about this website, corrections or business inquiries. We can't help with individual Geek Squad appointments.", meta=False)
    page("contact/", title="Contact Us | Tech Appointment Guide: Feedback & Corrections",
         desc="Contact Tech Appointment Guide with corrections, suggestions or business inquiries. We are independent and can't book or change Geek Squad appointments.",
         keywords="contact tech appointment guide, tech appointment guide email, report a correction, independent geek squad appointment guide contact",
         body=body, hero=hero,
         schemas=[breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact Us", "url": abs_url("contact/"),
                  "mainEntity": {"@id": f"{BASE}/#org"}}],
         active="contact/", ptype="legal", priority=0.4)
'''


def sub_once(text, old, new, label):
    if old not in text:
        sys.exit(f"patch failed: could not find {label}")
    return text.replace(old, new, 1)


def prebuild(gen):
    p = os.path.join(gen, "build.py")
    s = open(p, encoding="utf-8").read()
    if "def build_contact" in s:
        return
    s = sub_once(s, '("About Us", "about/")]', '("About Us", "about/"), ("Contact Us", "contact/")]', "navigation")
    s = sub_once(s, '<li><a href="/about/#corrections">Contact &amp; corrections</a></li>',
                 '<li><a href="/contact/">Contact Us</a></li>', "footer contact link")
    s = re.sub(r'<p>Spotted something out of date or incorrect\? Please <a href="\{REPO\}/issues"[^>]*>open an issue on our GitHub repository</a>\.',
               '<p>Spotted something out of date or incorrect? Please <a href="/contact/">contact us</a>.', s, count=1)
    s = s.replace('Questions? <a href="/about/#corrections">Contact us through GitHub</a>.', 'Questions? <a href="/contact/">Contact us</a>.')
    s = sub_once(s, 'SITE_NAME = "Tech Appointment Guide"', f'SITE_NAME = "Tech Appointment Guide"\nCONTACT_EMAIL = "{CONTACT_EMAIL}"', "site name")
    s = sub_once(s, '\nif __name__ == "__main__":', CONTACT_FUNC + '\n\nif __name__ == "__main__":', "main block")
    s = sub_once(s, "build_legal(); build_sitemap_html()", "build_legal(); build_contact(); build_sitemap_html()", "build calls")
    s = s.replace('<li><a href="/about/">About Us</a></li></ul>\n<h2>Appointment guides</h2>',
                  '<li><a href="/about/">About Us</a></li><li><a href="/contact/">Contact Us</a></li></ul>\n<h2>Appointment guides</h2>')
    s = s.replace('<li><a href="/zip-code-search/">ZIP Code Search</a></li><li><a href="/about/">About Us</a></li>',
                  '<li><a href="/zip-code-search/">ZIP Code Search</a></li><li><a href="/about/">About Us</a></li><li><a href="/contact/">Contact Us</a></li>')
    open(p, "w", encoding="utf-8").write(s)
    # Tighter menu spacing so eight menu items fit on one line
    c = os.path.join(gen, "assets", "css", "style.css")
    css = open(c, encoding="utf-8").read()
    css = css.replace(".nav a{display:block;white-space:nowrap;padding:8px 9px;", ".nav a{display:block;white-space:nowrap;padding:8px 7px;")
    css = css.replace("@media (max-width:1240px){", "@media (max-width:1300px){").replace("@media (min-width:1241px)", "@media (min-width:1301px)")
    css = css.replace("@media (max-width:1380px) and (min-width:1241px)", "@media (max-width:1440px) and (min-width:1301px)")
    open(c, "w", encoding="utf-8").write(css)
    print("prebuild patch applied")


ANCHOR = re.compile(r'<a\s+([^>]*?)href="(https?://[^"]+)"([^>]*)>(.*?)</a>', re.S)


def postbuild(site):
    removed = 0
    for dp, _, fs in os.walk(site):
        for fn in fs:
            if not fn.endswith(".html"):
                continue
            fp = os.path.join(dp, fn)
            s = open(fp, encoding="utf-8").read()

            def keep_or_strip(m):
                nonlocal removed
                host = m.group(2).split("/")[2].lower()
                if host in ALLOWED_HOSTS or host.endswith(".github.io"):
                    return m.group(0)
                removed += 1
                return m.group(4)
            new = ANCHOR.sub(keep_or_strip, s)
            if new != s:
                open(fp, "w", encoding="utf-8").write(new)
    print(f"postbuild: removed {removed} external links")


if __name__ == "__main__":
    {"prebuild": prebuild, "postbuild": postbuild}[sys.argv[1]](sys.argv[2])
