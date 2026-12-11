#!/usr/bin/env python3
"""Site customizations applied on top of the packaged generator.

Usage:
  python patches/patch_site.py prebuild  <generator_dir>   # header, homepage search, contact page, styles
  python patches/patch_site.py postbuild <site_dir>        # trims repetitive external links
"""
import os, re, sys

CONTACT_EMAIL = "accuraterakesh159@gmail.com"

# The only external websites the site may link to: Best Buy's official booking
# and store pages, and the FTC's consumer protection pages.
ALLOWED_HOSTS = ("www.bestbuy.com", "bestbuy.com", "stores.bestbuy.com",
                 "consumer.ftc.gov", "reportfraud.ftc.gov")

# ---------------------------------------------------------------- header
HEADER_OLD = '''<nav class="nav" id="site-nav" aria-label="Main"><ul>{nav_items}</ul></nav>
{official_button("Official Appointment Booking", "btn btn-primary header-cta")}
</div>
<div class="disclosure-bar"><div class="wrap">{icon("info", "")[:0]}<strong>Independent guide:</strong> not affiliated with Best Buy or Geek Squad. Official appointments are booked only on <a href="{BOOK}" target="_blank" rel="noopener">BestBuy.com</a>.</div></div>
</header>'''

HEADER_NEW = '''<nav class="nav" id="site-nav" aria-label="Main"><ul>{nav_items}</ul></nav>
<div class="header-actions">
<a class="btn btn-contact" href="/contact/">{icon("mail")}<span>Contact Us</span></a>
<a class="btn btn-primary btn-book" href="{BOOK}" target="_blank" rel="noopener">{icon("calendar")}<span class="lbl-long">Official Appointment Booking</span><span class="lbl-short">Official Booking</span><span class="sr-only"> (opens BestBuy.com in a new tab)</span></a>
</div>
</div>
</header>
<div class="disclosure-bar"><div class="wrap"><strong>Independent guide:</strong> not affiliated with Best Buy or Geek Squad. Official appointments are booked only through Best Buy, using the Official Appointment Booking button. Questions about this site? <a href="/contact/">Contact us</a>.</div></div>'''

OFFICIAL_BOX_OLD = '''    return (f'<div class="box official-box"><h2>Book with Best Buy</h2>'
            f'<p>Official Geek Squad appointments are booked only through Best Buy: on BestBuy.com, the Best Buy app or in a store.</p>'
            f'{official_button("Official Appointment Booking", "btn btn-primary")}'
            f'<p class="disclosure-inline">{DISCLOSURE_SHORT}</p></div>')'''

OFFICIAL_BOX_NEW = '''    return (f'<div class="box official-box"><h2>Booking an appointment?</h2>'
            f'<p>Official Geek Squad appointments are booked only through Best Buy: on BestBuy.com, the Best Buy app or in a store. '
            f'Use the <strong>Official Appointment Booking</strong> button at the top of this page.</p>'
            f'<p class="disclosure-inline">{DISCLOSURE_SHORT}</p>'
            f'<p class="box-link"><a href="/contact/">Questions about this website? Contact us</a></p></div>')'''

# ---------------------------------------------------------------- homepage hero
HERO_OLD_START = '<div class="hero-actions">{official_button()}'
HERO_OLD_END = '<button class="btn btn-primary" type="submit">{icon("search")}Search</button></form></div>'

