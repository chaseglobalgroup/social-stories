"""Illustrated news cards, 1080x1350 JPEG. Needs: pip install pillow cairosvg  (fonts: Poppins, google-fonts folder)
make(out, brand, scene, mood, panel, place, label, title, highlight, hero, points, source)
  brand     immigration | academy | brandbuilders | chinook | constructions | travels | vrglobal | wiz
  scene     city | mountains | prairie | coast | forest | parliament | airport | campus | office | home
  mood      dawn | day | dusk | night | winter
  panel     navy | cream | white | red
  place     'ONTARIO'         label 'OINP UPDATE'
  title     max ~60 characters; highlight = exact words inside title to colour
  hero      ('14,119', 'nominations issued in 2026') big number over the picture, or None
  cta, disc optional replacements for the button text and the disclaimer line
  points    2-3 short facts (4 for poll options A-D), max ~70 characters each
Verified facts only. Raises AssertionError if the text does not fit: shorten it."""
import io, os, random
import cairosvg
from PIL import Image, ImageDraw, ImageFont
W, H, S = 1080, 1350, 700
GF = "/usr/share/fonts/truetype/google-fonts/"
def F(size, kind="Bold"): return ImageFont.truetype(f"{GF}Poppins-{kind}.ttf", size)
MOODS = {  # sky top, sky low, sun, far, mid, near, lit windows
 "dawn":  ("#3B4A8C", "#FFB48A", "#FFF0C9", "#8A7BA8", "#54598F", "#232C57", "#FFE3A3"),
 "day":   ("#1C78C8", "#BFE6F7", "#FFF6D0", "#7FB2CF", "#3B7F9E", "#17465F", "#E9F7FF"),
 "dusk":  ("#2A1B4F", "#F0635A", "#FFD27A", "#7D3F72", "#4A2A5E", "#1D1436", "#FFD27A"),
 "night": ("#081330", "#2C5790", "#F4F1DC", "#28487C", "#17305C", "#081733", "#FFCF6B"),
 "winter":("#4E86B4", "#E6F1F7", "#FFFFFF", "#A9C7DA", "#6B9AB8", "#29536F", "#FFE9B0")}
BR = {"immigration": ("CHASE GLOBAL IMMIGRATION", "Book with our RCIC", "chaseglobalimmigration.ca", "#D3202F", "General information only, not legal advice. Not affiliated with any government."),
 "academy": ("CHASE GLOBAL ACADEMY", "Talk to our advisors", "info@chaseglobalacademy.com", "#D3202F", "News only, not visa advice. Always check official sources."),
 "brandbuilders": ("THE BRAND BUILDERS", "Book a strategy session", "globalbrandbuilders.com", "#E2711D", "General information only, not financial or investment advice."),
 "chinook": ("CHINOOK FINANCIAL GROUP", "Book a free consultation", "chinookfinancialgroup.ca", "#B58A2E", "General information only. Speak with a licensed advisor."),
 "constructions": ("CHINOOK CONSTRUCTIONS LTD.", "Book a consultation", "chinookconstructions.com", "#8A6B47", "General information only. Confirm permit rules with your city."),
 "travels": ("CHINOOK TRAVELS", "Get a travel quote", "chinooktravels.ca", "#B58A2E", "General information only. Insurance through licensed advisors; terms apply."),
 "wiz": ("WIZ SYSTEMS", "Share your project with us", "wizsystemscanada.com", "#D81B45", "General information only, not security advice for your business."),
 "vrglobal": ("VIKASH RATHORE GLOBAL", "Read more on the blog", "vikashrathoreglobal.com", "#B58A2E", "Inspiration and founder lessons.")}
PANELS = {"navy": ("#0E1C40", "#FFFFFF", "#C5D0E8", "#FF7A80"), "cream": ("#FBF5EA", "#14204A", "#4B5470", None),
          "white": ("#FFFFFF", "#14204A", "#4B5470", None), "red": ("#A81626", "#FFFFFF", "#FFE0E0", "#FFD98A")}

