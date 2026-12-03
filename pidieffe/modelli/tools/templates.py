"""
The Pidieffe templates: what each one says and where its fields go. build.py draws them
(layout.py) and writes catalog.json.

Each template: id, version, icon, categories, name / description (it, en), tags, and
draw(page): the content. Texts follow D.P.R. 445/2000 (autocertificazioni), L. 241/1990
(accesso agli atti) and the usual forms of Italian public offices; they are a starting
point to check, not legal advice (said on the site and in Pidieffe).
"""

# ---------------------------------------------------------------------- shared pieces

ART76 = ('consapevole delle sanzioni penali previste dall’art. 76 del D.P.R. 28 dicembre 2000, n. 445, '
         'per le ipotesi di falsità in atti e dichiarazioni mendaci, e della decadenza dai benefici '
         'eventualmente conseguiti (art. 75 del medesimo D.P.R.),')

PRIVACY = ('Informativa: i dati personali sono trattati, anche con strumenti informatici, esclusivamente '
           'per il procedimento per il quale la presente dichiarazione viene resa (Regolamento UE 2016/679).')

ART38 = ('La dichiarazione è sottoscritta davanti al dipendente addetto a riceverla oppure è inviata, '
         'anche per via telematica, insieme alla copia di un documento di identità del dichiarante '
         '(art. 38 D.P.R. 445/2000). Non è soggetta ad autenticazione della firma né all’imposta di bollo.')


def person(p, birth=True, residence=True, tax=True, lead='Il/La sottoscritto/a'):
    text = f'{lead} {{fullName}}'
    if birth:
        text += ' nato/a a {birthPlace} ( {birthProv} ) il {birthDate} ,'
    if residence:
        text += ' residente a {city} ( {province} ) in via {street} n. {streetNo} ,'
    if tax:
        text += ' codice fiscale {taxCode} ,'
    p.para(text)


def heading(p, title, subtitle=None):
    p.text_line(title, size=13.5, gap_after=2)
    if subtitle:
        p.text_line(subtitle, font='Times-Italic', size=10, gap_after=0, gray=0.25)
    p.space(16)


def declares(p, word='DICHIARA'):
    p.text_line(word, size=12, gap_after=8)


def closing(p, label='Il/La dichiarante', notes=(ART38, PRIVACY)):
    p.signature(label)
    for n in notes:
        p.note(n)


# ---------------------------------------------------------------------- templates

def autocert_generica(p):
    heading(p, 'DICHIARAZIONE SOSTITUTIVA DI CERTIFICAZIONE', '(art. 46 D.P.R. 28 dicembre 2000, n. 445)')
    person(p)
    p.para(ART76)
    declares(p)
    p.lines('Dichiarazione', 8)
    closing(p)


def atto_notorieta(p):
    heading(p, 'DICHIARAZIONE SOSTITUTIVA DELL’ATTO DI NOTORIETÀ', '(artt. 38 e 47 D.P.R. 28 dicembre 2000, n. 445)')
    person(p)
    p.para(ART76)
    declares(p)
    p.lines('Dichiarazione', 9)
    closing(p)


def residenza(p):
    heading(p, 'AUTOCERTIFICAZIONE DI RESIDENZA', '(art. 46, comma 1, lett. b), D.P.R. 28 dicembre 2000, n. 445)')
    person(p, residence=False)
    p.para(ART76)
    declares(p)
    p.para('di essere residente nel Comune di {city} ( {province} ), in via {street} n. {streetNo} , CAP {zip} .')
    p.para('Eventuali note: {Note:fill}')
    closing(p)


def stato_famiglia(p):
    heading(p, 'AUTOCERTIFICAZIONE DI STATO DI FAMIGLIA', '(art. 46, comma 1, lett. f), D.P.R. 28 dicembre 2000, n. 445)')
    person(p, residence=False)
    p.para(ART76)
    declares(p)
    p.para('che la propria famiglia anagrafica, residente nel Comune di {city} ( {province} ) in via {street} n. {streetNo} , è così composta:')
    p.table(
        [
            ('Cognome e nome', 0.34, 'Componente', 'fullName'),
            ('Luogo di nascita', 0.25, 'Luogo di nascita componente', 'birthPlace'),
            ('Data di nascita', 0.16, 'Data di nascita componente', 'birthDate'),
            ('Rapporto di parentela', 0.25, 'Parentela', None),
        ],
        7,
        first_row={'Parentela': 'Dichiarante'},
    )
    closing(p)


