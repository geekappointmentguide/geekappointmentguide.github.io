#!/usr/bin/env python3
"""Help assistant for static sites: builds a knowledge file from the generated
pages and adds a small chat widget to every page. No server or API key needed.

Usage:  python patches/chatbot.py <site_dir>
"""
import html, json, os, re, sys

# ---------------------------------------------------------------- settings
CONFIG = {
    "siteName": "Tech Appointment Guide",
    "botName": "Guide Assistant",
    "contactEmail": "accuraterakesh159@gmail.com",
    "contactPage": "contact/",
    "bookingUrl": "https://www.bestbuy.com/services/triage/home",
    "bookingLabel": "Official Appointment Booking (BestBuy.com)",
}

CHAT_CSS = r'''
.gab-launch{position:fixed;right:18px;bottom:18px;z-index:60;display:flex;align-items:center;gap:8px;background:#1d4ed8;color:#fff;border:0;border-radius:999px;padding:12px 18px;font:600 15px/1.2 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;box-shadow:0 6px 20px rgba(29,78,216,.35);cursor:pointer}
.gab-launch:hover{background:#1e3a8a}
.gab-launch svg{width:20px;height:20px}
.gab-panel{position:fixed;right:18px;bottom:18px;z-index:61;width:380px;max-width:calc(100vw - 24px);height:560px;max-height:calc(100vh - 96px);background:#fff;border:1px solid #e4e7ec;border-radius:16px;box-shadow:0 12px 40px rgba(16,24,40,.22);display:flex;flex-direction:column;overflow:hidden;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:#14213d}
.gab-panel[hidden],.gab-launch[hidden]{display:none}
.gab-head{background:#1d4ed8;color:#fff;padding:12px 14px;display:flex;align-items:flex-start;gap:10px}
.gab-head strong{display:block;font-size:15px}
.gab-head small{display:block;opacity:.9;font-size:12px;line-height:1.35}
.gab-close{margin-left:auto;background:transparent;border:0;color:#fff;font-size:22px;line-height:1;cursor:pointer;padding:0 4px}
.gab-log{flex:1;overflow-y:auto;padding:14px;background:#f6f8fb}
.gab-msg{max-width:88%;margin:0 0 10px;padding:9px 12px;border-radius:14px;word-wrap:break-word}
.gab-msg p{margin:0 0 6px;color:inherit}.gab-msg p:last-child{margin:0}
.gab-bot{background:#fff;border:1px solid #e4e7ec;border-bottom-left-radius:4px}
.gab-user{background:#1d4ed8;color:#fff;margin-left:auto;border-bottom-right-radius:4px}
.gab-links{list-style:none;margin:6px 0 0;padding:0}
.gab-links li{margin:4px 0}
.gab-links a{color:#1d4ed8;font-weight:600;text-decoration:none}
.gab-links a:hover{text-decoration:underline}
.gab-book{display:inline-block;margin-top:6px;background:#1d4ed8;color:#fff!important;padding:7px 12px;border-radius:9px;text-decoration:none;font-weight:600}
.gab-chips{display:flex;flex-wrap:wrap;gap:6px;padding:8px 12px 0;background:#fff;border-top:1px solid #e4e7ec}
.gab-chip{border:1px solid #c7d7fe;background:#eef3ff;color:#1e3a8a;border-radius:999px;padding:5px 10px;font-size:13px;cursor:pointer}
.gab-form{display:flex;gap:8px;padding:10px 12px 12px;background:#fff}
.gab-form input{flex:1;min-width:0;border:1px solid #cfd6e4;border-radius:10px;padding:10px 12px;font-size:15px}
.gab-form input:focus{outline:3px solid #c7d7fe;border-color:#1d4ed8}
.gab-form button{background:#1d4ed8;color:#fff;border:0;border-radius:10px;padding:0 14px;font-weight:600;cursor:pointer}
.gab-note{font-size:11px;color:#667085;padding:0 12px 10px;background:#fff;margin:0}
@media (max-width:520px){.gab-panel{right:0;bottom:0;width:100vw;max-width:100vw;height:100%;max-height:100%;border-radius:0}.gab-launch{right:12px;bottom:12px;padding:11px 15px}}
@media print{.gab-launch,.gab-panel{display:none!important}}
'''

