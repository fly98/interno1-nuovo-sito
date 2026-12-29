#!/usr/bin/env python3
# Genera le pagine "vicino a..." (IT + EN) usando head/header/footer della pagina dove-siamo.
# Uso: python3 tools/genvicino.py  (dalla radice del repo). Poi commit + push.
# Le distanze sono calcolate con percorso a piedi OSM (routing.openstreetmap.de, 15/12/2026) e coordinate OSM.
import re, os, json, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://interno1.it'
src = open(ROOT + '/dove-siamo/index.html', encoding='utf-8').read()

head_css = src[src.index('<style>'):src.index('</style>') + 8]
header = src[src.index('<header>'):src.index('</header>') + 9]
footer = src[src.index('<footer>'):src.index('</footer>') + 9]
menu_script = re.search(r'<script>\s*\(function\(\)\{\s*var btn = document.getElementById\(\'menuToggle\'\).*?</script>', src, re.S).group(0)
gtag = src[src.index('<script async src="https://www.googletagmanager'):]
gtag = gtag[:gtag.index('</script>', gtag.index('</script>') + 9) + 9]

EXTRA_CSS = """
<style>
  .vp-wrap{max-width:900px;margin:0 auto;padding:3rem 5vw;}
  .vp-wrap h2{font-family:'Fraunces',serif;font-weight:500;font-size:1.6rem;margin:2.2rem 0 .9rem;}
  .vp-wrap p,.vp-wrap li{font-size:1rem;line-height:1.65;}
  .vp-wrap ul{margin:.4rem 0 1rem 1.2rem;}
  .vp-table{width:100%;border-collapse:collapse;margin:1rem 0 1.4rem;background:#fff;border-radius:12px;overflow:hidden;}
  .vp-table th,.vp-table td{padding:.8rem 1rem;text-align:left;border-bottom:1px solid #e6dcc6;font-size:.95rem;}
  .vp-table th{background:var(--notte);color:#fff;font-weight:500;}
  .vp-table td a{color:#9a5b1f;}
  .vp-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:1rem 0 .4rem;}
  .vp-scroll .vp-table{margin:0;}
  @media(max-width:600px){.vp-table th,.vp-table td{padding:.5rem .4rem;font-size:.78rem;}.vp-wrap{padding:2rem 5vw;}}
  .vp-note{font-size:.88rem;opacity:.8;}
  .vp-cta{display:inline-block;margin:.6rem .6rem .6rem 0;padding:.8rem 1.4rem;border-radius:999px;background:#FF6628;color:#fff;text-decoration:none;font-weight:500;}
  .vp-cta.alt{background:var(--notte);}
  .vp-faq details{background:#fff;border-radius:10px;padding:.9rem 1.1rem;margin:.6rem 0;}
  .vp-faq summary{cursor:pointer;font-weight:500;}
  .vp-faq p{margin-top:.6rem;}
</style>
"""

def apple(dest_lat, dest_lon, name, src_lat, src_lon):
    return ('https://maps.apple.com/?saddr=%s,%s&daddr=%s,%s&dirflg=w' % (src_lat, src_lon, dest_lat, dest_lon))

CAMP = (41.9085842, 12.5216869)
LOR = (41.9108676, 12.5285824)
POI = {
    'policlinico': (41.9064570, 12.5121255),
    'sapienza': (41.9035004, 12.5147689),
    'tiburtina': (41.9111900, 12.5315602),
    'tibus': (41.9092965, 12.5281792),
}

def link(c, p, label):
    return '<a href="%s" rel="noopener">%s</a>' % (apple(POI[p][0], POI[p][1], label, c[0], c[1]), label)

PAGES = {}

