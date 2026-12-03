# Modelli Pidieffe

Modelli PDF pronti da compilare (autocertificazioni, deleghe, liberatorie, lettere, ricevute,
richieste alla PA), serviti da GitHub Pages:

- pagina: <https://pellegrinoluigi.github.io/creativeapp/pidieffe/modelli/>
- catalogo letto dall'estensione: <https://pellegrinoluigi.github.io/creativeapp/pidieffe/modelli/catalog.json>

Nessun backend: catalogo e PDF sono file statici di questo repository.

In Pidieffe i modelli sono nella Home, alla voce **Modelli**. Un modello si apre come un PDF
normale e Pidieffe ci mette sopra i campi descritti nel catalogo; i campi legati a un campo
salvato (nome e cognome, data di nascita, codice fiscale, via…) sono già compilati con i
valori che la persona ha salvato in «Campi salvati».

## Struttura

```
pidieffe/modelli/
  index.html          pagina del sito: elenco, ricerca, download
  catalog.json        il catalogo (schemaVersion 1) — generato, non modificarlo a mano
  pdf/<id>.pdf        il PDF di ogni modello (pagina "piatta": righe, caselle, testo)
  tools/templates.py  i testi dei modelli e dove vanno i campi
  tools/layout.py     l'impaginazione (paragrafi con campi nel testo, righe, tabelle, firma)
  tools/build.py      disegna i PDF e scrive catalog.json
```

## Aggiungere o cambiare un modello

1. In `tools/templates.py` scrivi una funzione `draw(page)` con il contenuto e aggiungi la
   voce in `TEMPLATES` (id, nome e descrizione in it/en, categorie, icona, tag).
   Nel testo di un paragrafo:
   - `{fullName}` è un campo collegato a un campo salvato (vedi `FIELDS` in `layout.py`);
   - `{Nome del campo:120}` è un campo libero largo 120 pt (`fill` = fino a fine riga);
   - `[Nome]` è una casella da spuntare;
   - `**grassetto**`.
2. Se cambi un modello già pubblicato, aumenta la sua `version`.
3. Rigenera i file e fai il commit di PDF e catalogo insieme:

   ```
   pip install reportlab
   python3 pidieffe/modelli/tools/build.py
   ```

## Schema di una voce del catalogo

```jsonc
{
  "id": "autocertificazione-residenza",   // unico, minuscole e trattini
  "version": "1.0.0",
  "name": { "it": "…", "en": "…" },
  "description": { "it": "…", "en": "…" },
  "icon": "🏠",
  "categories": ["autocertificazioni", "casa"],
  "universal": false,                     // modello "universale" (va bene per molti casi)
  "tags": ["residenza"],
  "lang": "it",                           // lingua del documento
  "file": "pdf/autocertificazione-residenza.pdf",
  "pages": 1, "size": 4264, "sha256": "…",
  "fields": [
    // x, y = angolo in alto a sinistra in punti PDF (origine in basso a sinistra), w, h in punti
    { "name": "Nome e cognome", "type": "text", "page": 0, "x": 157.5, "y": 726, "w": 205, "h": 15, "preset": "fullName" }
  ]
}
```

`type`: `text`, `multiline`, `checkbox`, `signature`. `preset`: la chiave del campo salvato
di Pidieffe da cui prendere il valore (`fullName`, `firstName`, `lastName`, `birthDate`,
`birthPlace`, `taxCode`, `street`, `streetNo`, `zip`, `city`, `province`, `phone`, `email`,
`date`, `place`, `signature`). `value`: un valore fisso già scritto nel campo.

I testi sono un punto di partenza da verificare con l'ente o la persona a cui il documento è
destinato, non consulenza legale.