CHAT_JS = r'''
(function () {
  "use strict";
  var CFG = window.GAB_CONFIG || {};
  var root = document.documentElement.getAttribute("data-root") || "./";
  var kb = null, kbPromise = null, opened = false;

  var STOP = "a an the is are was were be to of in on at for and or my me i you your it this that how what when where can do does with from please about any get geek squad best buy appointment appointments".split(" ");
  var stop = {}; STOP.forEach(function (w) { stop[w] = 1; });

  function words(s) {
    return (s || "").toLowerCase().replace(/wi-?fi/g, "wifi").replace(/[^a-z0-9\s]/g, " ").split(/\s+/).filter(function (w) { return w && !stop[w]; })
      .map(function (w) { return w.length > 4 ? w.replace(/(ing|ed|es|s)$/, "") : w; });
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  function url(p) { return root + p; }

  function loadKb() {
    if (!kbPromise) {
      kbPromise = fetch(root + "assets/chat/kb.json").then(function (r) { return r.json(); }).then(function (d) {
        d.items.forEach(function (it) { it.w = words(it.q + " " + it.t); it.tw = words(it.t); it.aw = words(it.a); });
        kb = d; return d;
      });
    }
    return kbPromise;
  }

  // ---------- UI
  var launch = document.createElement("button");
  launch.className = "gab-launch"; launch.type = "button";
  launch.setAttribute("aria-label", "Open help assistant");
  launch.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z"/></svg><span>Ask a question</span>';
  var panel = document.createElement("section");
  panel.className = "gab-panel"; panel.hidden = true;
  panel.setAttribute("role", "dialog"); panel.setAttribute("aria-label", CFG.botName || "Help assistant");
  panel.innerHTML =
    '<div class="gab-head"><div><strong>' + esc(CFG.botName || "Help assistant") + '</strong><small>Automated help for ' + esc(CFG.siteName || "this website") + '. Not Geek Squad or Best Buy.</small></div><button class="gab-close" type="button" aria-label="Close help assistant">&times;</button></div>' +
    '<div class="gab-log" aria-live="polite"></div>' +
    '<div class="gab-chips"></div>' +
    '<form class="gab-form"><input type="text" maxlength="200" placeholder="Type your question…" aria-label="Your question" autocomplete="off"><button type="submit">Send</button></form>' +
    '<p class="gab-note">Answers come from this website\'s guides. Please don\'t share passwords, payment or personal details.</p>';
  document.body.appendChild(launch); document.body.appendChild(panel);
  var log = panel.querySelector(".gab-log"), chips = panel.querySelector(".gab-chips"), form = panel.querySelector("form"), input = form.querySelector("input");

  function add(who, htmlStr) {
    var d = document.createElement("div");
    d.className = "gab-msg " + (who === "user" ? "gab-user" : "gab-bot");
    d.innerHTML = htmlStr; log.appendChild(d); log.scrollTop = log.scrollHeight;
  }
  function linkList(items) {
    if (!items.length) return "";
    return '<ul class="gab-links">' + items.map(function (l) { return '<li><a href="' + l.href + '">' + esc(l.label) + "</a></li>"; }).join("") + "</ul>";
  }
  function bookBtn() { return '<a class="gab-book" href="' + CFG.bookingUrl + '" target="_blank" rel="noopener">' + esc(CFG.bookingLabel || "Book on the official site") + "</a>"; }
  function setChips(list) {
    chips.innerHTML = "";
    list.forEach(function (t) {
      var b = document.createElement("button"); b.type = "button"; b.className = "gab-chip"; b.textContent = t;
      b.addEventListener("click", function () { ask(t); }); chips.appendChild(b);
    });
  }
  var DEFAULT_CHIPS = ["How do I book?", "Reschedule or cancel", "What should I bring?", "Find my local guide"];

  function open() {
    panel.hidden = false; launch.hidden = true;
    if (!opened) {
      opened = true;
      add("bot", "<p>Hi! I can answer questions using this website's guides: booking, rescheduling, preparing for a repair, troubleshooting, and local guides for every state and major city.</p><p>I'm an automated helper, not Geek Squad or Best Buy, and I can't book or look up appointments.</p>");
      setChips(DEFAULT_CHIPS);
      loadKb();
    }
    setTimeout(function () { input.focus(); }, 50);
  }
  function close() { panel.hidden = true; launch.hidden = false; launch.focus(); }
  launch.addEventListener("click", open);
  panel.querySelector(".gab-close").addEventListener("click", close);
  panel.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  form.addEventListener("submit", function (e) { e.preventDefault(); var q = input.value.trim(); if (q) { input.value = ""; ask(q); } });

  // ---------- answering
  var G = function (slug) { return url("appointment-guide/" + slug + "/"); };
  var INTENTS = [
    {re: /\b(password|credit card|card number|cvv|ssn|social security|bank account|otp|one.time code|login details)\b/i, fn: function () {
      return {html: "<p>Please don't share passwords, card numbers, codes or other personal details here or with anyone who contacts you unexpectedly. This assistant never needs them, and neither does this website.</p>", links: [{label: "How to avoid appointment scams", href: G("avoid-geek-squad-appointment-scams")}]};
    }},
    {re: /\b(phone|call|number|helpline|hotline|customer service|toll.?free|talk to (a )?(person|human|agent))\b/i, fn: function () {
      return {html: "<p>This website doesn't list phone numbers, because fake \"Geek Squad\" numbers are a common scam. For official contact options, use Best Buy's own website or your store's official page.</p>" + bookBtn(), links: [{label: "Find a store near you", href: G("geek-squad-appointment-near-me")}, {label: "Avoid appointment scams", href: G("avoid-geek-squad-appointment-scams")}]};
    }},
    {re: /\b(scam|fraud|fake|suspicious|renewal|invoice|refund|remote access|gift card)\b/i, fn: function () {
      return {html: "<p>Unexpected renewal invoices, pop-ups with phone numbers, and callers asking for remote access or gift cards are common scams. Don't call numbers in those messages. Check your account by going to BestBuy.com yourself.</p>", links: [{label: "How to avoid Geek Squad appointment scams", href: G("avoid-geek-squad-appointment-scams")}]};
    }},
    {re: /\b(contact (you|us|this site|the site|website)|email (you|us)|feedback|correction|report (a|an) (error|mistake))\b/i, fn: function () {
      return {html: "<p>For questions about this website, feedback or corrections, email <a href=\"mailto:" + esc(CFG.contactEmail) + "\">" + esc(CFG.contactEmail) + "</a>. We can't help with individual Geek Squad appointments.</p>", links: [{label: "Contact Us page", href: url(CFG.contactPage)}]};
    }},
    {re: /\b(cancel|cancellation)\b/i, fn: function () {
      return {html: "<p>Cancel through your Best Buy confirmation, your Best Buy account, or the \"Manage an Appointment\" option on Best Buy's service pages. Only Best Buy can cancel an official appointment.</p>", links: [{label: "How to cancel a Geek Squad appointment", href: G("cancel-geek-squad-appointment")}, {label: "How to reschedule instead", href: G("reschedule-geek-squad-appointment")}]};
    }},
    {re: /\b(reschedul|change (my|the) (appointment|time|date)|move (my|the) appointment|manage)/i, fn: function () {
      return {html: "<p>To change the date or time, use your Best Buy confirmation, your Best Buy account, or \"Manage an Appointment\" on Best Buy's service pages.</p>", links: [{label: "How to reschedule", href: G("reschedule-geek-squad-appointment")}, {label: "How to cancel", href: G("cancel-geek-squad-appointment")}]};
    }},
    {re: /\b(bring|prepare|preparation|checklist|backup|back up|before (my|the) appointment)\b/i, fn: function () {
      return {html: "<p>Bring the device and its charger, any related accessories, proof of purchase or plan details, and photo ID. Back up your files first and write down the symptoms and error messages.</p>", links: [{label: "Printable preparation checklist", href: G("prepare-for-geek-squad-appointment")}]};
    }},
    {re: /\b(in.?home|house call|come to (my )?home|tv mount|mounting|installation)\b/i, fn: function () {
      return {html: "<p>In-home appointments are typically used for TV mounting, home networks, smart home devices and some appliance installs. Book through Best Buy, entering the exact address where the work will happen.</p>" + bookBtn(), links: [{label: "In-home appointment guide", href: G("geek-squad-in-home-appointment")}]};
    }},
    {re: /\b(book|schedule|make an|set up an|reserve|reservation|online appointment)\b/i, fn: function () {
      return {html: "<p>Official Geek Squad appointments are booked through Best Buy: on BestBuy.com, in the Best Buy app, or in a store. Choose your device and the help you need, enter your ZIP code, then pick a time.</p>" + bookBtn(), links: [{label: "Step-by-step booking guide", href: G("how-to-schedule-a-geek-squad-appointment")}, {label: "Find a store near you", href: G("geek-squad-appointment-near-me")}]};
    }},
    {re: /\b(near me|nearest|closest|store|location|find my local guide|local guide)\b/i, fn: function () {
      return {html: "<p>Tell me your city, state or 5-digit ZIP code and I'll point you to the right local guide. Store addresses and hours are on Best Buy's official store directory, linked from each state guide.</p>", links: [{label: "ZIP code search", href: url("zip-code-search/")}, {label: "All state guides", href: url("states/")}, {label: "All city guides", href: url("cities/")}]};
    }},
    {re: /^(hi|hello|hey|namaste|good (morning|afternoon|evening))\b/i, fn: function () {
      return {html: "<p>Hello! What would you like to know? You can ask about booking, rescheduling, preparing for a repair, or a specific city or state.</p>", links: []};
    }},
    {re: /\b(thank|thanks|ok|okay|great|bye)\b/i, fn: function () {
      return {html: "<p>You're welcome! If you need anything else, just ask.</p>", links: []};
    }},
  ];

  function findPlaces(q, d) {
    var ql = " " + q.toLowerCase().replace(/[^a-z0-9\s]/g, " ").replace(/\s+/g, " ") + " ";
    var hits = d.places.filter(function (p) { return ql.indexOf(" " + p.n.toLowerCase() + " ") !== -1; });
    if (!hits.length) return [];
    var cities = hits.filter(function (p) { return p.k === "city"; });
    var states = hits.filter(function (p) { return p.k === "state"; });
    if (cities.length) {
      var maxLen = Math.max.apply(null, cities.map(function (c) { return c.n.length; }));
      cities = cities.filter(function (c) { return c.n.length === maxLen; });
      states = states.filter(function (st) { return !cities.some(function (c) { return c.n.toLowerCase().indexOf(st.n.toLowerCase()) !== -1; }); });
      if (cities.length > 1 && states.length) {
        var inState = cities.filter(function (c) { return states.some(function (s) { return c.sp === s.p; }); });
        if (inState.length) cities = inState;
      }
      return cities;
    }
    return states.slice(0, 1);
  }

  function search(q, d, place) {
    var qw = words(q);
    if (!qw.length && !place) return [];
    var scored = [];
    d.items.forEach(function (it) {
      var s = 0;
      qw.forEach(function (w) {
        if (it.tw.indexOf(w) !== -1) s += 4;
        else if (it.w.indexOf(w) !== -1) s += 3;
        else if (it.aw.indexOf(w) !== -1) s += 1;
      });
      if (place) { if (it.p === place.p) s += 6; else if (place.k === "city" && it.p === place.sp) s += 2; else if (it.p && it.k !== "guide") s -= 4; }
      else if (it.k === "city" || it.k === "state") s -= 1;
      if (s > 2) scored.push({s: s, it: it});
    });
    scored.sort(function (a, b) { return b.s - a.s; });
    return scored.slice(0, 3).map(function (x) { return x.it; });
  }

  function answer(q, d) {
    var zip = q.match(/\b(\d{5})\b/);
    if (zip) {
      return {html: "<p>I can look up ZIP code " + zip[1] + " for you. The ZIP search shows the city, county and time zone, the official store directory for your state, and the nearest city guides.</p>", links: [{label: "Look up ZIP " + zip[1], href: url("zip-code-search/?zip=" + zip[1])}]};
    }
    var places = findPlaces(q, d);
    if (places.length > 1) {
      return {html: "<p>There's more than one " + esc(places[0].n) + ". Which one do you mean?</p>", links: places.map(function (p) { return {label: p.label + " guide", href: url(p.p)}; })};
    }
    var place = places[0] || null;
    for (var i = 0; i < INTENTS.length; i++) {
      if (INTENTS[i].re.test(q)) {
        var r = INTENTS[i].fn();
        if (place) r.links.unshift({label: place.label + " guide", href: url(place.p)});
        return r;
      }
    }
    var hits = search(q, d, place);
    if (place && (!hits.length || hits[0].p !== place.p)) {
      return {html: "<p>Here's our local guide for " + esc(place.label) + ". It covers how to book, finding official stores, local ZIP codes and time zones, and preparation tips.</p>", links: [{label: place.label + " guide", href: url(place.p)}]};
    }
    if (hits.length) {
      var top = hits[0];
      var links = []; var seen = {};
      hits.forEach(function (h) { if (!seen[h.p]) { seen[h.p] = 1; links.push({label: h.t, href: url(h.p)}); } });
      return {html: (top.q ? "<p><strong>" + esc(top.q) + "</strong></p>" : "") + "<p>" + esc(top.a) + "</p>", links: links};
    }
    return {html: "<p>Sorry, I couldn't find that in our guides. Try asking in a different way, or browse the guides below. For questions about this website, email <a href=\"mailto:" + esc(CFG.contactEmail) + "\">" + esc(CFG.contactEmail) + "</a>.</p>", links: [{label: "All appointment guides", href: url("appointment-guide/")}, {label: "Troubleshooting guides", href: url("troubleshooting/")}]};
  }

  function ask(q) {
    add("user", "<p>" + esc(q) + "</p>");
    loadKb().then(function (d) {
      var r = answer(q, d);
      add("bot", r.html + linkList(r.links));
      setChips(DEFAULT_CHIPS);
    }).catch(function () {
      add("bot", "<p>Sorry, I couldn't load my answers right now. Please browse the <a href=\"" + url("appointment-guide/") + "\">appointment guides</a>.</p>");
    });
  }
})();
'''


