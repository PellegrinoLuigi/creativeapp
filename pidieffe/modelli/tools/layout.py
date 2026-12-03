"""
A small page layout for the Pidieffe templates: paragraphs with fields inside the text
("Il/La sottoscritto/a {fullName} nato/a a {birthPlace} ..."), boxes to tick, blocks of
lines to write on, tables, and the place / date / signature block.

The page is drawn with reportlab, flat (no PDF form fields): every field is returned with
its rectangle instead, and Pidieffe puts its own fields there when the template is opened
(so they are listed, coloured and filled from the saved fields like any other).

Text in a paragraph:
    {key}            a field from FIELDS (name, width and the saved field it is filled from)
    {key:120}        same, 120 pt wide ('fill' = to the end of the line)
    {Some label:90}  a field named "Some label", not filled from a saved field
    [Label]          a box to tick, named "Label" (the text after it is written by the template)
    **bold**         bold words
"""
import re

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth

PAGE_W, PAGE_H = A4
LEFT, RIGHT, TOP, BOTTOM = 70, 70, 64, 56
WIDTH = PAGE_W - LEFT - RIGHT

BODY = ('Times-Roman', 'Times-Bold', 11.5, 23)  # regular, bold, size, leading
SMALL = ('Times-Roman', 'Times-Bold', 8.6, 11)

# fields that come back in many templates: name shown in Pidieffe, width, saved field key
FIELDS = {
    'fullName': ('Nome e cognome', 205, 'fullName'),
    'firstName': ('Nome', 140, 'firstName'),
    'lastName': ('Cognome', 140, 'lastName'),
    'birthPlace': ('Luogo di nascita', 140, 'birthPlace'),
    'birthProv': ('Provincia di nascita', 32, None),
    'birthDate': ('Data di nascita', 80, 'birthDate'),
    'taxCode': ('Codice fiscale', 150, 'taxCode'),
    'city': ('Città', 130, 'city'),
    'province': ('Provincia', 32, 'province'),
    'street': ('Via', 180, 'street'),
    'streetNo': ('Numero civico', 36, 'streetNo'),
    'zip': ('CAP', 50, 'zip'),
    'phone': ('Telefono', 110, 'phone'),
    'email': ('Email', 170, 'email'),
    'place': ('Luogo', 110, 'place'),
    'date': ('Data', 80, 'date'),
}

TOKEN = re.compile(r'\{([^{}]+)\}|\[([^\[\]]+)\]|\*\*([^*]+)\*\*|(\S+)')


