"""Draw the banner, buttons, number tiles and cards into assets/.

Edit the lists below, then run:  uv run --with fonttools --with brotli scripts/build_static.py
"""
from pathlib import Path

from draw import THEMES, Drawing, arrow, chips, rounded, width, wrap

ASSETS = Path(__file__).resolve().parent.parent / "assets"

BUTTONS = [("portfolio", "Portfolio"), ("resume", "Resume"), ("linkedin", "LinkedIn"), ("email", "Email")]

NUMBERS = [
    ("cost", "Cost", "$0", ["a month to run", "LiftLens on AWS"]),
    ("bookings", "Correctness", "0", ["oversells with 30", "requests at once"]),
    ("restart", "Resilience", "3,872", ["operations in a", "restart, none failed"]),
    ("killswitch", "Safety", "2 min", ["for a kill switch to", "stop a request flood"]),
    ("nptel", "Security", "Top 1%", ["of 20,949 in NPTEL", "Cyber Security"]),
]

CARDS = [
    {"file": "projects/liftlens", "label": "AWS · Serverless", "title": "LiftLens",
     "text": "Turns a front-facing photo into a shoulder-to-waist ratio you can track. Measured in the browser, so the photo is never uploaded.",
     "result": "$0 a month, held by a tested kill switch", "chips": ["Terraform", "Lambda", "DynamoDB", "TypeScript"]},
    {"file": "projects/swimsync", "label": "Backend · Reliability", "title": "SwimSync",
     "text": "Booking system that never confirms more places than a session has, drilled against killed servers and database failures.",
     "result": "3,872 operations in a restart, 0 failed", "chips": ["FastAPI", "PostgreSQL", "Kubernetes", "Grafana"]},
    {"file": "projects/spikecheck", "label": "Research · Cloud", "title": "SpikeCheck",
     "text": "Re-checks a 2025 paper on forecasting CPU spikes for cloud provisioning, rebuilt on a 29 GB Alibaba cluster trace.",
     "result": "2 flaws found in the paper's metrics", "chips": ["Python", "PyTorch", "pandas"]},
    {"file": "projects/wisecow", "label": "Kubernetes · CI/CD", "title": "Wisecow",
     "text": "Takes a Bash web app to Kubernetes behind TLS, with a pipeline that builds, deploys and checks every version.",
     "result": "every push deployed and smoke-tested", "chips": ["Docker", "Kubernetes", "GitHub Actions", "Bash"]},
    {"file": "education/degree", "label": "Education · Expected 2028", "title": "B.Tech, Information Technology",
     "text": "Netaji Subhas University of Technology (NSUT), New Delhi. Coursework in data structures, algorithms and software development.",
     "result": "class of 2028", "chips": ["Algorithms", "Java", "Agile"]},
    {"file": "education/certifications", "label": "Certification · Oct 2026", "title": "Cyber Security and Privacy",
     "text": "NPTEL, IIT Madras. Elite + Gold certificate with a score of 93%. Next: AWS Cloud Practitioner, then Solutions Architect.",
     "result": "top 1% of 20,949 candidates", "chips": ["NPTEL", "Security", "Privacy"], "link": False},
]