def text_of(fragment):
    return html.unescape(re.sub(r"<[^>]+>", " ", fragment)).replace("\xa0", " ").strip()


def build_kb(site):
    items, places = [], []
    for dp, _, fs in os.walk(site):
        for fn in fs:
            if fn != "index.html":
                continue
            fp = os.path.join(dp, fn)
            rel = os.path.relpath(dp, site).replace(os.sep, "/")
            path = "" if rel == "." else rel + "/"
            doc = open(fp, encoding="utf-8").read()
            m = re.search(r"<h1>(.*?)</h1>", doc, re.S)
            title = text_of(m.group(1)) if m else ""
            dm = re.search(r'<meta name="description" content="([^"]*)"', doc)
            desc = html.unescape(dm.group(1)) if dm else ""
            kind = path.split("/")[0] if path else "home"
            kind = {"states": "state", "cities": "city", "appointment-guide": "guide", "troubleshooting": "guide"}.get(kind, "page")
            if path in ("states/", "cities/", "appointment-guide/", "troubleshooting/"):
                kind = "hub"
            parts = path.strip("/").split("/")
            if kind == "state" and len(parts) == 2:
                places.append({"n": title.replace("Geek Squad Appointment Guide: ", ""), "label": title.replace("Geek Squad Appointment Guide: ", ""), "p": path, "k": "state"})
            if kind == "city" and len(parts) == 3:
                label = title.replace("Geek Squad Appointment Guide: ", "")
                places.append({"n": label.split(",")[0], "label": label, "p": path, "k": "city", "sp": f"states/{parts[1]}/"})
            if title:
                items.append({"q": "", "a": desc, "t": title, "p": path, "k": kind})
            for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S):
                try:
                    data = json.loads(blob)
                except Exception:
                    continue
                if data.get("@type") == "FAQPage":
                    for qa in data.get("mainEntity", []):
                        items.append({"q": qa["name"], "a": qa["acceptedAnswer"]["text"], "t": title, "p": path, "k": kind})
    # DC: let "dc" and "washington dc" match the DC guide
    for p in places:
        if p["n"] == "Washington, DC":
            p["n"] = "Washington DC"
    places.append({"n": "DC", "label": "Washington, DC", "p": "states/washington-dc/", "k": "state"})
    return {"items": items, "places": places}