# ---------------- ITALIANO ----------------
PAGES[('sapienza', 'it')] = dict(
    slug='vicino-sapienza-policlinico',
    title='B&B vicino a Sapienza e Policlinico Umberto I, Roma — InternoUno',
    desc='B&B a Roma a circa 15 minuti a piedi da Sapienza e dal Policlinico Umberto I. Camere con angolo cottura, self check-in H24, animali ammessi. Prenota diretto.',
    eyebrow='Piazza Bologna · Via Campaldino 6',
    h1='B&B vicino a Sapienza e Policlinico Umberto I',
    sub='Per studenti, docenti, medici e familiari di chi è ricoverato: due indirizzi vicino a metro B, con camere comode per soggiorni brevi e lunghi.',
    body="""
<p>InternoUno è un B&amp;B a Roma tra Piazza Bologna e la Stazione Tiburtina. Dalla sede di <strong>Via Campaldino 6</strong> si raggiungono a piedi la città universitaria della <strong>Sapienza</strong> e il <strong>Policlinico Umberto I</strong>. Chi viene a Roma per un esame, un convegno, una visita o per assistere un familiare ricoverato trova camere private con bagno, aria condizionata, smart TV con Netflix e angolo cottura.</p>

<h2>Quanto distiamo</h2>
<table class="vp-table">
<tr><th>Da</th><th>A</th><th>A piedi</th><th>Indicazioni</th></tr>
<tr><td>Via Campaldino 6</td><td>Policlinico Umberto I (ingresso Viale del Policlinico 155)</td><td>circa 1,2 km · 16 min</td><td>__A_CAMP_POLI__</td></tr>
<tr><td>Via Campaldino 6</td><td>Sapienza (Piazzale Aldo Moro)</td><td>circa 1,1 km · 15 min</td><td>__A_CAMP_SAP__</td></tr>
<tr><td>Via Lorenzo il Magnifico 158</td><td>Policlinico Umberto I</td><td>circa 1,9 km · 26 min</td><td>__A_LOR_POLI__</td></tr>
<tr><td>Via Lorenzo il Magnifico 158</td><td>Sapienza</td><td>circa 1,8 km · 24 min</td><td>__A_LOR_SAP__</td></tr>
</table>
<p class="vp-note">Distanze calcolate sul percorso a piedi. Il Policlinico e la Sapienza sono molto estesi: la distanza cambia in base al padiglione o alla facoltà.</p>

<h2>Con la metro B</h2>
<p>Il Policlinico ha la sua fermata sulla linea B, a una sola fermata da Piazza Bologna. Dalla sede di Via Lorenzo il Magnifico, che è proprio all'uscita della metro B Tiburtina, bastano due fermate per arrivare al Policlinico. Per la Sapienza la fermata più comoda è Policlinico o Castro Pretorio.</p>

<h2>Cosa c'è in camera</h2>
<ul>
<li>Bagno privato, aria condizionata, smart TV con Netflix incluso</li>
<li>Angolo cottura: utile se resti più giorni e vuoi prepararti da mangiare</li>
<li>Self check-in H24: puoi arrivare tardi, anche dopo una giornata in ospedale o un viaggio lungo</li>
<li>Animali ammessi gratuitamente</li>
<li>Colazione non inclusa (bar a 50 m)</li>
</ul>

<p><a class="vp-cta" href="/prenota/">Prenota direttamente</a><a class="vp-cta alt" href="/camere/#campaldino">Camere Via Campaldino</a><a class="vp-cta alt" href="/camere/#lorenzo">Camere Deluxe</a></p>

<h2>Domande frequenti</h2>
<div class="vp-faq">
<details><summary>Quanto dista il B&amp;B dal Policlinico Umberto I?</summary><p>Da Via Campaldino 6 circa 1,2 km a piedi (16 minuti) fino all'ingresso di Viale del Policlinico 155. Con la metro B la fermata Policlinico è a una fermata da Piazza Bologna.</p></details>
<details><summary>Sono vicino alla Sapienza?</summary><p>Da Via Campaldino 6 si arriva a piedi a Piazzale Aldo Moro in circa 15 minuti (circa 1,1 km).</p></details>
<details><summary>Posso restare più giorni se assisto un familiare ricoverato?</summary><p>Sì. Le camere hanno angolo cottura e bagno privato. Per soggiorni lunghi scrivici su WhatsApp al +39 392 299 9914 per verificare disponibilità e condizioni.</p></details>
<details><summary>Si può arrivare in tarda serata?</summary><p>Sì, il self check-in è attivo 24 ore su 24.</p></details>
</div>
""",
    faq=[
        ('Quanto dista il B&B dal Policlinico Umberto I?', "Da Via Campaldino 6 circa 1,2 km a piedi (16 minuti) fino all'ingresso di Viale del Policlinico 155. Con la metro B la fermata Policlinico è a una fermata da Piazza Bologna."),
        ('Sono vicino alla Sapienza?', "Da Via Campaldino 6 si arriva a piedi a Piazzale Aldo Moro in circa 15 minuti (circa 1,1 km)."),
        ('Posso restare più giorni se assisto un familiare ricoverato?', "Sì. Le camere hanno angolo cottura e bagno privato. Per soggiorni lunghi scrivici su WhatsApp al +39 392 299 9914 per verificare disponibilità e condizioni."),
        ('Si può arrivare in tarda serata?', 'Sì, il self check-in è attivo 24 ore su 24.'),
    ],
    maps={'A_CAMP_POLI': (CAMP, 'policlinico'), 'A_CAMP_SAP': (CAMP, 'sapienza'), 'A_LOR_POLI': (LOR, 'policlinico'), 'A_LOR_SAP': (LOR, 'sapienza')},
    mapword='Mappe',
)

