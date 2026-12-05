from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
SIZE = 1024
SCALE = 3
MARGIN = 24
PAPER = "#f7f2e7"
INK = "#14332b"
COPPER = "#b5651d"
RED = "#9b2226"
SEA = "#5b7186"
RULE = "#b8bcaa"
PALE = "#e8e8d9"
WHITE = "#fffdf6"


@dataclass(frozen=True)
class Story:
    number: int
    region: str
    field: str
    headline: str
    deck: str = ""


STORIES = (
    Story(
        1, "ASIA", "War & security",
        "Militants storm Pakistan mine; eight killed, hostages seized",
        "Gunmen hit the Reko Diq copper-gold mine in Balochistan; three of the dead are foreigners and Australians and South Africans are among the hostages.",
    ),
    Story(
        2, "ASIA", "Disaster", "Tunnel fire in China kills 26",
        "A lorry fire in a Fujian highway tunnel fills it with smoke on Friday evening; the toll is reported on Saturday.",
    ),
    Story(
        3, "MIDDLE EAST", "War & security", "US jet down over the Strait of Hormuz",
        "An F-16 crashes on Friday; its pilot is picked up by a US drone boat off Oman, 'in great shape'.",
    ),
    Story(
        4, "AMERICAS", "Politics", "Waltz goes from Signalgate to the podium",
        "Trump names UN ambassador Mike Waltz his new White House press secretary from 1 January.",
    ),
    Story(
        5, "AMERICAS", "Justice", "Firing squad for the Fort Hood gunman",
        "Nidal Hasan faces execution on Saturday, the first US military firing squad since 1945.",
    ),
    Story(
        6, "AFRICA", "Politics", "Gambia votes, marbles in drums",
        "Barrow seeks a third term as 1.1 million voters drop marbles for seven candidates; results due Sunday.",
    ),
    Story(
        7, "WORLD", "Science", "China samples an asteroid",
        "Tianwen-2 touches Kamo'oalewa, the smallest body ever sampled; its cargo returns in 2027.",
    ),
    Story(
        8, "AFRICA", "Health", "A $40 shot that stops HIV",
        "Generic lenacapavir, nearly 100% effective, reaches Zambia; 180,000 people dosed this year.",
    ),
    Story(
        9, "AMERICAS", "Markets & business", "'I do not recall', 250 times",
        "Nvidia's Jensen Huang stonewalls Congress; shares slide and US markets fall with them.",
    ),
    Story(10, "EUROPE", "War & security", "MI6 chief Blaise Metreweli accuses Russia of sabotage, assassinations and cyber attacks."),
    Story(11, "AMERICAS", "Politics", "Trump renames California's San Bernardino National Forest and a peak after actor John Wayne."),
    Story(12, "MIDDLE EAST", "War & security", "Riyadh announces a stepped-up military response to Houthi attacks; a tanker burns near Fujairah."),
    Story(13, "WORLD", "Sport", "Isack Hadjar takes his first Formula 1 pole, in Abu Dhabi."),
    Story(14, "AMERICAS", "Justice", "Trump pardons jazz legend Billie Holiday, 70 years after her death, over a 1947 drugs charge."),
    Story(15, "EUROPE", "Justice", "Twenty-one more infant remains are found at the former mother-and-baby home in Tuam, Ireland."),
    Story(16, "EUROPE", "Tech", "Billionaire Jaan Tallinn warns: keep AI under human control or risk extinction."),
    Story(17, "WORLD", "Tech", "Cognition raises over $3 billion at a $78 billion value; Alibaba opens Qwen4 and Google ships MedGemma 2."),
    Story(18, "MIDDLE EAST", "Politics", "Syria's al-Sharaa tells the Doha Forum of plans to bring home millions of displaced Syrians."),
    Story(19, "MIDDLE EAST", "Unrest", "Gaza's hospitals warn their fuel is nearly gone as floods swamp the tent camps."),
    Story(20, "AMERICAS", "Politics", "Trump renews his call for a $1.5 trillion US defence budget."),
    Story(21, "EUROPE", "Politics", "Belgium's De Wever calls fresh coalition talks for Monday to head off a government collapse."),
    Story(22, "EUROPE", "Politics", "Germany's AfD seeks its first state premier, in Saxony-Anhalt."),
    Story(23, "AMERICAS", "Politics", "Canada's Mark Carney is reported set to receive the Charlemagne Prize."),
    Story(24, "AMERICAS", "Disaster", "A weekend storm threatens tornadoes in the US South and heavy snow in the Rockies."),
    Story(25, "AFRICA", "Disaster", "At least 23 migrants, including four children, die off the coast of Tunisia."),
    Story(26, "ASIA", "Society", "A Malang schoolboy's death exposes the scale of bullying in Indonesian schools."),
    Story(27, "AMERICAS", "Markets & business", "The OECD cuts Argentina's 2026 growth forecast to 0.8%."),
    Story(28, "WORLD", "Science", "World Soil Day: the 2026 theme is tackling soil compaction to boost food production."),
    Story(29, "EUROPE", "Sport", "Manchester United's game at Coventry kicks off 95 minutes late after a fan blockade."),
    Story(30, "AMERICAS", "Politics", "Cuba's Diaz-Canel condemns the leaflet plane over Havana as an airspace violation."),
    Story(31, "WORLD", "Politics", "The nuclear weapons ban treaty's first review ends, reaffirming elimination as the only guarantee."),
    Story(32, "AMERICAS", "Politics", "Senator Warren presses Congress to cut funding for a war with Iran."),
    Story(33, "MIDDLE EAST", "Culture", "Saudi Arabia approves the world's first purple gold coin, marking 300 years of the Saudi state."),
    Story(34, "ASIA", "Culture", "India's sand artist Sudarsan Pattnaik is chosen for a Swiss Lifetime Achievement Award."),
    Story(35, "ASIA", "War & security", "India's INS Dega base is to host Rafale Marine fighter jets."),
    Story(36, "ASIA", "Politics", "Gyal Lo wins the 2026 Asia Democracy Award."),
)

