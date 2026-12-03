"""
Builds the Pidieffe templates: pdf/<id>.pdf for each one and catalog.json, the list that
Pidieffe (and the page index.html) read.

    python3 pidieffe/modelli/tools/build.py          (needs reportlab: pip install reportlab)

The PDFs are reproducible (same input, same bytes): rebuild after changing templates.py or
layout.py, and commit the PDFs together with catalog.json.
"""
import datetime
import hashlib
import json
import os
import sys

from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from layout import Page, PAGE_W, PAGE_H  # noqa: E402
import templates as T  # noqa: E402

ROOT = os.path.dirname(HERE)  # pidieffe/modelli
VERSION = '1.0.0'
BASE_URL = 'https://pellegrinoluigi.github.io/creativeapp/pidieffe/modelli/'

DISCLAIMER = {
    'it': 'Modelli di uso comune, da verificare con l’ente o la persona a cui sono destinati: non sono consulenza legale.',
    'en': 'Common templates, to check with the office or person they are for: they are not legal advice.',
}


def build_one(t):
    path = os.path.join(ROOT, 'pdf', f"{t['id']}.pdf")
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H), invariant=1)
    c.setTitle(t['name']['it'])
    c.setAuthor('Pidieffe')
    c.setSubject(t['description']['it'])
    page = Page(c)
    t['draw'](page)
    c.showPage()
    c.save()
    data = open(path, 'rb').read()
    return {
        'pages': page.index + 1,
        'size': len(data),
        'sha256': hashlib.sha256(data).hexdigest(),
        'fields': page.fields,
    }


def main():
    os.makedirs(os.path.join(ROOT, 'pdf'), exist_ok=True)
    ids = set()
    out = []
    for t in T.TEMPLATES:
        assert t['id'] not in ids, f"duplicate id {t['id']}"
        ids.add(t['id'])
        for cat in t['categories']:
            assert cat in [c[0] for c in T.CATEGORIES], f"{t['id']}: unknown category {cat}"
        info = build_one(t)
        names = [f['name'] for f in info['fields']]
        assert len(names) == len(set(names)), f"{t['id']}: duplicate field names"
        out.append({
            'id': t['id'],
            'version': t.get('version', VERSION),
            'name': t['name'],
            'description': t['description'],
            'icon': t.get('icon', ''),
            'categories': t['categories'],
            'universal': bool(t.get('universal')),
            'tags': t.get('tags', []),
            'lang': 'it',
            'file': f"pdf/{t['id']}.pdf",
            **info,
        })
        print(f"{t['id']}: {info['pages']} page(s), {len(info['fields'])} fields, {info['size']} bytes")
    catalog = {
        'schemaVersion': 1,
        'name': 'Pidieffe templates',
        'updatedAt': datetime.date.today().isoformat(),
        'homepage': BASE_URL,
        'disclaimer': DISCLAIMER,
        'categories': [{'id': cid, 'label': label, 'icon': icon} for cid, label, icon in T.CATEGORIES],
        'templates': out,
    }
    with open(os.path.join(ROOT, 'catalog.json'), 'w', encoding='utf-8') as f:
        json.dump(catalog, f, ensure_ascii=False, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main()
