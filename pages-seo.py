# Oisellerie Ange : genere les pages SEO a partir de index.html (en-tete, pied et sections reutilises),
# plus sitemap.xml, robots.txt et 404.html.
# Usage : python -I pages-seo.py   (relancer apres toute modification de index.html)
import io, json, os, re

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://shigyn.github.io/oisellerieange/'
DOSSIER = '/oisellerieange/'    # chemin du site sur GitHub Pages (pour la page 404)
APERCU = True                   # False a la mise en ligne : robots.txt ouvert

# Ancres de l'accueil qui deviennent des pages dediees
MENU = {'#oiseaux': 'oiseaux/', '#boutique': 'boutique/', '#magasin': 'magasin/', '#conseils': 'conseils/'}
# Ancres qui restent sur l'accueil (depuis une sous-page : ../#ancre)
ANCRES_ACCUEIL = ('#faq', '#contact')
ETIQUETTE = 'sur-titre'
CTA = '<a class="bouton bouton-plein" href="tel:+33493146068">Appeler : 04 93 14 60 68</a>'
BOUTON_404 = 'bouton bouton-plein'

FAQ_OISEAUX = [
    ('Quels oiseaux trouve-t-on à l’Oisellerie Ange ?', 'Des oiseaux de cage et de volière : canaris, perruches ondulées, inséparables, calopsittes et diamants mandarins, selon les arrivages. Les oiseaux disponibles sont mis à jour sur le site.'),
    ('Peut-on acheter un oiseau en ligne et se le faire livrer ?', 'Non. Un oiseau ne voyage pas par colis : il se choisit au magasin, 11 rue Léotardi à Nice, où l’on vous explique comment bien l’installer. Appelez avant de passer pour savoir s’il est toujours là.'),
    ('Quel oiseau choisir pour débuter ?', 'Le canari et la perruche ondulée sont les plus simples à vivre. Les perruches, les inséparables et les diamants préfèrent vivre à deux ou en groupe ; un canari mâle seul chante très bien.'),
]
FAQ_BOUTIQUE = [
    ('Que peut-on commander en ligne ?', 'Les graines et mélanges, les cages, les jouets et accessoires, les compléments et les vitamines. Les oiseaux, eux, se choisissent uniquement en magasin.'),
    ('Livraison ou retrait au magasin ?', 'Au choix : la commande est livrée chez vous, ou préparée pour un retrait gratuit au magasin, rue Léotardi à Nice.'),
    ('Quelles graines pour un canari ou une perruche ?', 'Un mélange adapté à l’espèce : alpiste, navette et niger pour les canaris, millets et avoine pour les perruches et les inséparables. On vous conseille volontiers par téléphone.'),
]
FAQ_MAGASIN = [
    ('Où se trouve l’Oisellerie Ange ?', 'Au 11 rue Léotardi, à Nice (Alpes-Maritimes).'),
    ('Faut-il appeler avant de venir ?', 'C’est conseillé, surtout pour un oiseau précis : un appel au 04 93 14 60 68 permet de savoir s’il est toujours disponible.'),
    ('Peut-on demander conseil sans acheter ?', 'Bien sûr. Alimentation, cage, cohabitation, soins : les conseils font partie de la maison.'),
]
FAQ_CONSEILS = [
    ('Quelle taille de cage pour un canari ou une perruche ?', 'La plus grande possible, et surtout plus longue que haute : les oiseaux volent à l’horizontale. Pour un couple de perruches, comptez au moins 80 cm de long.'),
    ('Que donner à manger à un oiseau de cage ?', 'Un mélange de graines adapté à l’espèce, un peu de verdure fraîche bien lavée, un os de seiche pour le calcium et de l’eau propre changée chaque jour. Jamais d’avocat ni de chocolat.'),
    ('Un oiseau peut-il vivre seul ?', 'Les perruches, les inséparables et les diamants mandarins sont des oiseaux sociaux : ils vivent mieux à deux ou en groupe. Le canari mâle, lui, s’accommode bien de la vie seul et chante davantage.'),
]

