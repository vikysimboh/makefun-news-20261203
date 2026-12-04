#!/usr/bin/env python3
"""Build the 3 December 2026 world-news front page (1024x1024 PNG).

Deterministic: fixed fonts, fixed layout, no timestamps, no randomness.
Headlines below are written fresh for this image.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 232)
INK = (17, 17, 17)
MUTED = (90, 84, 70)
RED = (166, 25, 46)
BLUE = (31, 58, 95)
RULE = (120, 112, 96)
LIGHT = (226, 219, 200)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_text(draw, text, fnt, max_w):
    """Return (font, text) shrunk/truncated so it fits max_w on one line."""
    size = fnt.size
    while size > 9:
        f = font(fnt.path, size) if hasattr(fnt, "path") else fnt
        if draw.textlength(text, font=f) <= max_w:
            return f, text
        size -= 1
    f = font(SANS_B, 9)
    while draw.textlength(text + "...", font=f) > max_w and len(text) > 10:
        text = text[:-1]
    return f, text + "..."


def wrap(draw, text, fnt, max_w, max_lines=2):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and words:
        # truncate last line with ellipsis if text remains
        joined = " ".join(lines)
        if len(joined) < len(text):
            while lines and draw.textlength(lines[-1] + "...", font=fnt) > max_w:
                lines[-1] = lines[-1][:-1]
            lines[-1] += "..."
    return lines


# --- Top three stories (hero) -------------------------------------------
HERO = [
    ("1", "Missile smashes Kyiv mall; four dead",
     "Obolon shopping centre hit on the third straight day of daytime strikes on the Ukrainian capital."),
    ("2", "Nvidia chief admits chips reached China",
     "Jensen Huang grilled for hours in the Senate over smuggled chips and an affair with an alleged spy."),
    ("3", "US warns: switch to quantum-proof codes",
     "NSA says AI can now crack old encryption; bitcoin plunges to about $52,000, its lowest since 2024."),
]

# --- Body stories: (region, headline, deck) ------------------------------
# Regions in order; 37 stories here + 3 hero = 40 in total.
BODY = [
    ("EUROPE", "Cargo ships 'carrying arms' hit off Odesa",
     "Moscow says it struck two vessels bringing weapons to Ukraine in the Black Sea."),
    ("EUROPE", "Berlin summons envoy over embassy blast",
     "Germany protests after its Kyiv embassy is damaged in the Russian bombardment."),
    ("EUROPE", "EU tightens visas for Russian visitors",
     "Ministers agree tougher checks for Russians seeking entry to the Schengen area."),
    ("EUROPE", "London and Paris dismiss 'fake' call row",
     "Britain and France reject a purported Macron-Burnham talk on Kaliningrad; envoys summoned."),
    ("MIDDLE EAST", "Tanker hits mine leaving Hormuz, burns",
     "Iran's Revolutionary Guard says the vessel tried to slip out by the southern route."),
    ("MIDDLE EAST", "US cuts bank's dollar access over Iran",
     "Treasury severs United Bank's UAE branches from US banking over sanctions evasion."),
    ("MIDDLE EAST", "Eisenkot's path to top job reopens",
     "Allied MPs break ranks, reviving the ex-general's bid to oust Netanyahu."),
    ("MIDDLE EAST", "Israel razes six settler outposts",
     "Rare large operation against settler violence; Arrow-4 defence test succeeds."),
    ("MIDDLE EAST", "Pope condemns church arson in West Bank",
     "Leo calls settler attacks on Palestinian Christian churches 'racist'."),
    ("MIDDLE EAST", "Storms swamp 20,000 Gaza tents",
     "Winter rain floods shelters across the Strip as displaced families shiver."),
    ("MIDDLE EAST", "Gaza force 'could deploy in 60 days'",
     "Multinational stabilisation mission edges closer under the new agreement."),
    ("MIDDLE EAST", "Missile debris falls on Riyadh",
     "Houthi attack reaches the Saudi capital; four Syrian officers killed in the kingdom."),
    ("MIDDLE EAST", "Beirut street battles into day three",
     "Clashes grind on as Gaza hospitals warn they have only days of fuel left."),
    ("NORTH AMERICA", "Senate moves to subpoena Lutnick",
     "Commerce chief to face questions on 17 December over chips reaching China."),
    ("NORTH AMERICA", "Congress votes to free Epstein files",
     "Lawmakers approve releasing more documents from the Epstein investigation."),
    ("NORTH AMERICA", "Top court split on assault-weapon bans",
     "US Supreme Court justices appear divided over state bans."),
    ("NORTH AMERICA", "Jobless claims hit 57-year low",
     "Weekly claims fall to 181,000; services PMI jumps to 55.8, best since February."),
    ("NORTH AMERICA", "Salesforce sinks after results",
     "Shares drop about 9% as the software giant warns on currency gains."),
    ("NORTH AMERICA", "Dow's winning run ends at seven",
     "Stocks end mixed; Nasdaq edges up, gold nears $3,800 an ounce."),
    ("ASIA-PACIFIC", "Papua toll climbs to ten after riots",
     "Unrest flares over a rumour that 18 students were killed on Sulawesi."),
    ("ASIA-PACIFIC", "Hong Kong logs hottest December day",
     "City records its warmest December day in more than a century."),
    ("ASIA-PACIFIC", "Google unveils Gemini 4 Live",
     "New real-time AI is said to run three times faster; Chinese labs rush to copy it."),
    ("ASIA-PACIFIC", "Nikkei jumps as yen wobbles",
     "Tokyo shares climb 1.6% to 61,610; finance chiefs plan a video call on the yen."),
    ("ASIA-PACIFIC", "Uzbekistan courts $14bn in tech deals",
     "Mirziyoyev pitches an AI institute and a data park in Nukus to investors."),
    ("ASIA-PACIFIC", "Sindarov holds chess lead at 5-3",
     "Games seven and eight drawn in Geneva as Gukesh chases the Uzbek grandmaster."),
    ("ASIA-PACIFIC", "First manta nursery found in Maldives",
     "Researchers confirm Maamunagau Lagoon as a breeding ground for reef mantas."),
    ("ASIA-PACIFIC", "Robot cracks cube in 0.081 seconds",
     "Mitsubishi Electric machine sets a new world record."),
    ("AFRICA", "Ethiopia votes to switch to presidency",
     "Parliament backs a presidential system, clearing Abiy's path to the top office."),
    ("AFRICA", "Drone hits UN guesthouse in Darfur",
     "Strike on Nyala compound; seven displaced civilians killed in Blue Nile."),
    ("AFRICA", "Hakimi and Chawinga take top honours",
     "CAF crowns Africa's best footballers at the Lagos awards."),
    ("LATIN AMERICA", "Salvadoran troops retake Haitian town",
     "Forces secure a power plant and coastguard base in gang-held Carrefour."),
    ("LATIN AMERICA", "France to repay Haiti's 1825 debt",
     "National Assembly approves restitution of the independence indemnity."),
    ("LATIN AMERICA", "Gonzalez returns from exile",
     "Venezuelan opposition figure Edmundo Gonzalez comes home."),
    ("LATIN AMERICA", "Boca lift Copa Argentina 3-0",
     "Platense beaten in the final — Boca's third trophy in under a month."),
    ("THE WORLD", "Strongest El Nino ever set to peak",
     "UN weather agency says the record event will crest in December or January."),
    ("THE WORLD", "Nepal confirms 3,915 flood deaths",
     "August Himalayan floods toll finalised: 3,292 Nepalis and 623 foreigners."),
    ("THE WORLD", "Bad Bunny tops Wrapped a fifth time",
     "Spotify names him its most-streamed artist of 2026 — a record fifth No. 1."),
]

REGIONS = ["EUROPE", "MIDDLE EAST", "NORTH AMERICA", "ASIA-PACIFIC",
           "AFRICA", "LATIN AMERICA", "THE WORLD"]


def draw_globe(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=2)
    draw.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
                 outline=BLUE, width=1)
    draw.line([cx - r, cy, cx + r, cy], fill=BLUE, width=1)
    draw.arc([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55],
             0, 360, fill=BLUE, width=1)
    draw.arc([cx - r, cy - r * 0.85, cx + r, cy - r * 0.15],
             180, 360, fill=BLUE, width=1)
    draw.arc([cx - r, cy + r * 0.15, cx + r, cy + r * 0.85],
             0, 180, fill=BLUE, width=1)


def build(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 26  # margin

    # ---- Masthead ----
    d.line([mx, 14, W - mx, 14], fill=INK, width=3)
    d.line([mx, 18, W - mx, 18], fill=INK, width=1)
    draw_globe(d, W - mx - 26, 52, 22)
    title_f = font(SERIF_B, 46)
    d.text((mx + 4, 24), "THE WORLD TODAY", font=title_f, fill=INK)
    sub_f = font(SANS_B, 13)
    d.text((mx + 6, 82), "THURSDAY, 3 DECEMBER 2026  •  ONE DAY, FORTY STORIES, SEVEN REGIONS",
           font=sub_f, fill=RED)
    d.line([mx, 104, W - mx, 104], fill=INK, width=2)
    tag_f = font(SERIF, 12)
    d.text((mx + 6, 110),
           "Politics  •  Conflict  •  Tech  •  Markets  •  Sport  •  Science  •  Culture  •  Climate  •  Law  •  Diplomacy  •  Health  •  Energy",
           font=tag_f, fill=MUTED)

    # ---- Hero: top three ----
    y = 138
    lab_f = font(SANS_B, 11)
    d.text((mx, y), "TOP OF THE DAY", font=lab_f, fill=INK)
    d.line([mx + 108, y + 7, W - mx, y + 7], fill=RULE, width=1)
    y += 20
    col_w = (W - 2 * mx - 2 * 14) // 3
    hero_h = 118
    d.rectangle([mx, y, W - mx, y + hero_h], outline=RULE, width=1)
    for i, (num, head, deck) in enumerate(HERO):
        x0 = mx + i * (col_w + 14)
        if i:
            d.line([x0 - 7, y + 8, x0 - 7, y + hero_h - 8], fill=LIGHT, width=1)
        num_f = font(SERIF_B, 26)
        d.text((x0 + 8, y + 6), num, font=num_f, fill=RED)
        hf = font(SANS_B, 15)
        lines = wrap(d, head, hf, col_w - 16, max_lines=2)
        ty = y + 38
        for ln in lines:
            d.text((x0 + 8, ty), ln, font=hf, fill=INK)
            ty += 18
        df = font(SANS, 11)
        dlines = wrap(d, deck, df, col_w - 16, max_lines=3)
        ty += 2
        for ln in dlines:
            d.text((x0 + 8, ty), ln, font=df, fill=MUTED)
            ty += 14
    y += hero_h + 12

    # ---- Body: sections, two columns ----
    col_w = (W - 2 * mx - 16) // 2
    row_h = 27
    sec_f = font(SANS_B, 11)
    head_f = font(SANS_B, 12)
    deck_f = font(SANS, 10)
    for region in REGIONS:
        stories = [(h, dk) for (r, h, dk) in BODY if r == region]
        if not stories:
            continue
        # section header
        d.rectangle([mx, y + 2, mx + 8, y + 16], fill=BLUE)
        d.text((mx + 14, y), region, font=sec_f, fill=BLUE)
        d.text((W - mx - 30, y), "%d" % len(stories), font=sec_f, fill=MUTED)
        d.line([mx, y + 19, W - mx, y + 19], fill=RULE, width=1)
        y += 22
        # stories in pairs
        for i in range(0, len(stories), 2):
            for j, (h, dk) in enumerate(stories[i:i + 2]):
                x0 = mx + j * (col_w + 16)
                hf, ht = fit_text(d, h, head_f, col_w)
                d.text((x0, y), ht, font=hf, fill=INK)
                dt = dk
                while d.textlength(dt, font=deck_f) > col_w and len(dt) > 10:
                    dt = dt[:-1]
                if dt != dk:
                    dt = dt.rstrip(" ,;:.") + "..."
                d.text((x0, y + 14), dt, font=deck_f, fill=MUTED)
            y += row_h
        y += 0

    # ---- Footer ----
    d.line([mx, 1002, W - mx, 1002], fill=INK, width=1)
    foot_f = font(SANS, 9)
    d.text((mx, 1007),
           "All events reported on Thursday 3 December 2026  •  Sources: Reuters, AP, AFP, USA Today, Investopedia, WMO and others",
           font=foot_f, fill=MUTED)
    return img


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img = build(os.path.join(out, "entry.png"))
    img.save(os.path.join(out, "entry.png"), format="PNG", optimize=True)


if __name__ == "__main__":
    main()