HERO_NEW = '''<div class="hero-search" role="search">
<label for="loc-q">Find your local appointment guide</label>
<form class="loc-form" action="/zip-code-search/" method="get" data-loc-search autocomplete="off">
<input id="loc-q" name="q" type="search" placeholder="Enter a city, state or ZIP code" aria-describedby="loc-help" aria-controls="loc-suggest" aria-autocomplete="list" required>
<button class="btn btn-primary" type="submit">{icon("search")}Search</button>
</form>
<ul class="loc-suggest" id="loc-suggest" role="listbox" hidden></ul>
<p class="loc-help" id="loc-help">Try <a href="/cities/texas/houston/">Houston</a>, <a href="/states/california/">California</a>, <a href="/cities/illinois/chicago/">Chicago</a> or <a href="/zip-code-search/?zip=10001">10001</a></p>
</div>
<div class="hero-actions"><a class="btn btn-ghost" href="/appointment-guide/how-to-schedule-a-geek-squad-appointment/">{icon("calendar")}How to book</a><a class="btn btn-ghost" href="/appointment-guide/">{icon("check")}All appointment guides</a><a class="btn btn-ghost" href="/states/">{icon("map")}Browse states</a></div>
<p class="hero-note">Independent guide, not affiliated with Best Buy or Geek Squad. To book, use the Official Appointment Booking button at the top of the page.</p>'''

FOOTER_BTN_OLD = '''{official_button("Official Appointment Booking", "btn btn-primary")}</div>
<div><h2>Guides</h2>'''
FOOTER_BTN_NEW = '''<a class="btn btn-contact btn-footer" href="/contact/">{icon("mail")}Contact Us</a></div>
<div><h2>Guides</h2>'''

FOOTER_DISC_OLD = 'available only through <a href="{BOOK}" target="_blank" rel="noopener">BestBuy.com</a>, the Best Buy app'
FOOTER_DISC_NEW = 'available only through BestBuy.com, the Best Buy app'

MAIL_ICON = '''    "mail": '<rect x="3" y="5" width="18" height="14" rx="2.2"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>',
'''

# ---------------------------------------------------------------- contact page
CONTACT_FUNC = r'''

def build_contact():
    email = CONTACT_EMAIL
    body = f"""<div class="wrap contact-wrap">
<div class="contact-grid">
<section class="contact-card contact-main" aria-labelledby="c-email">
<span class="icon">{icon("mail")}</span>
<h2 id="c-email">Email us</h2>
<p>For general inquiries, feedback and corrections about this website.</p>
<p class="contact-email"><a href="mailto:{email}">{email}</a></p>
<p><a class="btn btn-primary" href="mailto:{email}?subject=Website%20inquiry">{icon("mail")}Send an email</a></p>
<p class="disclosure-inline">We read every message. Replies can take a few days.</p>
</section>
<section class="contact-card contact-booking" aria-labelledby="c-book">
<span class="icon">{icon("calendar")}</span>
<h2 id="c-book">Need a Geek Squad appointment?</h2>
<p>Official Geek Squad appointments must be booked through Best Buy. We are an independent website and <strong>can't book, change or cancel appointments</strong>, check repair status, or answer billing or protection plan questions.</p>
<p>{official_button("Book on BestBuy.com", "btn btn-ghost")}</p>
</section>
</div>

<h2>What you can contact us about</h2>
<div class="cards-inline">
<div class="mini-card"><h3>Corrections</h3><p>A guide, link or local detail that is out of date or wrong. Include the page address.</p></div>
<div class="mini-card"><h3>Feedback</h3><p>Topics, cities or questions you'd like the guides to cover.</p></div>
<div class="mini-card"><h3>Website problems</h3><p>A page that doesn't load or display properly on your device.</p></div>
<div class="mini-card"><h3>Business inquiries</h3><p>Media, partnership or other questions about this website.</p></div>
</div>

<div class="callout warn"><p><strong>Never send us passwords, payment details or appointment credentials.</strong> We don't collect account passwords, card or bank details, order numbers or Best Buy account information, and we will never ask for remote access to your computer or for any payment. If anyone claiming to be from this website, Geek Squad or Best Buy asks for these, it's a scam. <a href="/appointment-guide/avoid-geek-squad-appointment-scams/">Learn how to spot appointment scams</a>.</p></div>

<h2>Helpful guides</h2>
<div class="grid grid-3">
{card("/appointment-guide/how-to-schedule-a-geek-squad-appointment/", "How to schedule", "Step-by-step help using Best Buy's official scheduler.", "calendar")}
{card("/appointment-guide/reschedule-geek-squad-appointment/", "Reschedule or cancel", "Change or cancel an appointment through official channels.", "refresh")}
{card("/zip-code-search/", "Find your local guide", "Search any U.S. ZIP code for state and city guides.", "search")}
</div>
</div>
"""
    crumbs = [("Home", ""), ("Contact Us", "contact/")]
    hero = crumbs_html(crumbs) + page_hero("Contact Us", "General inquiries, feedback and corrections about Tech Appointment Guide. Official Geek Squad appointments are booked only through Best Buy.", meta=False)
    page("contact/", title="Contact Us | Tech Appointment Guide: Feedback & Corrections",
         desc="Contact Tech Appointment Guide with corrections, suggestions or business inquiries. We are independent and can't book or change Geek Squad appointments.",
         keywords="contact tech appointment guide, tech appointment guide email, report a correction, independent geek squad appointment guide contact",
         body=body, hero=hero, sidebar=False,
         schemas=[breadcrumb_ld(crumbs), {"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact Us", "url": abs_url("contact/"),
                  "mainEntity": {"@id": f"{BASE}/#org"}}],
         active="contact/", ptype="legal", priority=0.4)
'''