class Page:
    def __init__(self, canvas):
        self.c = canvas
        self.index = 0
        self.y = PAGE_H - TOP
        self.fields = []
        self.names = set()

    # ---- fields
    def add_field(self, name, kind, x, y_top, w, h, preset=None, value=None):
        base = name
        n = 2
        while name in self.names:
            name = f'{base} {n}'
            n += 1
        self.names.add(name)
        f = {'name': name, 'type': kind, 'page': self.index, 'x': round(x, 1), 'y': round(y_top, 1), 'w': round(w, 1), 'h': round(h, 1)}
        if preset:
            f['preset'] = preset
        if value:
            f['value'] = value
        self.fields.append(f)

    def dotted(self, x1, x2, y):
        c = self.c
        c.saveState()
        c.setStrokeGray(0.35)
        c.setLineWidth(0.7)
        c.setDash(0.8, 2.2)
        c.line(x1, y, x2, y)
        c.restoreState()

    # ---- flow
    def need(self, h):
        if self.y - h < BOTTOM:
            self.c.showPage()
            self.index += 1
            self.y = PAGE_H - TOP

    def space(self, h):
        self.y -= h

    def text_line(self, text, font='Times-Bold', size=13.5, align='center', gap_after=4, gray=0):
        self.need(size * 1.6)
        self.y -= size * 1.25
        c = self.c
        c.setFont(font, size)
        c.setFillGray(gray)
        if align == 'center':
            c.drawCentredString(PAGE_W / 2, self.y, text)
        elif align == 'right':
            c.drawRightString(LEFT + WIDTH, self.y, text)
        else:
            c.drawString(LEFT, self.y, text)
        c.setFillGray(0)
        self.y -= gap_after

    def para(self, text, x=0, width=WIDTH, style=BODY, gap_after=6, first_gap=0):
        """A paragraph with fields in it; returns nothing, moves down."""
        font, bold, size, leading = style
        x0 = LEFT + x
        right = x0 + width
        self.y -= first_gap
        self.need(leading)
        base = self.y - leading + 6
        cx = x0
        space = stringWidth(' ', font, size)
        c = self.c

        def newline():
            nonlocal cx, base
            self.y -= leading
            self.need(leading)
            base = self.y - leading + 6
            cx = x0

        for m in TOKEN.finditer(text):
            field, box, strong, word = m.groups()
            if word is not None or strong is not None:
                words = [word] if word is not None else strong.split()
                fnt = font if word is not None else bold
                for wd in words:
                    w = stringWidth(wd, fnt, size)
                    # punctuation stays with what it follows (it may run into the margin a little)
                    glued = re.fullmatch(r'[,.;:)]+', wd) and cx + w <= right + 12
                    if cx + w > right + 0.5 and cx > x0 and not glued:
                        newline()
                    c.setFont(fnt, size)
                    c.drawString(cx, base, wd)
                    cx += w + space
            elif box is not None:
                if cx + 12 > right and cx > x0:
                    newline()
                c.saveState()
                c.setLineWidth(0.8)
                c.rect(cx, base - 1, 9, 9)
                c.restoreState()
                self.add_field(box, 'checkbox', cx - 0.5, base + 8.5, 10, 10)
                cx += 9 + space + 2
            else:
                parts = field.split(':')
                key = parts[0].strip()
                width_spec = parts[1].strip() if len(parts) > 1 else None
                name, fw, preset = FIELDS.get(key, (key, 120, None))
                if width_spec:
                    fw = 'fill' if width_spec == 'fill' else float(width_spec)
                room = right - cx
                if fw == 'fill':
                    if room < 60:
                        newline()
                        room = right - cx
                    fw = room
                elif room < fw:
                    if room >= max(45, fw * 0.55):
                        fw = room
                    else:
                        newline()
                        fw = min(fw, right - cx)
                self.dotted(cx, cx + fw, base - 1.5)
                self.add_field(name, 'text', cx, base + 12.5, fw, 15, preset)
                cx += fw + space
        self.y -= leading
        self.y -= gap_after

    def lines(self, name, count, style=BODY, gap_after=8, preset=None):
        """A block of lines to write on: one field over them (several lines)."""
        leading = style[3]
        self.need(leading * min(count, 3))
        top = self.y
        for i in range(count):
            self.dotted(LEFT, LEFT + WIDTH, self.y - leading * (i + 1) + 4.5)
        h = leading * count
        self.add_field(name, 'multiline', LEFT, top - 2, WIDTH, h - 2, preset)
        self.y -= h + gap_after

    def table(self, cols, rows, header_style=SMALL, row_h=22, first_row=None):
        """cols: [(label, fraction, field name, saved key)]; rows: count of rows."""
        c = self.c
        h_head = 18
        self.need(h_head + row_h * min(rows, 3))
        top = self.y
        xs = [LEFT]
        for _, frac, _, _ in cols:
            xs.append(xs[-1] + WIDTH * frac)
        total_h = h_head + row_h * rows
        c.saveState()
        c.setLineWidth(0.7)
        c.rect(LEFT, top - total_h, WIDTH, total_h)
        for x in xs[1:-1]:
            c.line(x, top, x, top - total_h)
        for r in range(rows + 1):
            y = top - h_head - row_h * r
            c.line(LEFT, y, LEFT + WIDTH, y)
        c.restoreState()
        c.setFont(header_style[1], header_style[2])
        for i, (label, _, _, _) in enumerate(cols):
            c.drawString(xs[i] + 4, top - 12.5, label)
        for r in range(rows):
            y_top = top - h_head - row_h * r
            for i, (_, _, name, preset) in enumerate(cols):
                value = None
                key = preset if r == 0 else None
                if r == 0 and first_row and name in first_row:
                    value = first_row[name]
                self.add_field(f'{name} {r + 1}' if rows > 1 else name, 'text', xs[i] + 2, y_top - 2, xs[i + 1] - xs[i] - 4, row_h - 4, key, value)
        self.y -= total_h + 12

    def signature(self, label='Il/La dichiarante', place=True, second=None, gap_before=14):
        """Place and date on the left, the signature on the right (and a second signature under it)."""
        leading = BODY[3]
        self.need(90 + (70 if second else 0))
        self.y -= gap_before
        c = self.c
        if place:
            self.para('{place} , {date}', width=WIDTH * 0.5, gap_after=0)
            self.y += leading  # same height as the signature label
        x_sig = LEFT + WIDTH * 0.55
        w_sig = WIDTH * 0.45
        for lab in [label] + ([second] if second else []):
            c.setFont(BODY[0], BODY[2])
            c.drawCentredString(x_sig + w_sig / 2, self.y - 14, lab)
            line_y = self.y - 58
            self.dotted(x_sig, x_sig + w_sig, line_y)
            self.add_field(f'Firma {lab}'.replace('Firma Firma', 'Firma'), 'signature', x_sig, line_y + 38, w_sig, 36, 'signature' if lab == label else None)
            self.y = line_y - 18

    def note(self, text, gap_before=6):
        self.y -= gap_before
        self.para(text, style=SMALL, gap_after=2)