def ridge(r, y0, amp, step, col):
    p, x, up = [f"M-20 {S}"], -20, True
    while x < W + step:
        p.append(f"L{x:.0f} {y0 - (r.uniform(.55, 1) * amp if up else r.uniform(0, .2) * amp):.0f}")
        x += step * r.uniform(.7, 1.2); up = not up
    return f'<path d="{" ".join(p)} L{W+20} {S}Z" fill="{col}"/>'
def peak(x, y, w, h, col, snow):
    return (f'<path d="M{x-w} {y}L{x} {y-h}L{x+w} {y}Z" fill="{col}"/><path d="M{x} {y-h}L{x+w} {y}L{x+w*.15} {y}Z" fill="#000" opacity=".13"/>'
      f'<path d="M{x} {y-h}L{x-w*.3} {y-h*.7}L{x-w*.14} {y-h*.75}L{x-w*.02} {y-h*.64}L{x+w*.12} {y-h*.76}L{x+w*.3} {y-h*.7}Z" fill="{snow}"/>')
def pine(x, y, h, col):
    s = f'<rect x="{x-h*.03}" y="{y-h*.12}" width="{h*.06}" height="{h*.14}" fill="{col}"/>'
    for i in range(4):
        w, t = h * (.12 + .06 * i), y - h + h * .19 * i
        s += f'<path d="M{x} {t}L{x+w} {t+h*.32}L{x-w} {t+h*.32}Z" fill="{col}"/>'
    return s
def tower(r, x, y, w, h, col, lit, p=.45):
    s = f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/>'
    for wy in range(int(y - h + 16), int(y - 14), 24):
        for wx in range(int(x + 11), int(x + w - 14), 20):
            if r.random() < p: s += f'<rect x="{wx}" y="{wy}" width="9" height="12" rx="1" fill="{lit}" opacity="{r.uniform(.5,1):.2f}"/>'
    return s
def hills(y, a, col): return f'<path d="M0 {y}C200 {y-a} 380 {y-a} 560 {y}S920 {y+a*.5} 1080 {y-a*.4}V{S}H0Z" fill="{col}"/>'
def water(y, c1, c2, r):
    s = f'<rect y="{y}" width="{W}" height="{S-y}" fill="{c1}"/>'
    for _ in range(34):
        yy = r.uniform(y + 8, S - 6); w = r.uniform(30, 150) * (yy - y + 40) / 130
        s += f'<rect x="{r.uniform(-20,W):.0f}" y="{yy:.0f}" width="{w:.0f}" height="4" rx="2" fill="{c2}" opacity=".4"/>'
    return s