PAGES = [
    dict(chemin='oiseaux/', titre='Canaris, perruches, inséparables à Nice : les oiseaux disponibles | Oisellerie Ange',
         description='Canaris, perruches ondulées, inséparables, calopsittes et diamants mandarins disponibles à l’Oisellerie Ange, 11 rue Léotardi à Nice. À choisir en magasin, avec des conseils.',
         sur='Les oiseaux', h1='Les oiseaux disponibles à Nice',
         intro='Canaris, perruches, inséparables, calopsittes, diamants : ils se choisissent au magasin, rue Léotardi, jamais par colis.',
         blocs=[('section', 'oiseaux', None), ('section', 'conseils', None)], faq=FAQ_OISEAUX, fil='Les oiseaux'),
    dict(chemin='boutique/', titre='Graines, cages et accessoires pour oiseaux, livrés ou à retirer à Nice | Oisellerie Ange',
         description='Graines pour canaris et perruches, cages, jouets, vitamines et os de seiche : commandez en ligne à l’Oisellerie Ange, livraison ou retrait gratuit au magasin à Nice.',
         sur='La boutique', h1='Graines, cages et accessoires pour oiseaux',
         intro='Tout ce qu’il faut pour vos oiseaux, à commander en ligne : livré chez vous ou prêt à retirer rue Léotardi.',
         blocs=[('section', 'boutique', None)], faq=FAQ_BOUTIQUE, fil='La boutique'),
    dict(chemin='magasin/', titre='Oisellerie à Nice, 11 rue Léotardi : adresse et téléphone | Oisellerie Ange',
         description='L’Oisellerie Ange, 11 rue Léotardi à Nice : oiseaux, graines, cages et accessoires, avec les conseils d’un passionné. Téléphone 04 93 14 60 68.',
         sur='Le magasin', h1='Une oisellerie au cœur de Nice',
         intro='Venez voir les oiseaux, poser vos questions et repartir avec tout ce qu’il faut pour bien les installer.',
         blocs=[('section', 'magasin', None), ('section', 'contact', None)], faq=FAQ_MAGASIN, fil='Le magasin'),
    dict(chemin='conseils/', titre='Bien accueillir un canari ou une perruche : cage, nourriture, compagnie | Oisellerie Ange Nice',
         description='Taille de cage, alimentation, oiseau seul ou à deux : les conseils de l’Oisellerie Ange, 11 rue Léotardi à Nice, avant d’adopter un canari, une perruche ou des inséparables.',
         sur='Conseils', h1='Bien accueillir son oiseau',
         intro='Trois questions à se poser avant d’adopter, et nos réponses de passionnés. Pour le reste, passez nous voir rue Léotardi.',
         blocs=[('section', 'conseils', None), ('section', 'contact', None)], faq=FAQ_CONSEILS, fil='Conseils'),
]

NL = '\n'

# ------------------------------------------------------------------ outils
def element(html, tag, ident):
    m = re.search(r'<%s\b[^>]*\bid="%s"[^>]*>' % (tag, re.escape(ident)), html)
    if not m:
        raise SystemExit('introuvable : %s#%s' % (tag, ident))
    pos, prof = m.end(), 1
    motif = re.compile(r'<(/?)%s\b' % tag)
    while prof:
        n = motif.search(html, pos)
        prof += -1 if n.group(1) else 1
        pos = n.end()
    return html[m.start():html.index('>', pos) + 1]

def pages_cibles():
    return set(v.split('#')[0] for v in MENU.values())

def reecrire_liens(bloc, prefixe):
    """Ancres devenues pages -> prefixe + page ; pages deja relatives -> prefixe + page ; ancres de l'accueil -> prefixe + ancre."""
    for ancre, page in MENU.items():
        bloc = bloc.replace('href="%s"' % ancre, 'href="%s%s"' % (prefixe, page))
    if prefixe:
        for page in pages_cibles():
            bloc = re.sub(r'href="(?!\.\./|https?:)%s' % re.escape(page), 'href="%s%s' % (prefixe, page), bloc)
        for ancre in ANCRES_ACCUEIL:
            bloc = bloc.replace('href="%s"' % ancre, 'href="%s%s"' % (prefixe, ancre))
        bloc = bloc.replace('href="#haut"', 'href="%s"' % prefixe)
    return bloc

def faq_html(faq):
    items = (NL + '      ').join('<details class="revele"><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    return ('  <section class="faq">' + NL + '    <h2 class="faq-titre revele">Questions fréquentes</h2>' + NL
            + '    <div class="faq-liste">' + NL + '      ' + items + NL + '    </div>' + NL + '  </section>')

def jsonld(o):
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)

def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    io.open(chemin, 'w', encoding='utf-8', newline='').write(texte)

# ------------------------------------------------------------------ accueil
src = io.open(os.path.join(ICI, 'index.html'), encoding='utf-8').read()
tete = src[src.index('<header class="tete"'):src.index('</header>') + 9]
accueil = src.replace(tete, reecrire_liens(tete, ''))
if 'rel="canonical"' not in accueil:
    accueil = accueil.replace('<meta name="description"', '<link rel="canonical" href="%s">' % SITE + NL + '<meta name="description"', 1)
ecrire(os.path.join(ICI, 'index.html'), accueil)
src = accueil