PAGES[('tiburtina', 'it')] = dict(
    slug='vicino-stazione-tiburtina-tibus',
    title='B&B vicino alla Stazione Tiburtina e a TIBUS, Roma — InternoUno',
    desc='B&B a Roma a 5 minuti a piedi dalla Stazione Tiburtina e dall\'autostazione TIBUS, proprio all\'uscita della metro B. Self check-in H24. Prenota diretto.',
    eyebrow='Via Lorenzo il Magnifico 158 · Via Campaldino 6',
    h1='B&B vicino alla Stazione Tiburtina e a TIBUS',
    sub='Se arrivi in treno o in autobus a lunga percorrenza, Roma Tiburtina è a pochi passi dalla sede Deluxe.',
    body="""
<p>La sede <strong>InternoUno Deluxe, in Via Lorenzo il Magnifico 158</strong>, è proprio all'uscita della metro B Tiburtina, di fronte alla stazione. Comoda se arrivi con treni Alta Velocità e regionali, con gli autobus di lunga percorrenza dell'autostazione TIBUS, o se hai una partenza all'alba.</p>

<h2>Distanze a piedi</h2>
<table class="vp-table">
<tr><th>Da</th><th>A</th><th>A piedi</th><th>Indicazioni</th></tr>
<tr><td>Via Lorenzo il Magnifico 158</td><td>Stazione Roma Tiburtina</td><td>circa 400 m · 5 min</td><td>__A_LOR_TIB__</td></tr>
<tr><td>Via Lorenzo il Magnifico 158</td><td>Autostazione TIBUS</td><td>circa 300 m · 4 min</td><td>__A_LOR_TIBUS__</td></tr>
<tr><td>Via Campaldino 6</td><td>Autostazione TIBUS</td><td>circa 700 m · 9 min</td><td>__A_CAMP_TIBUS__</td></tr>
<tr><td>Via Campaldino 6</td><td>Stazione Roma Tiburtina</td><td>circa 1 km · 14 min</td><td>__A_CAMP_TIB__</td></tr>
</table>
<p class="vp-note">Distanze calcolate sul percorso a piedi.</p>

<h2>Dalla stazione alla camera</h2>
<ul>
<li><strong>Treno:</strong> scendi a Roma Tiburtina e raggiungi Via Lorenzo il Magnifico 158 a piedi in circa 5 minuti.</li>
<li><strong>Autobus a lunga percorrenza:</strong> l'autostazione TIBUS è a circa 300 m dalla sede Deluxe.</li>
<li><strong>Metro B:</strong> dalla fermata Tiburtina sei a Termini in 4 fermate (circa 10 minuti), con fermata intermedia a Piazza Bologna e Policlinico.</li>
<li><strong>Transfer dall'aeroporto:</strong> servizio privato a 65 € fino a 4 persone; scrivici con aeroporto, numero di volo e orario.</li>
</ul>

<h2>Perché è comodo per chi viaggia</h2>
<ul>
<li>Self check-in H24: nessun problema con arrivi tardi o partenze prima dell'alba</li>
<li>Camere con terrazza privata e angolo cottura (Deluxe), aria condizionata e smart TV con Netflix</li>
<li>Animali ammessi gratuitamente</li>
<li>Colazione non inclusa (bar a 50 m)</li>
</ul>

<p><a class="vp-cta" href="/prenota/">Prenota direttamente</a><a class="vp-cta alt" href="/camere/#lorenzo">Camere Deluxe</a><a class="vp-cta alt" href="/dove-siamo/">Come raggiungerci</a></p>

<h2>Domande frequenti</h2>
<div class="vp-faq">
<details><summary>Quanto dista il B&amp;B dalla Stazione Tiburtina?</summary><p>La sede Deluxe, in Via Lorenzo il Magnifico 158, è a circa 400 m a piedi (5 minuti). La sede di Via Campaldino 6 è a circa 1 km (14 minuti).</p></details>
<details><summary>Dove si trova TIBUS rispetto al B&amp;B?</summary><p>L'autostazione TIBUS è a circa 300 m dalla sede Deluxe e a circa 700 m da Via Campaldino 6.</p></details>
<details><summary>Come arrivo a Termini dal B&amp;B?</summary><p>Con la metro B da Tiburtina sono 4 fermate, circa 10 minuti.</p></details>
<details><summary>Posso fare il check-in a tarda notte?</summary><p>Sì, il self check-in è attivo 24 ore su 24.</p></details>
</div>
""",
    faq=[
        ('Quanto dista il B&B dalla Stazione Tiburtina?', 'La sede Deluxe, in Via Lorenzo il Magnifico 158, è a circa 400 m a piedi (5 minuti). La sede di Via Campaldino 6 è a circa 1 km (14 minuti).'),
        ('Dove si trova TIBUS rispetto al B&B?', "L'autostazione TIBUS è a circa 300 m dalla sede Deluxe e a circa 700 m da Via Campaldino 6."),
        ('Come arrivo a Termini dal B&B?', 'Con la metro B da Tiburtina sono 4 fermate, circa 10 minuti.'),
        ('Posso fare il check-in a tarda notte?', 'Sì, il self check-in è attivo 24 ore su 24.'),
    ],
    maps={'A_LOR_TIB': (LOR, 'tiburtina'), 'A_LOR_TIBUS': (LOR, 'tibus'), 'A_CAMP_TIBUS': (CAMP, 'tibus'), 'A_CAMP_TIB': (CAMP, 'tiburtina')},
    mapword='Mappe',
)