def scene_svg(name, mood, seed):
    r = random.Random(seed); top, low, sun, far, mid, near, lit = MOODS[mood]
    sx, sy = r.choice([(800, 400), (270, 420), (850, 360)])
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{S}"><defs><linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset=".85" stop-color="{low}"/></linearGradient><radialGradient id="u"><stop offset="0" stop-color="{sun}" stop-opacity=".75"/><stop offset="1" stop-color="{sun}" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{S}" fill="url(#k)"/>']
    if mood == "night":
        o += [f'<circle cx="{r.uniform(0,W):.0f}" cy="{r.uniform(0,430):.0f}" r="{r.uniform(1,2.8):.1f}" fill="#fff" opacity="{r.uniform(.4,1):.2f}"/>' for _ in range(110)]
    o.append(f'<circle cx="{sx}" cy="{sy}" r="250" fill="url(#u)"/><circle cx="{sx}" cy="{sy}" r="{44 if mood=="night" else 62}" fill="{sun}"/>')
    if mood in ("day", "dawn", "winter"):
        for cx, cy, k in ((960, 330, .8), (560, 420, .55)):
            o.append(f'<g fill="#fff" opacity=".6" transform="translate({cx} {cy}) scale({k})"><rect x="-90" y="0" width="190" height="34" rx="17"/><circle cx="-25" cy="0" r="34"/><circle cx="28" cy="-8" r="44"/></g>')
    A = o.append
    if name == "city":
        x = -10
        while x < W: w = r.randint(60, 105); A(tower(r, x, 640, w, r.randint(110, 230), far, lit, .15)); x += w + 4
        tx = 660
        A(f'<path d="M{tx-15} 640L{tx-6} 330H{tx+6}L{tx+15} 640Z" fill="{near}"/><path d="M{tx-38} 392Q{tx} 356 {tx+38} 392L{tx+24} 414H{tx-24}Z" fill="{near}"/><rect x="{tx-28}" y="391" width="56" height="7" fill="{lit}"/><rect x="{tx-2.5}" y="262" width="5" height="75" fill="{near}"/><circle cx="{tx}" cy="262" r="6" fill="#FF4B55"/>')
        x = -20
        while x < W:
            w = r.randint(74, 128); h = r.randint(90, 250)
            if abs(x + w / 2 - tx) < 110: h = min(h, 130)
            A(tower(r, x, 640, w, h, mid if r.random() < .5 else near, lit)); x += w + r.randint(2, 14)
        A(water(628, near, lit, r))
    elif name in ("mountains", "forest"):
        A(ridge(r, 560, 130, 130, far)); sn = "#fff" if mood != "dusk" else "#FFD9C9"
        for x, w, h in ((190, 270, 270), (840, 300, 300), (520, 310, 235)): A(peak(x, 640, w, h, mid, sn))
        A(water(615, low, "#fff", r) if name == "mountains" else hills(610, 40, near))
        for i in range(26 if name == "forest" else 17):
            x = r.uniform(-10, W + 10)
            if name == "mountains" and 330 < x < 740: x = x / 3 if i % 2 else W - x / 3
            A(pine(x, r.uniform(670, 715), r.uniform(110, 230), near))
    elif name == "prairie":
        A(hills(560, 30, far)); g1, g2 = ("#E3EEF5", "#C4DAE7") if mood == "winter" else ("#E8B64C", "#C98A2B")
        A(hills(590, 26, g2)); A(f'<path d="M0 612Q540 580 1080 618V{S}H0Z" fill="{g1}"/>')
        for i in range(-12, 13): A(f'<path d="M{540+i*22} 600L{540+i*120} {S}" stroke="{g2}" stroke-width="5" opacity=".65"/>')
        A('<g transform="translate(700 340)"><path d="M0 270V80L45 40V0H125V40L170 80V270Z" fill="#B3262F"/><path d="M85 270V0H125V40L170 80V270Z" fill="#000" opacity=".16"/><path d="M-10 84L45 34V-6H125V34L180 84L170 92L118 46H52L0 92Z" fill="#5B1620"/><rect x="66" y="104" width="38" height="46" fill="#FFE9B8"/><rect x="60" y="206" width="50" height="64" fill="#5B1620"/><path d="M170 180H300V270H170Z" fill="#8F1D27"/><path d="M162 184L200 146H276L308 184Z" fill="#5B1620"/></g>')
        for x in (90, 150, 215, 1035): A(pine(x, 616, r.uniform(60, 100), near))
    elif name == "coast":
        A(ridge(r, 575, 60, 190, far)); A(water(575, mid, "#fff", r))
        A(f'<path d="M560 {S}Q600 600 700 590Q800 545 900 560Q1010 540 1080 560V{S}Z" fill="{near}"/><path d="M0 {S}V640Q130 620 250 {S}Z" fill="{near}"/>')
        A(f'<path d="M845 318L0 250V400Z" fill="{sun}" opacity=".24"/>')
        A('<g transform="translate(845 290)"><path d="M-42 275L-26 58H26L42 275Z" fill="#fff"/><path d="M-37 210L-33 158H33L37 210Z M-29 105L-26 58H26L29 105Z" fill="#D3202F"/><path d="M4 275V58H26L42 275Z" fill="#000" opacity=".1"/><rect x="-34" y="48" width="68" height="12" fill="#1B2440"/><rect x="-20" y="10" width="40" height="38" fill="#FFE28A"/><path d="M-27 12L0 -18L27 12Z" fill="#D3202F"/></g><rect x="905" y="500" width="100" height="65" fill="#fff"/><path d="M893 504L955 455L1017 504Z" fill="#D3202F"/><rect x="940" y="525" width="26" height="40" fill="#1B2440"/>')
        A('<g transform="translate(330 610)"><path d="M-75 0H80L55 36H-50Z" fill="#D3202F"/><path d="M0 -8V-140L72 -8Z" fill="#fff"/><path d="M-8 -8V-112L-60 -8Z" fill="#FFE9D2"/></g>')
    elif name == "parliament":
        A(ridge(r, 590, 70, 170, far)); b, d_ = ("#D9B98A", "#A9855A") if mood in ("day", "dawn", "winter") else (mid, near)
        rf = "#3F7F72" if mood in ("day", "dawn", "winter") else near
        A(f'<rect x="150" y="490" width="780" height="140" fill="{b}"/><path d="M135 494L175 440H905L945 494Z" fill="{rf}"/>')
        for x in (150, 845): A(f'<rect x="{x}" y="430" width="85" height="200" fill="{d_}"/><path d="M{x-8} 434L{x+42} 350L{x+93} 434Z" fill="{rf}"/>')
        A(f'<rect x="490" y="330" width="100" height="300" fill="{d_}"/><path d="M480 334L540 215L600 334Z" fill="{rf}"/><circle cx="540" cy="376" r="29" fill="#fff"/><path d="M540 376V356M540 376L554 382" stroke="#222" stroke-width="5"/><rect x="537" y="150" width="6" height="72" fill="{near}"/><path d="M543 152L604 169L543 186Z" fill="#D3202F"/>')
        for x in list(range(260, 470, 46)) + list(range(625, 830, 46)): A(f'<path d="M{x} 600V540Q{x+11} 520 {x+22} 540V600Z" fill="{lit}"/>')
        A(f'<path d="M518 630V575Q540 545 562 575V630Z" fill="{lit}"/>'); A(hills(645, 26, near))
        for x in (45, 105, 985, 1045): A(pine(x, 672, 165, near))
    elif name == "airport":
        A(ridge(r, 580, 90, 150, far)); A(f'<rect y="575" width="{W}" height="130" fill="{near}"/>')
        for x in range(20, W, 130): A(f'<rect x="{x}" y="650" width="72" height="8" fill="{lit}"/>')
        for x in (40, 118, 196): A(tower(r, x, 580, 74, r.randint(70, 130), mid, lit))
        A(f'<path d="M880 580L892 400H928L940 580Z" fill="{mid}"/><path d="M858 350H962L946 402H874Z" fill="{lit}"/><rect x="850" y="338" width="120" height="14" fill="{near}"/>')
        A('<g transform="translate(520 470) rotate(-14)"><path d="M-230 4Q-225 -30 -170 -32H150Q225 -28 250 8Q220 36 150 36H-150Q-215 34 -230 4Z" fill="#fff"/><path d="M-215 -14L-262 -112H-226L-140 -30Z" fill="#D3202F"/><path d="M-150 36H150Q215 36 246 12Q120 22 -224 14Q-205 34 -150 36Z" fill="#D3202F"/><path d="M30 10L-90 128H-40L110 14Z" fill="#C9D3E3"/><path d="M40 -30L-20 -92H14L104 -32Z" fill="#DCE4EF"/><path d="M188 -20Q214 -14 224 -2H184Z" fill="#17305C"/>' + "".join(f'<circle cx="{x}" cy="-9" r="6.5" fill="#17305C"/>' for x in range(-130, 170, 25)) + '</g>')
    elif name == "campus":
        A(hills(590, 60, far)); A('<rect x="230" y="480" width="620" height="150" fill="#B4533C"/><path d="M215 484L255 435H825L865 484Z" fill="#5A2A26"/><rect x="430" y="440" width="220" height="190" fill="#F2E4CE"/><path d="M410 444L540 350L670 444Z" fill="#E2CDAE"/>')
        for x in (447, 497, 562, 612): A(f'<rect x="{x}" y="452" width="22" height="178" fill="#fff"/>')
        A(f'<rect x="522" y="545" width="36" height="85" fill="#5A2A26"/><rect x="505" y="300" width="70" height="62" fill="#B4533C"/><path d="M497 304L540 240L583 304Z" fill="#5A2A26"/><circle cx="540" cy="330" r="18" fill="#fff"/>')
        for x in (262, 318, 374, 684, 740, 796): A(f'<rect x="{x}" y="515" width="28" height="70" rx="4" fill="{lit}"/>')
        A(f'<path d="M0 640Q540 600 1080 640V{S}H0Z" fill="#3E7D4F"/><path d="M515 628H565L650 {S}H430Z" fill="#E9D9BC"/>')
        for x, h in ((80, 80), (170, 60), (920, 66), (1010, 86)): A(f'<rect x="{x-7}" y="560" width="14" height="90" fill="#5A3A2A"/><circle cx="{x}" cy="{560-h*.3}" r="{h}" fill="#D9672B"/><circle cx="{x+20}" cy="{535-h*.3}" r="{h*.6}" fill="#EE9140"/>')
    elif name == "office":
        x = -10
        while x < W: w = r.randint(70, 120); A(tower(r, x, 640, w, r.randint(130, 270), far if r.random() < .5 else mid, lit, .35)); x += w + 6
        A(f'<rect y="630" width="{W}" height="80" fill="{near}"/>')
        for x, sk, sh, hr in ((230, "#C98B62", "#D3202F", "#2B1B17"), (540, "#8A5A3C", "#F2B33D", "#1A1210"), (850, "#EBBE98", "#1F9A8A", "#6B3A20")):
            A(f'<path d="M{x-84} {S}V600Q{x-84} 545 {x-26} 540H{x+26}Q{x+84} 545 {x+84} 600V{S}Z" fill="{sh}"/><rect x="{x-17}" y="505" width="34" height="48" rx="14" fill="{sk}"/><circle cx="{x}" cy="478" r="46" fill="{sk}"/><path d="M{x-49} 482Q{x-54} 422 {x} 420Q{x+54} 422 {x+49} 482Q{x+34} 446 {x-10} 450Q{x-38} 452 {x-49} 482Z" fill="{hr}"/><path d="M{x-24} 542L{x} 574L{x+24} 542Z" fill="#fff"/>')
    elif name == "home":
        A(ridge(r, 580, 110, 150, far)); A(hills(610, 30, "#EAF3F8" if mood == "winter" else "#4C8A57"))
        for x, c, k in ((90, "#2F6E9E", 1), (420, "#D3202F", 1.12), (770, "#E0A23B", 1)):
            A(f'<g transform="translate({x} 645) scale({k})"><rect y="-130" width="210" height="130" fill="{c}"/><path d="M-18 -124L105 -225L228 -124Z" fill="{near}"/><rect x="150" y="-215" width="26" height="60" fill="{near}"/><rect x="84" y="-78" width="44" height="78" fill="#fff"/><rect x="20" y="-98" width="42" height="42" fill="{lit}"/><rect x="150" y="-98" width="42" height="42" fill="{lit}"/></g>')
        for x in (40, 355, 720, 1035): A(pine(x, 670, 170, near))
    else: raise ValueError(name)
    if mood == "winter": o += [f'<circle cx="{r.uniform(0,W):.0f}" cy="{r.uniform(0,S):.0f}" r="{r.uniform(2,5):.1f}" fill="#fff" opacity=".85"/>' for _ in range(120)]
    return "".join(o) + "</svg>"