REGIONS = ("ASIA", "MIDDLE EAST", "EUROPE", "AMERICAS", "AFRICA", "WORLD")
FIELDS = (
    "Disaster", "Politics", "War & security", "Justice", "Markets & business",
    "Tech", "Science", "Health", "Sport", "Culture", "Society", "Unrest",
)
EXPECTED_REGIONS = (6, 5, 6, 11, 3, 5)
EXPECTED_FIELDS = (3, 12, 5, 3, 2, 2, 2, 1, 2, 2, 1, 1)
LEAD_BULLETS = (
    "The attack on the remote desert mine, run by Canada's Barrick, left 14 people wounded; a rescue effort was under way on Saturday.",
    "The mine is one of the world's largest undeveloped copper-gold deposits, long a target in Balochistan's separatist insurgency.",
    "The dead include three foreign workers; the hostages seized include Australians and South Africans.",
)
NUMBERS = (
    ("8", "killed in the Reko Diq mine attack"),
    ("26", "dead in the Fujian tunnel fire"),
    ("1.1M", "Gambians registered to vote"),
    ("$78B", "Cognition's new valuation"),
    ("250+", "times Huang said 'I do not recall'"),
    ("21", "more infant remains found in Tuam"),
)
PINS = (
    (1, "Reko Diq", 62.05, 29.14, 244, 62),
    (2, "Fujian", 118.3, 26.1, 302, 73),
    (3, "Strait of Hormuz", 56.5, 26.5, 231, 83),
    (4, "Washington", -77.04, 38.91, 96, 46),
    (5, "Fort Hood TX", -97.77, 31.14, 75, 72),
    (6, "Banjul", -16.58, 13.45, 165, 98),
    (7, "Abu Dhabi", 54.37, 24.45, 254, 105),
    (8, "London", -0.12, 51.5, 182, 35),
    (9, "Havana", -82.37, 23.11, 110, 94),
    (10, "Lusaka", 28.28, -15.42, 212, 134),
)
DATE_CHECK = (
    "DATE CHECK — Every item on this page happened, or was first reported, on Saturday 5 December 2026. "
    "Nothing here is from an earlier day. Sources: BBC, Reuters, AP, The Hindu, Chess.com, FIDE."
)