# ---------------------------------------------------------------- styles
EXTRA_CSS = r'''
/* ===== Patch: header, homepage, contact (v2) ===== */
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.site-header{box-shadow:0 1px 0 var(--line)}
.header-inner{gap:14px;min-height:64px}
.nav a{padding:8px 8px;font-size:.92rem}
.header-actions{display:flex;gap:8px;align-items:center;flex-shrink:0}
.header-actions .btn{padding:9px 14px;font-size:.9rem}
.btn-contact{background:#fff;color:var(--brand-ink);border:1.5px solid var(--brand)}
.btn-contact:hover{background:var(--brand-soft);color:var(--brand-ink)}
.lbl-short{display:none}
.disclosure-bar{font-size:.84rem}
.disclosure-bar .wrap{padding-top:6px;padding-bottom:6px}
.box-link{margin:.6em 0 0;font-size:.92rem;font-weight:600}
.btn-footer{margin-top:6px}
.sidebar .box-stack{top:84px!important}
@media (max-width:1300px){
  .header-inner{flex-wrap:wrap;row-gap:0;padding-bottom:10px}
  .menu-toggle{display:block;margin-left:auto;order:2}
  .logo{order:1}
  .header-actions{order:3;width:100%;display:grid;grid-template-columns:1fr 1.3fr;gap:8px}
  .header-actions .btn{justify-content:center;padding:9px 10px}
  .nav{order:4;position:static;width:100%;border:0;display:none}
  .nav.open{display:block}
  .nav ul{flex-direction:column;padding:6px 0 4px}
  .nav a{padding:11px 10px;font-size:1rem}
}
@media (max-width:520px){
  .lbl-long{display:none}.lbl-short{display:inline}
  .logo small{display:none}
  .header-inner{min-height:56px}
}
@media (min-width:1301px){.nav li:first-child{display:none}.nav a{padding:8px 6px}}
@media (min-width:1301px) and (max-width:1440px){.btn-book .lbl-long{display:none}.btn-book .lbl-short{display:inline}}
/* Homepage */
.hero-grid>*{min-width:0}
.hero-grid{padding-top:34px;padding-bottom:32px;gap:32px;grid-template-columns:1.25fr .75fr}
.hero h1{font-size:clamp(1.8rem,3.6vw,2.55rem);margin:.35em 0 .3em}
.hero p.lead{font-size:1.06rem;margin:.2em 0 0}
.hero-search{max-width:640px;margin-top:20px;padding:18px 18px 12px;border:1.5px solid #c7d7fe;position:relative}
.hero-search label{display:block;font-weight:700;font-size:1rem;margin-bottom:8px;color:var(--ink)}
.loc-form{display:flex;gap:8px}
.loc-form input{flex:1;min-width:0;font-size:1.05rem;padding:12px 14px;border:1px solid #cfd6e4;border-radius:11px}
.loc-form input:focus{outline:3px solid #c7d7fe;border-color:var(--brand)}
.loc-help{font-size:.86rem;color:var(--muted);margin:8px 0 0}
.loc-suggest{list-style:none;margin:6px 0 0;padding:6px;border:1px solid var(--line);border-radius:12px;background:#fff;box-shadow:var(--shadow);max-height:320px;overflow:auto}
.loc-suggest li{margin:0}
.loc-suggest a{display:flex;justify-content:space-between;gap:12px;padding:9px 10px;border-radius:8px;text-decoration:none;color:var(--ink)}
.loc-suggest a:hover,.loc-suggest a[aria-selected="true"]{background:var(--brand-soft)}
.loc-suggest .t{font-size:.8rem;color:var(--muted)}
.hero-actions{margin:16px 0 8px;gap:8px}
.hero-actions .btn{padding:9px 14px;font-size:.9rem}
.hero-note{font-size:.82rem;margin:0}
.hero-art img{max-height:300px;width:auto;margin:0 auto;display:block}
.section{padding:40px 0}
.section-head{margin-bottom:18px}
.card{padding:18px}
@media (max-width:860px){.hero-grid{grid-template-columns:1fr;padding-top:20px;padding-bottom:24px}.hero-art{display:none}.loc-form .btn{padding:11px 12px}}
/* Contact page */
.contact-wrap{padding-top:18px;padding-bottom:56px;max-width:1000px}
.contact-grid{display:grid;grid-template-columns:1.1fr .9fr;gap:18px;margin:8px 0 10px}
.contact-card{border:1px solid var(--line);border-radius:var(--radius);padding:22px;background:#fff;box-shadow:var(--shadow)}
.contact-card h2{margin:.5em 0 .3em;font-size:1.25rem}
.contact-card .icon{width:44px;height:44px;border-radius:12px;background:var(--brand-soft);display:grid;place-items:center}
.contact-card .icon svg{width:24px;height:24px;color:var(--brand)}
.contact-main{border:1.5px solid #c7d7fe}
.contact-email{font-size:1.15rem;font-weight:700;word-break:break-all}
.contact-booking{background:var(--soft)}
@media (max-width:760px){.contact-grid{grid-template-columns:1fr}}
'''

