"""Draw the card of two lobbying firms: two columns, in each the firm, two sentences with the names in the accent, a cut from a filing and the reported income with a bar on one scale.
Under both a band with the papers of one date, then the foot. Layout only: every word and sum comes from the caller. A sentence is a list of [words, accented or not]."""
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN, GAP = 3000, 130, 150
SPAN, HALF = SIZE - 2 * MARGIN, (SIZE - 2 * MARGIN - GAP) // 2
TINT, BAND = (246, 206, 186), "#efece3"


def marked(data, marks, width, height):
    im = Image.open(BytesIO(data)).convert("RGB")
    under = Image.new("RGB", im.size, "white")
    for box in marks:
        ImageDraw.Draw(under).rectangle(box, fill=TINT)
    im, k = ImageChops.multiply(im, under), min(width / im.width, height / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.Resampling.LANCZOS)


def draw(card, fonts, pictures):
    font = _fonts(Path(fonts))
    sans, serif = lambda px, weight="regular": font("sans", px, STYLE[weight]), lambda px: font("serif", px, STYLE["display_weight"])
    image, lines, bars, cuts = Image.new("RGB", (SIZE, 4200), STYLE["paper"]), [], [], []
    pen = ImageDraw.Draw(image)
    x = [MARGIN, MARGIN + HALF + GAP]

    def put(words, face, left, top, color="ink", width=SPAN, limit=1):
        t = _Text(words, face, width, "text", limit)
        t.paint(pen, lines, left, top, color)
        return top + t.height

    def fit(words, get, width, sizes):
        for px in range(sizes[0], sizes[1] - 1, -1):
            if all(get(px).getlength(w) <= width for w in words):
                return px
        raise _DoesNotFit("shorten the text: " + words[0])

    def sentence(runs, px, left, top):
        """Words of two colours, wrapped to the narrowest block of as few lines as fit."""
        face, words = sans(px, "bold"), [(w, color) for text, color in runs for w in text.split()]

        def wrap(width):
            out = [[]]
            for w in words:
                if out[-1] and face.getlength(" ".join(v[0] for v in out[-1] + [w])) > width:
                    out.append([])
                out[-1].append(w)
            return out
        n, low, high = len(wrap(HALF)), 1, HALF
        while high - low > 4:
            mid = (low + high) // 2
            ok = len(wrap(mid)) == n and all(face.getlength(" ".join(v[0] for v in line)) <= mid for line in wrap(mid))
            low, high = (low, mid) if ok else (mid, high)
        y = top + round(px * .74)
        for line in wrap(high):
            at, box = 0, None
            for k, (w, color) in enumerate(line):
                pen.text((left + at, y), w, font=face, fill=STYLE["emphasis" if color else "ink"], anchor="ls")
                b = face.getbbox(w, anchor="ls")
                b = [left + round(at) + b[0], y + b[1], left + round(at) + b[2], y + b[3]]
                box = b if box is None else [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
                at = face.getlength(" ".join(v[0] for v in line[:k + 1]) + " ")
            lines.append(dict(text=" ".join(v[0] for v in line), box=box))
            y += round(px * 1.24)
        return y - round(px * 1.24) + round(px * .22)

    def cut(c, left, top, width, height, whole):
        """The caption, if there is one, over the page's own pixels."""
        y = put(c["caption"], sans(66), left, top, "body", width, 2) + 24 if c["caption"] else top
        im = marked(pictures[c["file"]], c["marks"], width - 8, height)
        pen.rectangle((left, y, left + (width if whole else im.width + 8) - 1, y + im.height + 7), fill="#d8d3c6")
        pen.rectangle((left + 4, y + 4, left + (width if whole else im.width + 8) - 5, y + im.height + 3), fill="white")
        image.paste(im, (left + 4, y + 4))
        cuts.append(dict(file=c["file"], box=[left + 4, y + 4, left + 3 + im.width, y + 3 + im.height]))
        return y + im.height + 8

    firms = card["firms"]
    y = put(card["title"], sans(fit([card["title"]], lambda p: sans(p, "bold"), SPAN, (156, 120)), "bold"), MARGIN, 125) + 96
    top, px = y, fit([f["name"].upper() for f in firms], lambda p: sans(p, "bold"), HALF, (92, 70))
    y = max(put(f["name"].upper(), sans(px, "bold"), left, y, "body", HALF) for f, left in zip(firms, x)) + 52
    for i in range(2):
        y = max(sentence(f["said"][i], card["type"], left, y) for f, left in zip(firms, x)) + (58 if i == 0 else 66)
    y = max(cut(f["cut"], left, y, HALF, 330, True) for f, left in zip(firms, x)) + 84
    most = max(f["income"] for f in firms)
    for f, left, tone in zip(firms, x, ("accent", "ink")):
        low = put(f["shown"], serif(212), left, y, "emphasis" if tone == "accent" else "ink", HALF) + 40
        wide = round(HALF * f["income"] / most)
        pen.rectangle((left, low, left + wide - 1, low + 83), fill=STYLE[tone])
        bars.append(dict(name=f["name"], box=[left, low, left + wide - 1, low + 83], color=STYLE[tone], sum=f["income"]))
    y = put(card["income"], sans(72), MARGIN, low + 84 + 34, "body")
    pen.rectangle((SIZE // 2 - 2, top, SIZE // 2 + 2, low + 83), fill=STYLE["line"])
    y += 76
    band = y
    marks = len(lines)
    y = put(card["day"]["title"], sans(100, "bold"), MARGIN, y + 60, "emphasis") + 44
    y = max(cut(c, left, y, HALF, 108, False) for c, left in zip(card["day"]["cuts"], x)) + 50      # the two dates side by side, then one cut as wide as the card
    y = cut(card["day"]["wide"], MARGIN, y, SPAN, 420, False) + 30
    y = put(card["day"]["under"], sans(72), MARGIN, y, "body") + 60
    # the band goes under what was drawn on it
    over = image.crop((0, band, SIZE, y))
    image.paste(Image.new("RGB", over.size, BAND), (0, band))
    image.paste(ImageChops.multiply(Image.new("RGB", over.size, BAND), Image.eval(over, lambda v: min(255, round(v * 255 / 245)))), (0, band))
    for k in cuts[2:]:
        l, t, r, z = k["box"]
        image.paste(over.crop((l - 4, t - 4 - band, r + 5, z + 5 - band)), (l - 4, t - 4))
    y += 56
    for part in card["foot"]:
        y = put(part, sans(72), MARGIN, y, "body") + 26
    height = y - 26 + 115
    if height > SIZE * 5 // 4:
        raise ValueError(f"shorten the text (the card gets too tall, {height})")
    return image.crop((0, 0, SIZE, height)), dict(lines=lines, bars=bars, cuts=cuts)