@lru_cache(maxsize=None)
def font(face, size):
    choices = {
        "masthead": ("noto/NotoSerifDisplay-Black.ttf", "dejavu/DejaVuSerif-Bold.ttf"),
        "headline": ("noto/NotoSerifDisplay-Bold.ttf", "dejavu/DejaVuSerif-Bold.ttf"),
        "compact_headline": ("noto/NotoSerifDisplay-CondensedBold.ttf", "dejavu/DejaVuSerif-Bold.ttf"),
        "body": ("noto/NotoSans-Condensed.ttf", "dejavu/DejaVuSans.ttf"),
        "bold": ("noto/NotoSans-CondensedBold.ttf", "dejavu/DejaVuSans-Bold.ttf"),
        "brief": ("noto/NotoSans-ExtraCondensed.ttf", "dejavu/DejaVuSans.ttf"),
        "brief_bold": ("noto/NotoSans-ExtraCondensedBold.ttf", "dejavu/DejaVuSans-Bold.ttf"),
    }
    if size < 11:
        raise ValueError("All type must be at least 11 px")
    for relative in choices[face]:
        path = Path("/usr/share/fonts/truetype") / relative
        if path.is_file():
            return ImageFont.truetype(str(path), round(size * SCALE))
    raise FileNotFoundError(f"No usable font for {face}")


def width(text, face, size):
    return font(face, size).getlength(text) / SCALE