def nascita(p):
    heading(p, 'AUTOCERTIFICAZIONE DI NASCITA', '(art. 46, comma 1, lett. a), D.P.R. 28 dicembre 2000, n. 445)')
    person(p, birth=False)
    p.para(ART76)
    declares(p)
    p.para('di essere nato/a a {birthPlace} ( {birthProv} ), Stato {Stato di nascita:120} , il {birthDate} .')
    p.para('Eventuali note: {Note:fill}')
    closing(p)


def conformita(p):
    heading(p, 'DICHIARAZIONE DI CONFORMITÀ ALL’ORIGINALE', '(artt. 19, 19-bis e 47 D.P.R. 28 dicembre 2000, n. 445)')
    person(p)
    p.para(ART76)
    declares(p)
    p.para('che le copie dei seguenti documenti, allegate alla presente dichiarazione, sono conformi agli originali in proprio possesso o conservati presso {Ente o ufficio:fill}')
    for i in range(1, 7):
        p.para(f'{i}. {{Documento {i}:fill}}', gap_after=0)
    p.space(6)
    p.para('Numero complessivo di pagine allegate: {Pagine allegate:50}')
    closing(p)


def delega_generica(p):
    heading(p, 'DELEGA')
    person(p, lead='Il/La sottoscritto/a (delegante)')
    p.para('documento di identità {Documento delegante:110} n. {Numero documento delegante:100} ,')
    declares(p, 'DELEGA')
    p.para('il/la sig./sig.ra {Nome e cognome delegato:205} nato/a a {Luogo di nascita delegato:130} il {Data di nascita delegato:80} , '
           'residente a {Città delegato:130} in via {Via delegato:fill} , documento di identità {Documento delegato:110} n. {Numero documento delegato:100}')
    p.para('a compiere per proprio conto presso {Ente o ufficio:fill} le seguenti operazioni:')
    p.lines('Operazioni delegate', 4)
    p.para('Si allegano la copia del documento di identità del delegante e del delegato. La delega vale per le sole operazioni indicate.')
    p.signature('Il/La delegante', second='Il/La delegato/a (per accettazione)')


def delega_ritiro(p):
    heading(p, 'DELEGA AL RITIRO DI DOCUMENTI')
    person(p, lead='Il/La sottoscritto/a (delegante)')
    p.para('documento di identità {Documento delegante:110} n. {Numero documento delegante:100} ,')
    declares(p, 'DELEGA')
    p.para('il/la sig./sig.ra {Nome e cognome delegato:205} nato/a a {Luogo di nascita delegato:130} il {Data di nascita delegato:80} , '
           'documento di identità {Documento delegato:110} n. {Numero documento delegato:100}')
    p.para('a ritirare per proprio conto presso {Ente o ufficio:fill} il seguente documento / i seguenti documenti:')
    p.lines('Documenti da ritirare', 3)
    p.para('Il/La delegato/a si presenterà con il proprio documento di identità e con la copia del documento del delegante, allegata alla presente.')
    p.signature('Il/La delegante', second='Il/La delegato/a (per accettazione)')


def liberatoria(p):
    heading(p, 'LIBERATORIA PER L’UTILIZZO DI IMMAGINI E RIPRESE', '(art. 10 c.c., artt. 96 e 97 L. 22 aprile 1941, n. 633, Regolamento UE 2016/679)')
    person(p)
    declares(p, 'AUTORIZZA')
    p.para('{Destinatario dell’autorizzazione:fill} a utilizzare e pubblicare, a titolo gratuito, le fotografie e le riprese video che lo/la ritraggono, '
           'realizzate in occasione di {Evento o occasione:fill} il {Data evento:80} , per le seguenti finalità:')
    p.lines('Finalità', 2)
    p.para('Canali: [Sito internet] sito internet [Social network] social network [Materiale stampato] materiale stampato [Altro canale] altro {Altro canale:fill}')
    p.para('L’utilizzo delle immagini in contesti che pregiudichino la dignità personale e il decoro è vietato. '
           'La presente autorizzazione può essere revocata in qualsiasi momento con comunicazione scritta, senza effetto sugli usi già avvenuti.')
    p.signature('Firma')
    p.note('Informativa: i dati personali (immagini comprese) sono trattati per le sole finalità indicate, nel rispetto del Regolamento UE 2016/679; '
           'l’interessato può chiederne in ogni momento l’accesso, la rettifica o la cancellazione.')