def wrap(d, t, f, w):
    L, c = [], ""
    for k in t.split():
        n = (c + " " + k).strip()
        if d.textlength(n, font=f) <= w: c = n
        else: L.append(c); c = k
    return L + [c]

def make(out, brand, scene, mood, panel, place, label, title, highlight="", hero=None, points=(), source="", seed=None, cta=None, disc=None):
    name, c0, web, acc, d0 = BR[brand]; cta = cta or c0; disc = disc or d0; bg, ink, sub, hi = PANELS[panel]; hi = hi or acc
    if panel == "navy": hi = {"brandbuilders": "#FFB067", "chinook": "#E8C46E", "travels": "#E8C46E", "vrglobal": "#E8C46E", "constructions": "#D9B98F"}.get(brand, hi)
    im = Image.new("RGB", (W, H), bg)
    im.paste(Image.open(io.BytesIO(cairosvg.svg2png(scene_svg(scene, mood, seed or out).encode()))).convert("RGB"), (0, 0))
    ov = Image.new("L", (1, S)); ov.putdata([int(125 * max(0, 1 - y / 470)) for y in range(S)])
    im.paste(Image.new("RGB", (W, S), "#050B1E"), (0, 0), ov.resize((W, S)))
    d = ImageDraw.Draw(im); M = 64
    d.rounded_rectangle([0, S - 44, W, H + 60], 44, fill=bg)
    f = F(24); w = d.textlength(name, font=f); lg = 54 if brand in ("immigration", "academy") else 0
    d.rounded_rectangle([M, 46, M + w + 48 + lg, 116], 35, fill="#fff"); d.text((M + 24 + lg, 81), name, font=f, fill="#14204A", anchor="lm")
    if lg: im.paste(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cards", "cg-symbol.png")).convert("RGB").resize((51, 50), Image.LANCZOS), (M + 18, 56))
    f = F(24); w = d.textlength(place, font=f)
    assert w < 330, "place too long"; d.rounded_rectangle([W - M - w - 48, 46, W - M, 116], 35, fill=acc); d.text((W - M - 24, 81), place, font=f, fill="#fff", anchor="rm")
    if hero:
        s = 190
        while d.textlength(hero[0], font=F(s)) > W - 2 * M: s -= 6
        d.text((M - 6, 226), hero[0], font=F(s), fill="#fff", anchor="lm")
        assert d.textlength(hero[1], font=F(36, "Medium")) <= W - 2 * M, "hero label too long"
        d.text((M, 226 + s * .5 + 28), hero[1], font=F(36, "Medium"), fill="#fff", anchor="lm")
    bottom = H - 170
    def body(y, s, ps, draw):
        if draw: d.text((M, y), label.upper(), font=F(25), fill=hi)
        y += 44; f = F(s); hw = [k.strip(".,:") for k in highlight.split()]; tw = title.split(); start = -1
        for i in range(len(tw) - len(hw) + 1):
            if hw and [k.strip(".,:") for k in tw[i:i + len(hw)]] == hw: start = i; break
        n = 0
        for ln in wrap(d, title, f, W - 2 * M):
            x = M
            for k in ln.split():
                if draw: d.text((x, y), k, font=f, fill=hi if start >= 0 and start <= n < start + len(hw) else ink)
                x += d.textlength(k + " ", font=f); n += 1
            y += int(s * 1.17)
        y += 20
        for p in points[:4]:
            if draw: d.rounded_rectangle([M, y + ps * .42, M + 16, y + ps * .42 + 16], 4, fill=hi)
            for ln in wrap(d, p, F(ps, "Medium"), W - 2 * M - 40):
                if draw: d.text((M + 40, y), ln, font=F(ps, "Medium"), fill=ink)
                y += int(ps * 1.38)
            y += 10
        return y
    for s, ps in ((68, 34), (62, 33), (56, 32), (52, 30), (48, 29)):
        h = body(0, s, ps, False); room = bottom - S - 8
        if h <= room: break
    assert h <= room, "text too long: shorten title/points"
    body(S - 8 + (room - h) // 2, s, ps, True)
    d.rounded_rectangle([M, bottom, W - M, bottom + 78], 39, fill="#fff" if panel == "red" else acc)
    c = acc if panel == "red" else "#fff"
    d.text((M + 36, bottom + 40), cta, font=F(29), fill=c, anchor="lm"); d.text((W - M - 36, bottom + 40), web, font=F(26, "Medium"), fill=c, anchor="rm")
    for i, t in enumerate((source, disc)): d.text((M, bottom + 104 + i * 28), t, font=F(19, "Regular"), fill=sub, anchor="lm")
    im.save(out, "JPEG", quality=92)