# ---------------------------------------------------------------- city/state search script
EXTRA_JS = r'''
/* Patch: city, state and ZIP search with suggestions */
(function () {
  "use strict";
  var form = document.querySelector("[data-loc-search]");
  if (!form) return;
  var root = document.documentElement.getAttribute("data-root") || "./";
  var input = form.querySelector("input");
  var list = document.getElementById("loc-suggest");
  var data = null, items = [], active = -1;
  function load() {
    if (!data) {
      data = fetch(root + "data/cities.json").then(function (r) { return r.json(); }).then(function (cities) {
        var states = {}, out = [];
        cities.forEach(function (c) {
          out.push({label: c.name + ", " + c.abbr, type: "City guide", href: root + "cities/" + c.state_slug + "/" + c.slug + "/", key: (c.name + " " + c.abbr + " " + c.state).toLowerCase(), name: c.name.toLowerCase()});
          if (!states[c.state_slug]) { states[c.state_slug] = 1; out.push({label: c.state, type: "State guide", href: root + "states/" + c.state_slug + "/", key: (c.state + " " + c.abbr).toLowerCase(), name: c.state.toLowerCase()}); }
        });
        return out;
      });
    }
    return data;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  function render() {
    if (!items.length) { list.hidden = true; list.innerHTML = ""; return; }
    list.innerHTML = items.map(function (it, i) {
      return '<li role="option"><a href="' + it.href + '"' + (i === active ? ' aria-selected="true"' : "") + '>' + esc(it.label) + '<span class="t">' + it.type + "</span></a></li>";
    }).join("");
    list.hidden = false;
  }
  input.addEventListener("input", function () {
    var q = input.value.trim().toLowerCase();
    active = -1;
    if (!q || /^\d+$/.test(q)) {
      items = /^\d{1,5}$/.test(q) ? [{label: "Look up ZIP code " + q, type: "ZIP search", href: root + "zip-code-search/?zip=" + q}] : [];
      render(); return;
    }
    load().then(function (all) {
      var starts = [], contains = [];
      all.forEach(function (it) {
        if (it.name.indexOf(q) === 0 || it.key.indexOf(q) === 0) starts.push(it);
        else if (it.key.indexOf(q) !== -1) contains.push(it);
      });
      items = starts.concat(contains).slice(0, 8);
      if (!items.length) items = [{label: "No match: browse all cities", type: "Cities", href: root + "cities/"}];
      render();
    });
  });
  input.addEventListener("keydown", function (e) {
    if (list.hidden) return;
    if (e.key === "ArrowDown") { active = Math.min(active + 1, items.length - 1); render(); e.preventDefault(); }
    else if (e.key === "ArrowUp") { active = Math.max(active - 1, 0); render(); e.preventDefault(); }
    else if (e.key === "Escape") { list.hidden = true; }
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var q = input.value.trim();
    if (/^\d{5}$/.test(q)) { location.href = root + "zip-code-search/?zip=" + q; return; }
    if (items.length) { location.href = items[active >= 0 ? active : 0].href; return; }
    load().then(function (all) {
      var ql = q.toLowerCase();
      var hit = all.filter(function (it) { return it.key.indexOf(ql) !== -1; })[0];
      location.href = hit ? hit.href : root + "cities/";
    });
  });
  document.addEventListener("click", function (e) { if (!form.parentNode.contains(e.target)) list.hidden = true; });
})();
'''