def disdetta(p):
    p.para('{fullName:230}', width=300, style=COMPACT, gap_after=0)
    p.para('via {street:170} n. {streetNo}', width=300, style=COMPACT, gap_after=0)
    p.para('{zip} {city:150} ( {province} )', width=300, style=COMPACT, gap_after=0)
    p.para('tel. {phone:95} email {email:150}', width=320, style=COMPACT, gap_after=12)
    p.para('Spett.le {Destinatario:fill}', x=250, width=WIDTH_RIGHT, style=COMPACT, gap_after=0)
    p.para('{Indirizzo destinatario:fill}', x=250, width=WIDTH_RIGHT, style=COMPACT, gap_after=0)
    p.para('{CAP e città destinatario:fill}', x=250, width=WIDTH_RIGHT, gap_after=14)
    p.para('**Oggetto:** disdetta / recesso dal contratto n. {Numero contratto:150} relativo a {Servizio o contratto:fill}')
    p.para('Con la presente il/la sottoscritto/a {fullName} , codice fiscale {taxCode} , titolare del contratto indicato in oggetto, stipulato il {Data contratto:80} , comunica la propria volontà di:')
    p.para('[Disdetta alla scadenza] disdire il contratto alla sua naturale scadenza del {Data scadenza:80} ;', gap_after=0)
    p.para('[Recesso] recedere dal contratto con effetto dal {Data efficacia recesso:80} ;', gap_after=8)
    p.para('e chiede:')
    p.para('[Stop addebiti] la cessazione di ogni addebito dalla data di efficacia;', gap_after=0)
    p.para('[Rimborso] il rimborso di quanto eventualmente pagato in anticipo, con accredito sull’IBAN {IBAN:215}', gap_after=0)
    p.para('[Istruzioni restituzione] le istruzioni per restituire apparati o beni in comodato.', gap_after=8)
    p.para('Le comunicazioni relative alla presente potranno essere inviate ai recapiti indicati sopra. Distinti saluti.')
    p.signature('Firma')
    p.note('Consiglio: invia la lettera con raccomandata A/R o PEC e conservane la ricevuta; controlla nel contratto il preavviso richiesto.')


def ricevuta(p):
    heading(p, 'RICEVUTA DI PAGAMENTO')
    p.para('Ricevuta n. {Numero ricevuta:70} del {date}')
    p.para('Il/La sottoscritto/a {fullName} , codice fiscale {taxCode} , residente a {city} in via {street} n. {streetNo} ,')
    declares(p, 'DICHIARA')
    p.para('di aver ricevuto da {Pagante:205} , codice fiscale {Codice fiscale pagante:150} , la somma di euro {Importo:80} '
           '( {Importo in lettere:fill} ) a titolo di:')
    p.lines('Causale', 2)
    p.para('Periodo di riferimento (es. canone di locazione): {Periodo:fill}')
    p.para('Pagamento ricevuto in: [Contanti] contanti [Bonifico] bonifico [Assegno] assegno n. {Numero assegno:90} [Altro pagamento] altro {Altro modo:fill}')
    p.signature('Firma di chi riceve', place=True)
    p.note('Sulle ricevute di importo superiore a euro 77,47 non soggette a IVA va applicata una marca da bollo da euro 2,00.')