def main(site):
    out = os.path.join(site, "assets", "chat")
    os.makedirs(out, exist_ok=True)
    kb = build_kb(site)
    with open(os.path.join(out, "kb.json"), "w", encoding="utf-8") as f:
        json.dump(kb, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(out, "chat.css"), "w", encoding="utf-8") as f:
        f.write(CHAT_CSS)
    with open(os.path.join(out, "chat.js"), "w", encoding="utf-8") as f:
        f.write("window.GAB_CONFIG=" + json.dumps(CONFIG) + ";\n" + CHAT_JS)
    n = 0
    for dp, _, fs in os.walk(site):
        for fn in fs:
            if not fn.endswith(".html"):
                continue
            fp = os.path.join(dp, fn)
            doc = open(fp, encoding="utf-8").read()
            if "assets/chat/chat.js" in doc:
                continue
            m = re.search(r'<html[^>]*data-root="([^"]*)"', doc)
            if not m:
                continue
            r = m.group(1)
            doc = doc.replace("</head>", f'<link rel="stylesheet" href="{r}assets/chat/chat.css">\n</head>', 1)
            doc = doc.replace("</body>", f'<script src="{r}assets/chat/chat.js" defer></script>\n</body>', 1)
            open(fp, "w", encoding="utf-8").write(doc)
            n += 1
    print(f"chatbot: {len(kb['items'])} answers, {len(kb['places'])} places, added to {n} pages")


if __name__ == "__main__":
    main(sys.argv[1])