def sub_once(text, old, new, label):
    if old not in text:
        sys.exit(f"patch failed: could not find {label}")
    return text.replace(old, new, 1)


def prebuild(gen):
    p = os.path.join(gen, "build.py")
    s = open(p, encoding="utf-8").read()
    if "def build_contact" in s:
        print("already patched"); return
    # Header: Contact Us + Official Appointment Booking buttons, disclosure below the sticky header
    s = sub_once(s, HEADER_OLD, HEADER_NEW, "header")
    s = sub_once(s, "    nav_items += f'<li class=\"mobile-cta\">{official_button()}</li>'\n", "", "mobile nav button")
    # Sidebar box: explain where to book instead of repeating the external button
    s = sub_once(s, OFFICIAL_BOX_OLD, OFFICIAL_BOX_NEW, "sidebar box")
    # Homepage hero: city/state/ZIP search
    i, j = s.find(HERO_OLD_START), s.find(HERO_OLD_END)
    if i < 0 or j < 0:
        sys.exit("patch failed: homepage hero")
    s = s[:i] + HERO_NEW + s[j + len(HERO_OLD_END):]
    # Footer: Contact Us button, plain-text disclosure
    s = sub_once(s, FOOTER_BTN_OLD, FOOTER_BTN_NEW, "footer button")
    s = sub_once(s, FOOTER_DISC_OLD, FOOTER_DISC_NEW, "footer disclosure")
    s = sub_once(s, '<li><a href="/about/#corrections">Contact &amp; corrections</a></li>',
                 '<li><a href="/contact/">Contact Us</a></li>', "footer contact link")
    # About and privacy pages point to the contact page
    s = re.sub(r'<p>Spotted something out of date or incorrect\? Please <a href="\{REPO\}/issues"[^>]*>open an issue on our GitHub repository</a>\.',
               '<p>Spotted something out of date or incorrect? Please <a href="/contact/">contact us</a>.', s, count=1)
    s = s.replace('Questions? <a href="/about/#corrections">Contact us through GitHub</a>.', 'Questions? <a href="/contact/">Contact us</a>.')
    s = s.replace('<li><a href="/zip-code-search/">ZIP Code Search</a></li><li><a href="/about/">About Us</a></li>',
                  '<li><a href="/zip-code-search/">ZIP Code Search</a></li><li><a href="/about/">About Us</a></li><li><a href="/contact/">Contact Us</a></li>')
    # Contact page
    s = sub_once(s, 'SITE_NAME = "Tech Appointment Guide"', f'SITE_NAME = "Tech Appointment Guide"\nCONTACT_EMAIL = "{CONTACT_EMAIL}"', "site name")
    s = sub_once(s, '\nif __name__ == "__main__":', CONTACT_FUNC + '\n\nif __name__ == "__main__":', "main block")
    s = sub_once(s, "build_legal(); build_sitemap_html()", "build_legal(); build_contact(); build_sitemap_html()", "build calls")
    open(p, "w", encoding="utf-8").write(s)

    ip = os.path.join(gen, "icons.py")
    ic = open(ip, encoding="utf-8").read()
    ic = sub_once(ic, '    "info":', MAIL_ICON + '    "info":', "icons")
    open(ip, "w", encoding="utf-8").write(ic)

    c = os.path.join(gen, "assets", "css", "style.css")
    css = open(c, encoding="utf-8").read()
    css = css.replace("@media (max-width:1240px){", "@media (max-width:1300px){").replace("@media (min-width:1241px)", "@media (min-width:1301px)")
    css = css.replace("@media (max-width:1380px) and (min-width:1241px)", "@media (max-width:1440px) and (min-width:1301px)")
    open(c, "w", encoding="utf-8").write(css + EXTRA_CSS)

    js = os.path.join(gen, "assets", "js", "main.js")
    open(js, "a", encoding="utf-8").write(EXTRA_JS)
    print("prebuild patch applied")