# ---------------- ENGLISH ----------------
PAGES[('sapienza', 'en')] = dict(
    slug='near-sapienza-policlinico',
    title='B&B near Sapienza University and Policlinico Umberto I, Rome — InternoUno',
    desc='B&B in Rome about 15 minutes on foot from Sapienza University and Policlinico Umberto I hospital. Rooms with kitchenette, 24/7 self check-in, pets welcome. Book direct.',
    eyebrow='Piazza Bologna · Via Campaldino 6',
    h1='B&B near Sapienza University and Policlinico Umberto I',
    sub='For students, academics, doctors and relatives of hospital patients: two addresses by Metro B, with comfortable rooms for short and long stays.',
    body="""
<p>InternoUno is a B&amp;B in Rome between Piazza Bologna and Tiburtina Station. From our <strong>Via Campaldino 6</strong> address you can walk to the <strong>Sapienza</strong> university campus and to <strong>Policlinico Umberto I</strong> hospital. Whether you are in Rome for an exam, a conference, a medical visit or to support a relative in hospital, you will find private rooms with bathroom, air conditioning, smart TV with Netflix and a kitchenette.</p>

<h2>How far we are</h2>
<table class="vp-table">
<tr><th>From</th><th>To</th><th>On foot</th><th>Directions</th></tr>
<tr><td>Via Campaldino 6</td><td>Policlinico Umberto I (entrance Viale del Policlinico 155)</td><td>about 1.2 km · 16 min</td><td>__A_CAMP_POLI__</td></tr>
<tr><td>Via Campaldino 6</td><td>Sapienza (Piazzale Aldo Moro)</td><td>about 1.1 km · 15 min</td><td>__A_CAMP_SAP__</td></tr>
<tr><td>Via Lorenzo il Magnifico 158</td><td>Policlinico Umberto I</td><td>about 1.9 km · 26 min</td><td>__A_LOR_POLI__</td></tr>
<tr><td>Via Lorenzo il Magnifico 158</td><td>Sapienza</td><td>about 1.8 km · 24 min</td><td>__A_LOR_SAP__</td></tr>
</table>
<p class="vp-note">Distances are walking routes. The hospital and the university are large: the walk changes depending on the ward or faculty.</p>

<h2>By Metro B</h2>
<p>Policlinico has its own Metro B station, one stop from Piazza Bologna. Our Via Lorenzo il Magnifico address is right at the Tiburtina Metro B exit, two stops from Policlinico. For Sapienza, the most convenient stations are Policlinico or Castro Pretorio.</p>

<h2>What you get in the room</h2>
<ul>
<li>Private bathroom, air conditioning, smart TV with Netflix included</li>
<li>Kitchenette: handy if you stay several days and want to cook</li>
<li>24/7 self check-in: arrive late, even after a long day at the hospital or a long journey</li>
<li>Pets welcome at no extra charge</li>
<li>Breakfast not included (café 50 m away)</li>
</ul>

<p><a class="vp-cta" href="/en/prenota/">Book direct</a><a class="vp-cta alt" href="/en/camere/#campaldino">Rooms Via Campaldino</a><a class="vp-cta alt" href="/en/camere/#lorenzo">Deluxe rooms</a></p>

<h2>Frequently asked questions</h2>
<div class="vp-faq">
<details><summary>How far is the B&amp;B from Policlinico Umberto I?</summary><p>From Via Campaldino 6 it is about 1.2 km on foot (16 minutes) to the Viale del Policlinico 155 entrance. By Metro B the Policlinico station is one stop from Piazza Bologna.</p></details>
<details><summary>Are you close to Sapienza University?</summary><p>From Via Campaldino 6 you reach Piazzale Aldo Moro on foot in about 15 minutes (about 1.1 km).</p></details>
<details><summary>Can I stay several days if I am assisting a relative in hospital?</summary><p>Yes. Rooms have a kitchenette and a private bathroom. For long stays message us on WhatsApp at +39 392 299 9914 to check availability and conditions.</p></details>
<details><summary>Can I arrive late in the evening?</summary><p>Yes, self check-in is available 24 hours a day.</p></details>
</div>
""",
    faq=[
        ('How far is the B&B from Policlinico Umberto I?', 'From Via Campaldino 6 it is about 1.2 km on foot (16 minutes) to the Viale del Policlinico 155 entrance. By Metro B the Policlinico station is one stop from Piazza Bologna.'),
        ('Are you close to Sapienza University?', 'From Via Campaldino 6 you reach Piazzale Aldo Moro on foot in about 15 minutes (about 1.1 km).'),
        ('Can I stay several days if I am assisting a relative in hospital?', 'Yes. Rooms have a kitchenette and a private bathroom. For long stays message us on WhatsApp at +39 392 299 9914 to check availability and conditions.'),
        ('Can I arrive late in the evening?', 'Yes, self check-in is available 24 hours a day.'),
    ],
    maps={'A_CAMP_POLI': (CAMP, 'policlinico'), 'A_CAMP_SAP': (CAMP, 'sapienza'), 'A_LOR_POLI': (LOR, 'policlinico'), 'A_LOR_SAP': (LOR, 'sapienza')},
    mapword='Maps',
)