def banner(theme):
    t = THEMES[theme]
    d = Drawing(880, 268, "hi, ashutosh here. Cloud and DevOps, IT student at NSUT. Open to internships.")
    d.css.append("@keyframes in{from{opacity:0}}@keyframes blink{50%{opacity:0}}@keyframes pulse{50%{opacity:.35}}"
                 ".l{animation:in .01s both}.c{animation:blink 1.1s steps(1) infinite}.p{animation:pulse 2s ease-in-out infinite}"
                 "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    d.add(f'<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{t["dot"]}"/></pattern></defs>')
    rounded(d, t, 880, 268, 18)
    d.add('<rect x="10" y="10" width="860" height="248" rx="12" fill="url(#g)"/>')

    # left: name, role, status, tools
    d.used["d"] = "hi, ashutosh here."
    d.add(f'<text x="44" y="94" class="d" font-size="50" fill="{t["ink"]}" letter-spacing="-.5">hi, ashutosh here<tspan fill="{t["green"]}">.</tspan></text>')
    d.text(46, 126, "Cloud & DevOps · IT student at NSUT, Delhi", "b", 18, t["soft"])
    pill = "Open to work · Cloud / DevOps internships"
    w = width(pill, "m", 12) + 44
    d.add(f'<rect x="46" y="144" width="{w:.1f}" height="30" rx="15" fill="{t["pill"]}" stroke="{t["quiet"]}"/>'
          f'<circle class="p" cx="64" cy="159" r="4.2" fill="{t["green"]}"/>')
    d.text(77, 163.4, pill, "m", 12, t["ink"])
    chips(d, t, 46, 192, ["AWS", "Terraform", "Kubernetes", "GitHub Actions", "Grafana"])

    # right: terminal
    x, y, w, h = 508, 34, 336, 200
    d.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#0e0e11" stroke="{"#2c2c33" if theme == "dark" else "#1b1b20"}" stroke-width="1.5"/>'
          f'<path d="M{x} {y + 30}H{x + w}" stroke="#2c2c33"/>')
    for i in range(3):
        d.add(f'<circle cx="{x + 18 + i * 15}" cy="{y + 15}" r="4.2" fill="#34343c"/>')
    d.text(x + w / 2, y + 19, "~/swimsync – zsh", "m", 11.5, "#8a8a95", text_anchor="middle")
    command = "kubectl rollout restart deployment/api"
    d.text(x + 18, y + 58, "$", "m", 12.2, "#4ade80")
    for i, ch in enumerate(command):
        if ch != " ":
            d.add(f'<g class="l" style="animation-delay:{.4 + i * .035:.2f}s">')
            d.text(f"{x + 33 + i * 7.32:.1f}", y + 58, ch, "m", 12.2, "#f5f5f6")
            d.add("</g>")
    for delay, dy, pieces in ((2.0, 80, [(0, "deployment.apps/api restarted", "#8a8a95")]),
                              (2.6, 112, [(0, "0 failed.", "#4ade80"), (73, "3,872 operations under load", "#f5f5f6")]),
                              (2.6, 131, [(0, "and nobody double-booked.", "#f5f5f6")])):
        d.add(f'<g class="l" style="animation-delay:{delay}s">')
        for dx, value, colour in pieces:
            d.text(x + 18 + dx, y + dy, value, "m", 12.2, colour)
        d.add("</g>")
    d.text(x + 18, y + 168, "$", "m", 12.2, "#4ade80")
    d.add(f'<rect class="c" x="{x + 33}" y="{y + 157}" width="7.5" height="14" fill="#f5f5f6"/>')
    d.save(ASSETS / f"banner-{theme}.svg")


def button(theme, file, label, solid):
    t = THEMES[theme]
    w = round(width(label, "m", 13.5) + 54)
    d = Drawing(w, 36, label)
    fill, ink = (t["ink"], t["card"]) if solid else (t["card"], t["ink"])
    d.add(f'<rect x=".75" y=".75" width="{w - 1.5}" height="34.5" rx="17.25" fill="{fill}" stroke="{t["edge"]}" stroke-width="1.5"/>')
    d.text(19, 22.8, label, "m", 13.5, ink)
    arrow(d, w - 27, 22, ink)
    d.save(ASSETS / "buttons" / f"{file}-{theme}.svg")


def number(theme, file, label, value, lines):
    t = THEMES[theme]
    d = Drawing(160, 112, f"{value} {' '.join(lines)}")
    rounded(d, t, 160, 112, 12)
    d.add(f'<circle cx="18" cy="21" r="3" fill="{t["green"]}"/>')
    d.text(27, 24.8, label.upper(), "m", 10.5, t["muted"], letter_spacing="1")
    d.text(14.5, 61, value, "t", 29, t["ink"], letter_spacing="-.6")
    for i, line in enumerate(lines):
        d.text(15, 81 + i * 16, line, "b", 13, t["soft"] if i == 0 else t["muted"])
    d.save(ASSETS / "numbers" / f"{file}-{theme}.svg")


def card(theme, c):
    t = THEMES[theme]
    d = Drawing(420, 204, f"{c['title']}: {c['text']} {c['result']}.")
    rounded(d, t, 420, 204)
    d.text(22, 33, c["label"].upper(), "m", 10.5, t["muted"], letter_spacing="1.3")
    if c.get("link", True):
        arrow(d, 388, 33, t["muted"], 9)
    d.text(21.5, 62, c["title"], "t", 21, t["ink"], letter_spacing="-.2")
    lines = wrap(c["text"], "b", 13.5, 374)
    assert len(lines) <= 3, f"{c['title']}: text runs to {len(lines)} lines"
    for i, line in enumerate(lines):
        d.text(22, 86 + i * 19, line, "b", 13.5, t["soft"])
    d.add(f'<rect x="22" y="139" width="2.5" height="14" fill="{t["green"]}"/>')
    d.text(31, 150.5, c["result"], "m", 12.2, t["green"])
    end = chips(d, t, 22, 166, c["chips"])
    assert end < 410, f"{c['title']}: chips run off the card"
    d.save(ASSETS / f"{c['file']}-{theme}.svg")


if __name__ == "__main__":
    for theme in THEMES:
        banner(theme)
        for i, (file, label) in enumerate(BUTTONS):
            button(theme, file, label, solid=i == 0)
        for n in NUMBERS:
            number(theme, *n)
        for c in CARDS:
            card(theme, c)
    print(f"drew {len(list(ASSETS.rglob('*.svg')))} files in {ASSETS.name}/")