ANCHOR = re.compile(r'<a\s+([^>]*?)href="(https?://[^"]+)"([^>]*)>(.*?)</a>', re.S)


def postbuild(site):
    """Header: keep the booking button. Main content: keep only the first link to
    each external page (the one that completes the task) and only to approved
    hosts. Footer: no external links."""
    stats = {"kept": 0, "removed": 0}

    def host_ok(url):
        host = url.split("/")[2].lower()
        return host in ALLOWED_HOSTS or host.endswith(".github.io")

    for dp, _, fs in os.walk(site):
        for fn in fs:
            if not fn.endswith(".html"):
                continue
            fp = os.path.join(dp, fn)
            doc = open(fp, encoding="utf-8").read()
            a, b = doc.find("<main"), doc.find("</main>")
            if a < 0 or b < 0:
                continue
            head, main, foot = doc[:a], doc[a:b], doc[b:]
            seen = set()

            def in_main(m):
                url = m.group(2)
                if url.endswith(".github.io/") or ".github.io/" in url:
                    return m.group(0)
                key = url.split("#")[0]
                if host_ok(url) and key not in seen:
                    seen.add(key); stats["kept"] += 1
                    return m.group(0)
                stats["removed"] += 1
                return m.group(4)

            def in_foot(m):
                if ".github.io" in m.group(2):
                    return m.group(0)
                stats["removed"] += 1
                return m.group(4)

            new = head + ANCHOR.sub(in_main, main) + ANCHOR.sub(in_foot, foot)
            if new != doc:
                open(fp, "w", encoding="utf-8").write(new)
    print(f"postbuild: kept {stats['kept']} task links in page content, removed {stats['removed']} repeated or unnecessary external links")


if __name__ == "__main__":
    {"prebuild": prebuild, "postbuild": postbuild}[sys.argv[1]](sys.argv[2])