head = src[:src.index('</head>')]
head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', head, flags=re.S)
head = re.sub(r'<link rel="canonical" href="[^"]*">\n?', '', head)
corps_debut = src[src.index('<body>'):src.index('<main id="haut">')]
corps_fin = src[src.index('</main>'):]

def entete_page(titre, description, canonical, prefixe_css):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % titre, h)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % description, h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % titre, h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % description, h)
    if canonical:
        h = h.replace('<meta name="description"', '<link rel="canonical" href="%s">' % canonical + NL + '<meta name="description"', 1)
    return re.sub(r'href="style\.css', 'href="%sstyle.css' % prefixe_css, h)

# ------------------------------------------------------------------ sous-pages
for p in PAGES:
    r = '../'
    h = entete_page(p['titre'], p['description'], SITE + p['chemin'], r)
    ld = [
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Accueil', 'item': SITE},
            {'@type': 'ListItem', 'position': 2, 'name': p['fil'], 'item': SITE + p['chemin']}]},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in p['faq']]},
    ]
    h += NL.join(jsonld(o) for o in ld) + NL

    debut = reecrire_liens(corps_debut, r)
    actuelle = 'href="%s%s"' % (r, p['chemin'])
    debut = debut.replace(actuelle, actuelle + ' aria-current="page"', 1)

    blocs = []
    for tag, ident, enveloppe in p['blocs']:
        b = element(src, tag, ident)
        b = ('  <section class="%s">' % enveloppe + NL + '    ' + b + NL + '  </section>') if enveloppe else '  ' + b
        blocs.append(reecrire_liens(b, r))

    entete = ('  <nav class="ariane" aria-label="Fil d’Ariane"><a href="%s">Accueil</a><span aria-current="page">%s</span></nav>' % (r, p['fil']) + NL
              + '  <header class="page-entete">' + NL
              + '    <p class="%s">%s</p>' % (ETIQUETTE, p['sur']) + NL
              + '    <h1>%s</h1>' % p['h1'] + NL
              + '    <p>%s</p>' % p['intro'] + NL
              + '    ' + CTA + NL + '  </header>')
    fin = corps_fin.replace('src="app.js', 'src="%sapp.js' % r)
    blocs = [b.replace('src="photos/', 'src="%sphotos/' % r) for b in blocs]
    html = (h + '</head>' + NL + debut + '<main id="haut">' + NL + entete + NL + NL
            + (NL + NL).join(blocs) + NL + NL + faq_html(p['faq']) + NL + fin)
    ecrire(os.path.join(ICI, p['chemin'], 'index.html'), html)

# ------------------------------------------------------------------ sitemap, robots, 404
urls = [SITE] + [SITE + p['chemin'] for p in PAGES]
ecrire(os.path.join(ICI, 'sitemap.xml'),
       '<?xml version="1.0" encoding="UTF-8"?>' + NL + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + NL
       + NL.join('  <url><loc>%s</loc></url>' % u for u in urls) + NL + '</urlset>' + NL)

robots = ('# Apercu : site cache aux moteurs. A la mise en ligne, mettre APERCU = False dans pages-seo.py.' + NL
          + 'User-agent: *' + NL + 'Disallow: /' + NL) if APERCU else ('User-agent: *' + NL + 'Allow: /' + NL)
ecrire(os.path.join(ICI, 'robots.txt'), robots + NL + 'Sitemap: %ssitemap.xml' % SITE + NL)

h404 = entete_page('Page introuvable | ' + re.search(r'<title>(.*?)</title>', head).group(1).split(' : ')[0],
                   'Cette page n’existe pas ou a changé d’adresse.', None, DOSSIER)
if '<meta name="robots"' not in h404:
    h404 = h404.replace('<title>', '<meta name="robots" content="noindex">' + NL + '<title>', 1)
debut404 = reecrire_liens(corps_debut, DOSSIER)
html404 = (h404 + '</head>' + NL + debut404 + '<main id="haut">' + NL
           + '  <header class="page-entete page-404">' + NL
           + '    <p class="%s">Erreur 404</p>' % ETIQUETTE + NL
           + '    <h1>Cette page n’existe pas</h1>' + NL
           + '    <p>Le lien est peut-être ancien, ou la page a changé d’adresse.</p>' + NL
           + '    <a class="%s" href="%s">Revenir à l’accueil</a>' % (BOUTON_404, DOSSIER) + NL
           + '  </header>' + NL + corps_fin.replace('src="app.js', 'src="%sapp.js' % DOSSIER))
ecrire(os.path.join(ICI, '404.html'), html404)
print('%d pages + accueil, sitemap.xml, robots.txt, 404.html' % len(PAGES))