def accesso_atti(p):
    heading(p, 'RICHIESTA DI ACCESSO AI DOCUMENTI AMMINISTRATIVI', '(artt. 22 e seguenti L. 7 agosto 1990, n. 241 e D.P.R. 12 aprile 2006, n. 184)')
    p.para('Spett.le {Amministrazione:fill}', x=200, width=WIDTH - 200, style=COMPACT, gap_after=0)
    p.para('Ufficio {Ufficio:fill}', x=200, width=WIDTH - 200, style=COMPACT, gap_after=0)
    p.para('{Indirizzo amministrazione:fill}', x=200, width=WIDTH - 200, gap_after=12)
    person(p)
    p.para('telefono {phone} email/PEC {email:fill}')
    p.para('in qualità di: [Diretto interessato] diretto interessato [Legale rappresentante] legale rappresentante di {Rappresentato:110} [Delegato] delegato da {Delegante:fill}')
    declares(p, 'CHIEDE')
    p.para('di [Visione] prendere visione [Copia semplice] ottenere copia semplice [Copia conforme] ottenere copia conforme (in bollo) dei seguenti documenti:')
    p.lines('Documenti richiesti', 2, gap_after=4)
    p.para('relativi al procedimento / pratica {Procedimento:fill}')
    p.para('per la seguente motivazione (interesse diretto, concreto e attuale, corrispondente a una situazione giuridicamente tutelata):')
    p.lines('Motivazione', 2, gap_after=0)
    p.signature('Il/La richiedente', gap_before=4)
    p.note('Si allega la copia del documento di identità del/della richiedente.')
    p.note('L’amministrazione risponde entro 30 giorni (art. 25 L. 241/1990). Il rilascio di copie può essere soggetto al rimborso dei costi di riproduzione. '
           'Per l’accesso civico ai dati e documenti pubblicati o detenuti dalla PA senza motivazione si usa invece l’istanza di accesso civico (D.Lgs. 33/2013).')
    p.note('Informativa: i dati personali sono trattati, anche con strumenti informatici, esclusivamente per la gestione della presente richiesta (Regolamento UE 2016/679).')


from layout import WIDTH, BODY  # noqa: E402

COMPACT = (BODY[0], BODY[1], BODY[2], 18)

WIDTH_RIGHT = WIDTH - 250

AUTOCERT = 'autocertificazioni'
DELEGHE = 'deleghe'
CASA = 'casa'
PA = 'pa'
LETTERE = 'lettere'
PAGAMENTI = 'pagamenti'

CATEGORIES = [
    (AUTOCERT, {'it': 'Autocertificazioni e dichiarazioni', 'en': 'Self-declarations'}, '🧑‍⚖️'),
    (DELEGHE, {'it': 'Deleghe', 'en': 'Proxies'}, '✍️'),
    (PA, {'it': 'Pubblica amministrazione', 'en': 'Public offices'}, '🏛️'),
    (LETTERE, {'it': 'Lettere e contratti', 'en': 'Letters and contracts'}, '✉️'),
    (PAGAMENTI, {'it': 'Pagamenti', 'en': 'Payments'}, '💶'),
    (CASA, {'it': 'Casa e affitti', 'en': 'Home and rent'}, '🏠'),
]