PAGES[('tiburtina', 'en')] = dict(
    slug='near-tiburtina-station-tibus',
    title='B&B near Tiburtina Station and TIBUS coach station, Rome — InternoUno',
    desc='B&B in Rome 5 minutes on foot from Tiburtina Station and the TIBUS coach station, right at the Metro B exit. 24/7 self check-in. Book direct.',
    eyebrow='Via Lorenzo il Magnifico 158 · Via Campaldino 6',
    h1='B&B near Tiburtina Station and TIBUS coach station',
    sub='Arriving by train or long-distance coach? Roma Tiburtina is a few steps from our Deluxe address.',
    body="""
<p>Our <strong>InternoUno Deluxe at Via Lorenzo il Magnifico 158</strong> is right at the Tiburtina Metro B exit, across from the station. It suits you if you arrive on high-speed or regional trains, on long-distance coaches at the TIBUS terminal, or if you have a very early departure.</p>

<h2>Walking distances</h2>
<table class="vp-table">
<tr><th>From</th><th>To</th><th>On foot</th><th>Directions</th></tr>
<tr><td>Via Lorenzo il Magnifico 158</td><td>Roma Tiburtina Station</td><td>about 400 m · 5 min</td><td>__A_LOR_TIB__</td></tr>
<tr><td>Via Lorenzo il Magnifico 158</td><td>TIBUS coach station</td><td>about 300 m · 4 min</td><td>__A_LOR_TIBUS__</td></tr>
<tr><td>Via Campaldino 6</td><td>TIBUS coach station</td><td>about 700 m · 9 min</td><td>__A_CAMP_TIBUS__</td></tr>
<tr><td>Via Campaldino 6</td><td>Roma Tiburtina Station</td><td>about 1 km · 14 min</td><td>__A_CAMP_TIB__</td></tr>
</table>
<p class="vp-note">Distances are walking routes.</p>

<h2>From the station to your room</h2>
<ul>
<li><strong>Train:</strong> get off at Roma Tiburtina and walk to Via Lorenzo il Magnifico 158 in about 5 minutes.</li>
<li><strong>Long-distance coach:</strong> the TIBUS terminal is about 300 m from the Deluxe address.</li>
<li><strong>Metro B:</strong> from Tiburtina you reach Termini in 4 stops (about 10 minutes), via Piazza Bologna and Policlinico.</li>
<li><strong>Airport transfer:</strong> private service at 65 € for up to 4 people; message us with airport, flight number and time.</li>
</ul>

<h2>Why it works for travellers</h2>
<ul>
<li>24/7 self check-in: late arrivals and pre-dawn departures are no problem</li>
<li>Rooms with private terrace and kitchenette (Deluxe), air conditioning and smart TV with Netflix</li>
<li>Pets welcome at no extra charge</li>
<li>Breakfast not included (café 50 m away)</li>
</ul>

<p><a class="vp-cta" href="/en/prenota/">Book direct</a><a class="vp-cta alt" href="/en/camere/#lorenzo">Deluxe rooms</a><a class="vp-cta alt" href="/en/dove-siamo/">How to find us</a></p>

<h2>Frequently asked questions</h2>
<div class="vp-faq">
<details><summary>How far is the B&amp;B from Tiburtina Station?</summary><p>The Deluxe address, Via Lorenzo il Magnifico 158, is about 400 m on foot (5 minutes). Via Campaldino 6 is about 1 km (14 minutes).</p></details>
<details><summary>Where is TIBUS in relation to the B&amp;B?</summary><p>The TIBUS coach station is about 300 m from the Deluxe address and about 700 m from Via Campaldino 6.</p></details>
<details><summary>How do I get to Termini from the B&amp;B?</summary><p>By Metro B from Tiburtina it is 4 stops, about 10 minutes.</p></details>
<details><summary>Can I check in late at night?</summary><p>Yes, self check-in is available 24 hours a day.</p></details>
</div>
""",
    faq=[
        ('How far is the B&B from Tiburtina Station?', 'The Deluxe address, Via Lorenzo il Magnifico 158, is about 400 m on foot (5 minutes). Via Campaldino 6 is about 1 km (14 minutes).'),
        ('Where is TIBUS in relation to the B&B?', 'The TIBUS coach station is about 300 m from the Deluxe address and about 700 m from Via Campaldino 6.'),
        ('How do I get to Termini from the B&B?', 'By Metro B from Tiburtina it is 4 stops, about 10 minutes.'),
        ('Can I check in late at night?', 'Yes, self check-in is available 24 hours a day.'),
    ],
    maps={'A_LOR_TIB': (LOR, 'tiburtina'), 'A_LOR_TIBUS': (LOR, 'tibus'), 'A_CAMP_TIBUS': (CAMP, 'tibus'), 'A_CAMP_TIB': (CAMP, 'tiburtina')},
    mapword='Maps',
)