def wrap(text, face, size, maximum):
    lines = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}" if current else word
        if width(candidate, face, size) <= maximum:
            current = candidate
        else:
            if not current or width(word, face, size) > maximum:
                raise ValueError(f"Unbreakable word: {word}")
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Page:
    def __init__(self):
        self.image = Image.new("RGB", (SIZE * SCALE, SIZE * SCALE), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.text_boxes = []
        self.story_numbers = []

    def rectangle(self, box, fill, outline=None, thickness=1):
        self.draw.rectangle(
            tuple(round(value * SCALE) for value in box),
            fill=fill, outline=outline, width=round(thickness * SCALE),
        )

    def line(self, points, fill=RULE, thickness=0.6):
        self.draw.line(
            [(round(left * SCALE), round(top * SCALE)) for left, top in points],
            fill=fill, width=max(1, round(thickness * SCALE)),
        )

    def ellipse(self, box, fill, outline=None, thickness=1):
        self.draw.ellipse(
            tuple(round(value * SCALE) for value in box),
            fill=fill, outline=outline, width=round(thickness * SCALE),
        )

    def polygon(self, points, fill):
        self.draw.polygon(
            [(round(left * SCALE), round(top * SCALE)) for left, top in points], fill=fill,
        )

    def text(self, left, top, text, face="body", size=11, fill=INK, maximum=None):
        chosen = font(face, size)
        position = (round(left * SCALE), round(top * SCALE))
        bounds = self.draw.textbbox(position, text, font=chosen, anchor="lt")
        actual = tuple(value / SCALE for value in bounds)
        if maximum is not None and actual[2] > left + maximum + 0.5:
            raise ValueError(f"Text exceeds its column: {text}")
        if actual[0] < 20 or actual[1] < 20 or actual[2] > 1004 or actual[3] > 1004:
            raise ValueError(f"Text outside the page frame: {text} {actual}")
        for previous, previous_text in self.text_boxes:
            horizontal = min(actual[2], previous[2]) - max(actual[0], previous[0])
            vertical = min(actual[3], previous[3]) - max(actual[1], previous[1])
            if horizontal > 0.5 and vertical > 0.5:
                raise ValueError(f"Overlapping text: {text!r} and {previous_text!r}")
        self.draw.text(position, text, font=chosen, fill=fill, anchor="lt")
        self.text_boxes.append((actual, text))
        return actual[3]

    def centered(self, left, right, top, text, face="body", size=11, fill=INK):
        return self.text((left + right - width(text, face, size)) / 2, top, text, face, size, fill)

    def paragraph(self, left, top, text, maximum, face="body", size=11, leading=13, bottom=None):
        lines = wrap(text, face, size, maximum)
        last = top
        for index, content in enumerate(lines):
            last = self.text(left, top + index * leading, content, face, size, maximum=maximum)
        if bottom is not None and last > bottom:
            raise ValueError(f"Paragraph overflows by {last - bottom:.2f}px: {text}")
        return top + len(lines) * leading

    def story(self, number):
        self.story_numbers.append(number)


def draw_counts(page):
    regions = Counter(story.region for story in STORIES)
    fields = Counter(story.field for story in STORIES)
    assert tuple(regions[name] for name in REGIONS) == EXPECTED_REGIONS
    assert tuple(fields[name] for name in FIELDS) == EXPECTED_FIELDS
    assert sum(regions.values()) == sum(fields.values()) == 36
    chip_width = (SIZE - 2 * MARGIN) / len(REGIONS)
    for index, name in enumerate(REGIONS):
        left = MARGIN + index * chip_width
        if index:
            page.line([(left, 136), (left, 151)])
        page.centered(left, left + chip_width, 138, f"{name} {regions[name]}", "bold", 12)
    labels = [f"{name} {fields[name]}" for name in FIELDS]
    lengths = [width(label, "body", 11) for label in labels]
    gap = (SIZE - 2 * MARGIN - sum(lengths)) / (len(labels) - 1)
    assert gap > 6
    left = MARGIN
    for index, label in enumerate(labels):
        page.text(left, 159, label, size=11)
        if index < len(labels) - 1:
            page.ellipse((left + lengths[index] + gap / 2 - 1, 163, left + lengths[index] + gap / 2 + 1, 165), COPPER)
        left += lengths[index] + gap
    page.line([(MARGIN, 175), (SIZE - MARGIN, 175)], INK, 1)
    return regions, fields


def draw_masthead(page):
    page.text(MARGIN, 23, "LATE EDITION · ALL THE NEWS OF ONE DAY ON ONE PAGE", "bold", 11)
    serial = "No. 2026-339"
    page.text(SIZE - MARGIN - width(serial, "body", 11), 23, serial)
    page.line([(MARGIN, 37), (SIZE - MARGIN, 37)], INK, 0.8)
    page.centered(MARGIN, SIZE - MARGIN, 42, "THE SATURDAY GLOBE", "masthead", 77)
    page.rectangle((MARGIN, 106, SIZE - MARGIN, 131), INK)
    page.centered(
        MARGIN, SIZE - MARGIN, 109,
        "SATURDAY, 5 DECEMBER 2026 — 36 STORIES · 7 REGIONS · ONE PAGE",
        "bold", 22, WHITE,
    )


def draw_lead(page):
    page.story(1)
    page.rectangle((MARGIN, 182, MARGIN + 17, 196), RED)
    page.centered(MARGIN, MARGIN + 17, 183, "1", "bold", 11, WHITE)
    page.text(MARGIN + 24, 183, "ASIA · WAR — THE LEAD", "bold", 11, RED)
    page.text(MARGIN, 200, STORIES[0].headline, "headline", 32, maximum=SIZE - 2 * MARGIN)
    page.text(MARGIN, 238, STORIES[0].deck, "body", 14, maximum=SIZE - 2 * MARGIN)
    photo_box = (MARGIN, 262, 490, 390)
    with Image.open(ROOT / "hero.png") as source:
        photograph = ImageOps.fit(
            source.convert("RGB"),
            (round((photo_box[2] - photo_box[0]) * SCALE), round((photo_box[3] - photo_box[1]) * SCALE)),
            method=Image.Resampling.LANCZOS, centering=(0.5, 0.19),
        )
    page.image.paste(photograph, (photo_box[0] * SCALE, photo_box[1] * SCALE))
    page.rectangle((MARGIN + 7, 370, MARGIN + 160, 385), INK)
    page.text(MARGIN + 12, 372, "REKO DIQ · AI ILLUSTRATION", "bold", 11, WHITE)
    text_left = 509
    text_width = SIZE - MARGIN - text_left - 12
    top = 263
    for bullet in LEAD_BULLETS:
        page.ellipse((text_left, top + 4, text_left + 4, top + 8), COPPER)
        top = page.paragraph(text_left + 12, top, bullet, text_width, size=14, leading=16, bottom=390) + 5
    page.line([(MARGIN, 398), (SIZE - MARGIN, 398)], INK, 1)


def draw_illustration(page, number, left, top, cell_width, height):
    artwork = Image.new("RGB", (round(cell_width * SCALE), round(height * SCALE)), PAPER)
    painter = ImageDraw.Draw(artwork)

    def point(horizontal, vertical):
        return round(horizontal * cell_width / 232 * SCALE), round(vertical * height / 32 * SCALE)

    def rectangle(box, fill):
        start = point(box[0], box[1])
        finish = point(box[2], box[3])
        painter.rectangle((*start, *finish), fill=fill)

    def ellipse(box, fill):
        start = point(box[0], box[1])
        finish = point(box[2], box[3])
        painter.ellipse((*start, *finish), fill=fill)

    def polygon(points, fill):
        painter.polygon([point(horizontal, vertical) for horizontal, vertical in points], fill=fill)

    def line(points, fill, thickness=1):
        painter.line(
            [point(horizontal, vertical) for horizontal, vertical in points],
            fill=fill, width=max(1, round(thickness * SCALE)),
        )

    if number == 2:
        rectangle((0, 0, 232, 32), "#d5b998")
        polygon([(0, 32), (25, 8), (87, 2), (148, 9), (181, 32)], "#6c7168")
        ellipse((53, 3, 171, 69), INK)
        rectangle((49, 23, 174, 32), INK)
        rectangle((85, 18, 129, 28), "#e7d3a3")
        rectangle((129, 21, 146, 28), COPPER)
        ellipse((91, 25, 98, 32), "#353d36")
        ellipse((131, 25, 138, 32), "#353d36")
        polygon([(132, 24), (124, 14), (133, 17), (138, 8), (147, 24)], "#db5a32")
        polygon([(138, 24), (135, 16), (142, 14), (143, 23)], "#f1bf57")
        ellipse((143, 0, 169, 19), "#94958b")
        ellipse((161, -3, 190, 12), "#94958b")
        rectangle((0, 0, 232, 1), "#d5b998")
    elif number == 3:
        rectangle((0, 0, 232, 32), "#c7d9d8")
        rectangle((0, 20, 232, 32), SEA)
        polygon([(151, 20), (185, 10), (210, 14), (232, 11), (232, 20)], "#b9a07c")
        polygon([(46, 10), (106, 9), (132, 4), (109, 12), (95, 21), (90, 13), (45, 14), (31, 6)], INK)
        line([(135, 13), (148, 18), (154, 24)], COPPER, 1.2)
        polygon([(148, 26), (185, 26), (179, 31), (154, 31)], WHITE)
        rectangle((162, 22, 170, 26), COPPER)
        line([(15, 26), (40, 26)], "#9cb0ba")
        line([(68, 29), (109, 29)], "#9cb0ba")
    elif number == 4:
        rectangle((0, 0, 232, 32), "#d5e0dc")
        rectangle((80, 12, 154, 30), WHITE)
        polygon([(69, 12), (117, 2), (165, 12)], WHITE)
        for column in range(5):
            rectangle((86 + column * 13, 15, 90 + column * 13, 28), "#b7c9c2")
        rectangle((15, 3, 20, 31), COPPER)
        rectangle((20, 4, 46, 17), WHITE)
        for stripe in range(4):
            rectangle((20, 4 + stripe * 4, 46, 5 + stripe * 4), RED)
        rectangle((20, 4, 31, 11), SEA)
        ellipse((177, 3, 187, 13), INK)
        polygon([(174, 16), (190, 16), (196, 26), (168, 26)], INK)
        polygon([(164, 22), (200, 22), (197, 32), (167, 32)], COPPER)
        line([(184, 22), (187, 15)], INK)
        ellipse((185, 13, 190, 17), INK)
    elif number == 5:
        rectangle((0, 0, 232, 32), "#ddd3c7")
        rectangle((0, 27, 232, 32), "#b8ad9e")
        rectangle((83, 0, 89, 32), "#a89e90")
        rectangle((129, 0, 135, 32), "#a89e90")
        rectangle((80, 1, 139, 4), "#a89e90")
        ellipse((103, 5, 115, 16), INK)
        polygon([(102, 17), (115, 17), (120, 28), (98, 28)], INK)
        line([(93, 30), (125, 30)], COPPER, 1.5)
        for guard_left in (32, 184):
            ellipse((guard_left, 7, guard_left + 8, 15), INK)
            rectangle((guard_left - 2, 16, guard_left + 10, 29), INK)
            line([(guard_left + 4, 19), (guard_left + 20, 19)], INK, 1.5)
    elif number == 6:
        rectangle((0, 0, 232, 32), "#dbe0be")
        for drum_left, colour in ((35, RED), (96, "#3c7181"), (157, "#4c7a46")):
            rectangle((drum_left, 14, drum_left + 39, 31), colour)
            ellipse((drum_left, 10, drum_left + 39, 19), colour)
            ellipse((drum_left + 12, 12, drum_left + 27, 16), INK)
            ellipse((drum_left + 14, 21, drum_left + 25, 30), WHITE)
        polygon([(104, 0), (117, 0), (122, 6), (115, 9), (108, 6)], "#bd8e63")
        ellipse((112, 8, 116, 12), WHITE)
        rectangle((0, 0, 17, 32), "#dbe0be")
    elif number == 7:
        rectangle((0, 0, 232, 32), "#233f4d")
        for star_left, star_top in ((17, 6), (62, 25), (107, 7), (186, 5), (217, 24)):
            ellipse((star_left, star_top, star_left + 1.5, star_top + 1.5), WHITE)
        polygon([(137, 6), (157, 2), (182, 11), (185, 23), (167, 32), (143, 28), (130, 18)], "#a99e87")
        ellipse((147, 10, 157, 18), "#797d70")
        ellipse((166, 19, 175, 26), "#797d70")
        rectangle((69, 10, 84, 22), "#e0c07a")
        rectangle((39, 11, 65, 20), "#6d9ba7")
        rectangle((88, 11, 114, 20), "#6d9ba7")
        line([(84, 17), (126, 18), (138, 22)], WHITE, 1.1)
        line([(49, 11), (49, 20)], INK)
        line([(100, 11), (100, 20)], INK)
    elif number == 8:
        rectangle((0, 0, 232, 32), "#d7e4d6")
        rectangle((30, 3, 75, 31), "#739681")
        rectangle((37, 11, 68, 25), WHITE)
        rectangle((48, 13, 57, 23), "#739681")
        rectangle((42, 16, 63, 20), "#739681")
        rectangle((37, 0, 68, 5), INK)
        polygon([(116, 4), (125, 0), (158, 26), (150, 32)], WHITE)
        polygon([(120, 7), (126, 5), (149, 24), (144, 27)], "#99bbc0")
        line([(154, 28), (170, 31)], INK, 1)
        line([(111, 1), (127, 1)], INK, 2)
        ellipse((186, 8, 211, 32), INK)
        polygon([(191, 20), (197, 26), (207, 14), (209, 16), (198, 29), (189, 22)], WHITE)
    elif number == 9:
        rectangle((0, 0, 232, 32), "#e4d7b6")
        ellipse((37, 2, 50, 15), INK)
        polygon([(33, 16), (52, 16), (59, 32), (26, 32)], INK)
        rectangle((60, 19, 93, 31), COPPER)
        line([(75, 19), (79, 12)], INK)
        ellipse((77, 11, 82, 15), INK)
        line([(114, 6), (114, 28), (218, 28)], "#b29d77", 0.7)
        line([(119, 8), (137, 14), (154, 11), (169, 21), (188, 19), (210, 29)], RED, 2)
        polygon([(202, 28), (212, 30), (210, 21)], RED)
    page.image.paste(artwork, (round(left * SCALE), round(top * SCALE)))


def draw_grid(page):
    gutter = 16
    cell_width = (SIZE - 2 * MARGIN - 3 * gutter) / 4
    row_height = 100
    for index, story in enumerate(STORIES[1:9]):
        column = index % 4
        row = index // 4
        left = MARGIN + column * (cell_width + gutter)
        top = 406 + row * row_height
        page.story(story.number)
        draw_illustration(page, story.number, left, top, cell_width, 18)
        field = {"War & security": "WAR", "Markets & business": "MARKETS"}.get(story.field, story.field.upper())
        page.text(left, top + 23, f"{story.number} · {story.region} · {field}", "bold", 11, COPPER, cell_width)
        headline_lines = wrap(story.headline, "compact_headline", 18, cell_width)
        if len(headline_lines) > 2:
            raise ValueError(f"Headline needs more than two lines: {story.headline}")
        if len(headline_lines) == 2:
            words = story.headline.split()
            alternatives = [
                [" ".join(words[:breakpoint]), " ".join(words[breakpoint:])]
                for breakpoint in range(1, len(words))
            ]
            alternatives = [lines for lines in alternatives if all(width(line, "compact_headline", 18) <= cell_width for line in lines)]
            headline_lines = min(alternatives, key=lambda lines: abs(width(lines[0], "compact_headline", 18) - width(lines[1], "compact_headline", 18)))
        for line_index, headline in enumerate(headline_lines):
            page.text(left, top + 36 + line_index * 18, headline, "compact_headline", 18, maximum=cell_width)
        deck_top = top + 36 + len(headline_lines) * 18 + 2
        page.paragraph(left, deck_top, story.deck, cell_width, "brief", 11, 11.5, bottom=top + row_height - 1)
        if column:
            page.line([(left - gutter / 2, top), (left - gutter / 2, top + row_height - 9)])
    page.line([(MARGIN, 505), (SIZE - MARGIN, 505)])
    page.line([(MARGIN, 608), (SIZE - MARGIN, 608)], INK, 1)


def draw_numbers(page):
    top = 615
    cell_width = (SIZE - 2 * MARGIN) / 6
    for index, (figure, label) in enumerate(NUMBERS):
        left = MARGIN + index * cell_width
        if index:
            page.line([(left, top), (left, top + 36)])
        page.centered(left, left + cell_width, top - 1, figure, "headline", 24, COPPER)
        lines = wrap(label, "brief", 11, cell_width - 10)
        for line_index, text in enumerate(lines):
            page.centered(left, left + cell_width, top + 27 + line_index * 11, text, "brief", 11)
    page.line([(MARGIN, 658), (SIZE - MARGIN, 658)], INK, 1)


CONTINENTS = (
    ((-168, 70), (-144, 72), (-132, 60), (-123, 52), (-125, 42), (-116, 32), (-106, 23), (-96, 18), (-88, 20), (-83, 12), (-77, 8), (-80, 23), (-66, 45), (-57, 52), (-77, 62), (-95, 75), (-124, 72)),
    ((-74, 59), (-48, 59), (-21, 72), (-32, 83), (-54, 83), (-67, 74)),
    ((-81, 12), (-67, 10), (-51, 2), (-35, -7), (-42, -22), (-51, -30), (-62, -52), (-70, -55), (-76, -35), (-81, -4)),
    ((-17, 36), (3, 37), (10, 34), (32, 31), (42, 12), (51, 11), (43, -11), (34, -26), (18, -35), (10, -22), (2, 4), (-15, 12)),
    ((-11, 36), (-10, 44), (-4, 49), (2, 53), (9, 55), (6, 59), (15, 70), (29, 71), (36, 62), (51, 58), (61, 69), (99, 77), (142, 70), (180, 65), (171, 52), (150, 49), (143, 39), (131, 31), (121, 23), (109, 18), (108, 8), (97, 6), (88, 22), (79, 8), (72, 21), (60, 26), (55, 16), (44, 13), (35, 31), (25, 39), (13, 38), (6, 43), (-1, 37)),
    ((112, -11), (132, -12), (141, -10), (154, -26), (147, -39), (132, -35), (115, -34)),
    ((47, -13), (51, -17), (48, -27), (44, -24)),
    ((129, 31), (138, 35), (145, 44), (141, 45), (134, 34)),
    ((96, 5), (107, -5), (120, -10), (138, -6), (146, -10), (151, -5), (130, 2), (112, 1)),
    ((166, -35), (178, -38), (173, -47), (166, -45)),
    ((-9, 50), (1, 50), (-2, 59), (-7, 58)),
)


def inside(longitude, latitude, polygon):
    result = False
    previous = polygon[-1]
    for current in polygon:
        if (current[1] > latitude) != (previous[1] > latitude):
            crossing = (previous[0] - current[0]) * (latitude - current[1]) / (previous[1] - current[1]) + current[0]
            if longitude < crossing:
                result = not result
        previous = current
    return result


def draw_map(page, left, top, map_width):
    map_height = map_width * 0.48

    def project(longitude, latitude):
        return left + (longitude + 180) / 360 * map_width, top + (85 - latitude) / 145 * map_height

    page.rectangle((left, top, left + map_width, top + map_height), "#e7ebdf")
    for latitude in (-30, 0, 30, 60):
        page.line([project(-180, latitude), project(180, latitude)], "#d2d9cf", 0.4)
    for longitude in (-120, -60, 0, 60, 120):
        page.line([project(longitude, -60), project(longitude, 85)], "#d2d9cf", 0.4)
    for latitude_index in range(47):
        latitude = 82 - latitude_index * 3
        for longitude_index in range(117):
            longitude = -177 + longitude_index * 3 + (1.5 if latitude_index % 2 else 0)
            if any(inside(longitude, latitude, continent) for continent in CONTINENTS):
                dot_left, dot_top = project(longitude, latitude)
                page.ellipse((dot_left - 0.7, dot_top - 0.7, dot_left + 0.7, dot_top + 0.7), SEA)
    for number, name, longitude, latitude, offset_left, offset_top in PINS:
        pin_left = left + offset_left * map_width / 360
        pin_top = top + offset_top * map_width / 360
        location = project(longitude, latitude)
        page.line([location, (pin_left, pin_top)], RED, 0.6)
        page.ellipse((location[0] - 1.3, location[1] - 1.3, location[0] + 1.3, location[1] + 1.3), RED)
        page.ellipse((pin_left - 8, pin_top - 8, pin_left + 8, pin_top + 8), RED)
        page.centered(pin_left - 8, pin_left + 8, pin_top - 5, str(number), "bold", 11, WHITE)
    legend_top = top + map_height + 12
    legend_width = map_width / 2
    for index, (number, name, *coordinates) in enumerate(PINS):
        column = index // 5
        row = index % 5
        label_left = left + column * legend_width
        page.text(label_left, legend_top + row * 15, f"{number}  {name}", "bold", 11, maximum=legend_width - 5)
    page.text(left, legend_top + 82, "MAP PINS = LOCATIONS, NOT STORY NUMBERS", "brief", 11, SEA, map_width)


def draw_briefs(page):
    top = 666
    list_width = 594
    gap = 14
    column_width = (list_width - gap) / 2
    page.text(MARGIN, top, "ALSO ON SATURDAY 5 DECEMBER", "bold", 13)
    map_left = MARGIN + list_width + 20
    page.text(map_left, top, "WHERE IT HAPPENED", "bold", 13)
    page.line([(map_left - 10, top), (map_left - 10, 963)])
    for column, stories in enumerate((STORIES[9:22], STORIES[22:36])):
        left = MARGIN + column * (column_width + gap)
        text_top = top + 20
        for story in stories:
            page.story(story.number)
            prefix = f"{story.number} {story.region} —"
            prefix_width = width(prefix, "brief_bold", 11) + width(" ", "brief", 11)
            words = story.headline.split()
            first_line = []
            while words and width(" ".join(first_line + [words[0]]), "brief", 11) <= column_width - prefix_width:
                first_line.append(words.pop(0))
            page.text(left, text_top, prefix, "brief_bold", 11, COPPER, column_width)
            page.text(left + prefix_width, text_top, " ".join(first_line), "brief", 11, maximum=column_width - prefix_width)
            text_top += 11
            if words:
                text_top = page.paragraph(left, text_top, " ".join(words), column_width, "brief", 11, 11, bottom=963)
    draw_map(page, map_left, top + 24, SIZE - MARGIN - map_left)


def draw_date_check(page):
    page.rectangle((MARGIN, 973, SIZE - MARGIN, 1000), PALE, INK, 0.6)
    lines = wrap(DATE_CHECK, "body", 11, SIZE - 2 * MARGIN - 16)
    for index, text in enumerate(lines):
        page.text(MARGIN + 8, 978 + index * 12, text, "body", 11, maximum=SIZE - 2 * MARGIN - 16)


def render():
    page = Page()
    draw_masthead(page)
    regions, fields = draw_counts(page)
    draw_lead(page)
    draw_grid(page)
    draw_numbers(page)
    draw_briefs(page)
    draw_date_check(page)
    assert page.story_numbers == list(range(1, 37))
    assert [pin[0] for pin in PINS] == list(range(1, 11))
    rendered_text = " ".join(content for bounds, content in page.text_boxes)
    for story in STORIES:
        assert story.headline in rendered_text
        if story.deck:
            assert story.deck in rendered_text
    for bullet in LEAD_BULLETS:
        assert bullet in rendered_text
    assert DATE_CHECK in rendered_text
    result = page.image.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    destination = ROOT / "entry.png"
    result.save(destination, format="PNG", optimize=True, compress_level=9)
    if destination.stat().st_size > 1048576:
        result.save(destination, format="JPEG", quality=82, subsampling=0, optimize=True, progressive=False)
    contents = destination.read_bytes()
    if len(contents) > 1048576:
        raise ValueError(f"Image is too large: {len(contents)} bytes")
    with Image.open(destination) as verified:
        assert verified.size == (1024, 1024)
        print(f"Image: {verified.format} {verified.width}x{verified.height}; {len(contents)} bytes")
    print(f"SHA256: {sha256(contents).hexdigest()}")
    print("Regions: " + " · ".join(f"{name} {regions[name]}" for name in REGIONS) + f" = {sum(regions.values())}")
    print("Fields: " + " · ".join(f"{name} {fields[name]}" for name in FIELDS) + f" = {sum(fields.values())}")
    print(f"Stories: {len(page.story_numbers)} unique, numbered 1–36; map pins: 1–10")
    print("Copy check: all 36 stories, eight decks, lead deck, three lead bullets, and date check are verbatim")
    print(f"Layout: {len(page.text_boxes)} text boxes checked; no text collisions or frame overflow")


if __name__ == "__main__":
    render()