TEMPLATES = [
    dict(id='autocertificazione-generica', draw=autocert_generica, icon='📄', categories=[AUTOCERT, PA], universal=True,
         name={'it': 'Autocertificazione generica', 'en': 'Self-certification (general)'},
         description={'it': 'Dichiarazione sostitutiva di certificazione (art. 46 DPR 445/2000) con spazio libero per qualsiasi stato, qualità personale o fatto.',
                      'en': 'Italian self-certification (art. 46 DPR 445/2000) with free space for any status or fact.'},
         tags=['dichiarazione sostitutiva di certificazione', 'art. 46', 'dpr 445']),
    dict(id='atto-notorieta', draw=atto_notorieta, icon='📜', categories=[AUTOCERT, PA], universal=True,
         name={'it': 'Dichiarazione sostitutiva dell’atto di notorietà', 'en': 'Affidavit (atto di notorietà)'},
         description={'it': 'Per dichiarare fatti, stati e qualità che non rientrano nelle autocertificazioni (art. 47 DPR 445/2000).',
                      'en': 'To declare facts and circumstances not covered by self-certification (art. 47 DPR 445/2000).'},
         tags=['dichiarazione sostitutiva', 'art. 47', 'notorietà']),
    dict(id='autocertificazione-residenza', draw=residenza, icon='🏠', categories=[AUTOCERT, CASA],
         name={'it': 'Autocertificazione di residenza', 'en': 'Self-certification of residence'},
         description={'it': 'Dichiara il Comune e l’indirizzo di residenza (art. 46, lett. b).', 'en': 'States the town and address of residence.'},
         tags=['residenza', 'indirizzo']),
    dict(id='autocertificazione-stato-famiglia', draw=stato_famiglia, icon='👨‍👩‍👧', categories=[AUTOCERT],
         name={'it': 'Autocertificazione di stato di famiglia', 'en': 'Self-certification of household'},
         description={'it': 'La composizione della famiglia anagrafica, con tabella dei componenti (art. 46, lett. f).',
                      'en': 'The members of the household, in a table.'},
         tags=['famiglia', 'stato di famiglia', 'componenti']),
    dict(id='autocertificazione-nascita', draw=nascita, icon='👶', categories=[AUTOCERT],
         name={'it': 'Autocertificazione di nascita', 'en': 'Self-certification of birth'},
         description={'it': 'Luogo e data di nascita (art. 46, lett. a).', 'en': 'Place and date of birth.'},
         tags=['nascita', 'data di nascita']),
    dict(id='conformita-originale', draw=conformita, icon='📑', categories=[AUTOCERT, PA],
         name={'it': 'Dichiarazione di conformità all’originale', 'en': 'Declaration of true copy'},
         description={'it': 'Dichiara che le copie allegate sono conformi agli originali (artt. 19 e 47 DPR 445/2000).',
                      'en': 'States that the attached copies match the originals.'},
         tags=['copia conforme', 'conformità', 'allegati']),
    dict(id='delega-generica', draw=delega_generica, icon='🤝', categories=[DELEGHE, PA], universal=True,
         name={'it': 'Delega generica', 'en': 'General proxy'},
         description={'it': 'Delega una persona a compiere operazioni per tuo conto presso un ente o un ufficio.',
                      'en': 'Authorises someone to act for you at an office.'},
         tags=['delega', 'delegato', 'delegante']),
    dict(id='delega-ritiro-documenti', draw=delega_ritiro, icon='📬', categories=[DELEGHE],
         name={'it': 'Delega per ritiro documenti', 'en': 'Proxy to collect documents'},
         description={'it': 'Delega una persona a ritirare documenti, referti o certificati al posto tuo.',
                      'en': 'Authorises someone to collect documents for you.'},
         tags=['delega', 'ritiro', 'referti', 'certificati']),
    dict(id='liberatoria-immagini', draw=liberatoria, icon='📸', categories=[LETTERE], universal=True,
         name={'it': 'Liberatoria immagini e riprese', 'en': 'Photo and video release'},
         description={'it': 'Autorizza l’uso di foto e video in cui compari, con finalità e canali a scelta.',
                      'en': 'Allows the use of photos and videos of you, for the purposes and channels chosen.'},
         tags=['liberatoria', 'foto', 'video', 'privacy']),
    dict(id='disdetta-recesso', draw=disdetta, icon='✉️', categories=[LETTERE, CASA], universal=True,
         name={'it': 'Lettera di disdetta / recesso', 'en': 'Cancellation letter'},
         description={'it': 'Per disdire o recedere da un contratto, un’utenza o un abbonamento, con richiesta di stop agli addebiti.',
                      'en': 'To cancel a contract, utility or subscription.'},
         tags=['disdetta', 'recesso', 'contratto', 'abbonamento', 'utenze']),
    dict(id='ricevuta-pagamento', draw=ricevuta, icon='🧾', categories=[PAGAMENTI, CASA], universal=True,
         name={'it': 'Ricevuta di pagamento', 'en': 'Payment receipt'},
         description={'it': 'Ricevuta per una somma incassata (anche canone d’affitto), con causale, periodo e modalità.',
                      'en': 'Receipt for money received (rent too), with reason, period and method.'},
         tags=['ricevuta', 'pagamento', 'affitto', 'canone']),
    dict(id='accesso-atti', draw=accesso_atti, icon='🏛️', categories=[PA],
         name={'it': 'Richiesta di accesso agli atti', 'en': 'Request for access to records'},
         description={'it': 'Chiede di vedere o avere copia di documenti di un’amministrazione (L. 241/1990).',
                      'en': 'Asks a public office to see or copy its records (Italian law 241/1990).'},
         tags=['accesso agli atti', 'l. 241', 'copia', 'pubblica amministrazione']),
]