# slug alternates
SLUGS = {('sapienza', 'it'): 'vicino-sapienza-policlinico', ('sapienza', 'en'): 'near-sapienza-policlinico',
         ('tiburtina', 'it'): 'vicino-stazione-tiburtina-tibus', ('tiburtina', 'en'): 'near-tiburtina-station-tibus'}

def page_url(key, lang):
    s = SLUGS[(key, lang)]
    return SITE + ('/' + s + '/' if lang == 'it' else '/en/' + s + '/')

def build(key, lang):
    P = PAGES[(key, lang)]
    other = 'en' if lang == 'it' else 'it'
    url = page_url(key, lang)
    body = P['body'].replace('<table class="vp-table">','<div class="vp-scroll"><table class="vp-table">').replace('</table>','</table></div>')
    for k, (c, p) in P['maps'].items():
        body = body.replace('__' + k + '__', '<a href="%s" rel="noopener">%s</a>' % (apple(POI[p][0], POI[p][1], p, c[0], c[1]), P['mapword']))
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in P['faq']]}
    t = html.escape(P['title'], quote=True)
    d = html.escape(P['desc'], quote=True)
    hl = (header
          if lang == 'it'
          else re.sub(r'href="/(?!assets)([^"]*)"', lambda m: ('href="/en/' + m.group(1) + '"' if os.path.exists(os.path.join(ROOT,'en',m.group(1),'index.html')) else m.group(0)) if m.group(1) else 'href="/en/"', header))
    hl = hl.replace('class="on" ', '').replace(' class="on"', '')
    hl = hl.replace('<div id="iu-lang-switch"></div>', '')
    # onclick sul logo
    hl = hl.replace("location.href='/'", "location.href='/'" if lang == 'it' else "location.href='/en/'")
    out = '<!DOCTYPE html>\n<html lang="%s">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n' % lang
    out += '<title>%s</title>\n<link rel="canonical" href="%s">\n<meta name="description" content="%s">\n' % (t, url, d)
    out += '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:type" content="website">\n<meta property="og:url" content="%s">\n' % (t, d, url)
    out += '<meta property="og:image" content="%s/assets/slideshow-IMG_6381.jpg">\n<meta property="og:locale" content="%s">\n' % (SITE, 'it_IT' if lang == 'it' else 'en_US')
    out += '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n<meta name="twitter:image" content="%s/assets/slideshow-IMG_6381.jpg">\n' % (t, d, SITE)
    out += '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    out += '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Inter:wght@400;500&family=Michroma&display=swap" rel="stylesheet">\n'
    out += head_css + EXTRA_CSS + '\n'
    out += '<link rel="stylesheet" href="/assets/chat-widget.css">\n<link rel="stylesheet" href="/assets/reveal.css">\n<link rel="stylesheet" href="/assets/i18n.css">\n'
    out += gtag + '\n'
    out += '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
    out += '<link rel="alternate" hreflang="it" href="%s">\n<link rel="alternate" hreflang="en" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">\n' % (page_url(key, 'it'), page_url(key, 'en'), page_url(key, 'it'))
    out += '<script type="application/ld+json">%s</script>\n' % json.dumps(faq_ld, ensure_ascii=False)
    out += '</head>\n<body>\n<div class="nav-backdrop" id="navBackdrop"></div>\n\n' + hl + '\n\n'
    out += '<section class="page-hero">\n  <div class="eyebrow">%s</div>\n  <h1>%s</h1>\n  <p>%s</p>\n</section>\n\n' % (P['eyebrow'], html.escape(P['h1'], quote=False), P['sub'])
    out += '<main class="vp-wrap">\n' + body + '\n</main>\n'
    out += footer + '\n' + menu_script + '\n'
    out += '<script src="/assets/chat-widget.js"></script>\n<script src="/assets/reveal.js"></script>\n<script src="/assets/translations.js"></script>\n<script src="/assets/i18n.js?v=20261220"></script>\n'
    out += '<script>window.IU_FORCE_LANG="%s";</script>\n</body>\n</html>\n' % lang
    return out

for key, lang in PAGES:
    p = os.path.join(ROOT, PAGES[(key, lang)]['slug'] if lang == 'it' else 'en/' + PAGES[(key, lang)]['slug'])
    os.makedirs(p, exist_ok=True)
    open(p + '/index.html', 'w', encoding='utf-8').write(build(key, lang))
    print('scritta', p)

# sitemap: aggiunge le 4 URL (se mancano)
sm = open(ROOT + '/sitemap.xml', encoding='utf-8').read()
add = ''
for key in ('sapienza', 'tiburtina'):
    for lang in ('it', 'en'):
        u = page_url(key, lang)
        if '<loc>%s</loc>' % u in sm:
            continue
        add += ('<url><loc>%s</loc><priority>0.6</priority>\n<xhtml:link rel="alternate" hreflang="it" href="%s"/>\n'
                '<xhtml:link rel="alternate" hreflang="en" href="%s"/>\n<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>\n'
                % (u, page_url(key, 'it'), page_url(key, 'en'), page_url(key, 'it')))
if add:
    sm = sm.replace('</urlset>', add + '</urlset>')
    open(ROOT + '/sitemap.xml', 'w', encoding='utf-8').write(sm)
    print('sitemap aggiornata')

# nelle pagine in lingua (en, es, fr, de, pt, zh) i link "vicino a" puntano alle versioni inglesi
for lg in ('en','es','fr','de','pt','zh'):
    f=os.path.join(ROOT,lg,'dove-siamo','index.html')
    if os.path.exists(f):
        x=open(f,encoding='utf-8').read()
        x2=x.replace('href="/vicino-sapienza-policlinico/"','href="/en/near-sapienza-policlinico/"').replace('href="/vicino-stazione-tiburtina-tibus/"','href="/en/near-tiburtina-station-tibus/"')
        if x2!=x: open(f,'w',encoding='utf-8').write(x2)
