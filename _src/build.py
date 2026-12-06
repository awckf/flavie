#!/usr/bin/env python3
"""Génère le site Cosmella (HTML statique) à partir de _src/.

    python3 _src/build.py

- _src/gabarit.html      : en-tête, menu, pied de page communs
- _src/pages/*.html      : contenu de chaque page (bloc de métadonnées en tête)
- _src/data/produits.json: le catalogue ; produit boutique.html et produits/<slug>.html

Aucune dépendance : bibliothèque standard de Python uniquement.
Pour ajouter un produit : copier un bloc dans produits.json, déposer ses photos
dans images/produits/, relancer le script.
"""
import html
import json
import os
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent
SITE = SRC.parent
DOMAINE = 'https://cosmella.fr/'   # adresse publique, pour les liens canoniques et le sitemap
WHATSAPP = '33664540566'
EMAIL = 'contact@cosmella.fr'
# chemin du site sur le serveur : « / » sur cosmella.fr, « /flavie/ » sur GitHub Pages (utilisé par la page 404)
CHEMIN_BASE = os.environ.get('CHEMIN_BASE', '/')

CATEGORIES = [  # ordre d'affichage dans la boutique
    ('bougies-naturelles', 'Bougies naturelles'),
    ('bougies-astro', 'Bougies astro'),
    ('suspension-parfumee', 'Suspensions parfumées'),
    ('diffuseur-de-voiture', 'Diffuseurs de voiture'),
    ('recharges', 'Recharges'),
    ('fondants-parfumes', 'Fondants parfumés'),
    ('coffrets', 'Coffrets'),
    ('cadeaux-personnalises', 'Cadeaux personnalisés'),
    ('ateliers-diy', 'Ateliers & DIY'),
    ('cartes-cadeaux', 'Cartes cadeaux'),
    ('cosmetiques', 'Cosmétiques'),
    ('accessoires', 'Accessoires'),
]
NOM_CAT = dict(CATEGORIES)
FAMILLES = ['Florales', 'Fruitées', 'Agrumes', 'Sucrées et Épicées', 'Boisées', 'Sans parfum']

e = html.escape
gabarit = (SRC / 'gabarit.html').read_text(encoding='utf-8')
produits = json.loads((SRC / 'data' / 'produits.json').read_text(encoding='utf-8'))
pages_generees = []


def prix(v):
    return f'{v:.2f}'.replace('.', ',').replace(',00', '') + ' €'


def prix_texte(p, court=False):
    if p['prix_min'] == p['prix_max']:
        return prix(p['prix_min'])
    return ('dès ' + prix(p['prix_min'])) if court else f"{prix(p['prix_min'])} – {prix(p['prix_max'])}"


def texte(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()


def resume_court(p, n=155):
    t = texte(p['resume']) or texte(p['description'])
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'


def vignette(src):
    v = f"images/produits/vignettes/{Path(src).stem}.webp"
    return v if (SITE / v).exists() else src


def ecrit(chemin, contenu, *, titre, description, menu='', image=None, classe='', og_type='website', donnees=''):
    racine = '../' * chemin.count('/')
    if chemin == '404.html':  # servie à n'importe quelle profondeur : liens absolus
        racine = CHEMIN_BASE
        contenu = contenu.replace('href="/', f'href="{CHEMIN_BASE}')
    url = DOMAINE + ('' if chemin == 'index.html' else chemin)
    page = gabarit
    for cle, val in {
        'titre': e(titre), 'description': e(description), 'url': url, 'racine': racine,
        'og_type': og_type, 'og_image': DOMAINE + (image or 'images/creations-parfumees-et-rechargeables-ecoresponsables.webp'),
        'classe_page': classe, 'donnees_structurees': donnees, 'contenu': contenu,
    }.items():
        page = page.replace('{{' + cle + '}}', val)
    if menu:
        page = page.replace(f'data-menu="{menu}"', f'data-menu="{menu}" aria-current="page"')
    cible = SITE / chemin
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(page, encoding='utf-8')
    pages_generees.append(chemin)


def json_ld(obj):
    return '  <script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=1) + '\n  </script>'


MAGASIN = {
    '@context': 'https://schema.org', '@type': 'Store', 'name': 'Cosmella',
    'description': 'Bougies et produits parfumés écoresponsables, rechargeables et personnalisables. Ateliers créatifs et dansés.',
    'telephone': '+' + WHATSAPP, 'email': EMAIL, 'url': DOMAINE,
    'address': {'@type': 'PostalAddress', 'streetAddress': '17 route des Aunays', 'postalCode': '37190',
                'addressLocality': 'Saché', 'addressCountry': 'FR'},
    'sameAs': ['https://www.facebook.com/profile.php?id=61555753352691', 'https://www.instagram.com/cosmella.37/',
               'https://www.youtube.com/@Cosmella-x2c/videos', 'https://www.linkedin.com/company/cosmella/'],
}


# ---------------------------------------------------------------- pages simples
def pages_simples():
    for f in sorted((SRC / 'pages').glob('*.html')):
        brut = f.read_text(encoding='utf-8')
        m = re.match(r'\s*<!--(.*?)-->\s*', brut, re.S)
        meta = dict(re.findall(r'^\s*(\w+)\s*:\s*(.+?)\s*$', m.group(1), re.M)) if m else {}
        contenu = brut[m.end():] if m else brut
        contenu = contenu.replace('{{whatsapp}}', WHATSAPP).replace('{{email}}', EMAIL)
        contenu = contenu.replace('{{cgv}}', (SRC / 'pages' / '_cgv.frag').read_text(encoding='utf-8')
                                  if '{{cgv}}' in contenu else '')
        ecrit(f.name, contenu, titre=meta.get('titre', 'Cosmella'), description=meta.get('description', ''),
              menu=meta.get('menu', ''), image=meta.get('image'), classe=meta.get('classe', ''),
              donnees=json_ld(MAGASIN) if f.stem == 'index' else '')


# ---------------------------------------------------------------- boutique
def carte_produit(p, racine=''):
    imgs = p['images']
    img1 = f'<img src="{racine}{vignette(imgs[0]["src"])}" alt="" width="480" height="480" loading="lazy">' if imgs else ''
    img2 = (f'<img class="carte-produit__survol" src="{racine}{vignette(imgs[1]["src"])}" alt="" width="480" height="480" loading="lazy">'
            if len(imgs) > 1 else '')
    badges = ''
    if not p['disponible']:
        badges += '<span class="badge badge--rupture">Victime de son succès</span>'
    elif p['nouveaute']:
        badges += '<span class="badge">Nouveau</span>'
    cat = next((NOM_CAT[c] for c, _ in CATEGORIES if c in p['categories']), '')
    rech = ' '.join([p['nom'], cat, ' '.join(p['familles']), ' '.join(v for o in p['options'] for v in o['valeurs'])])
    return (f'<li class="carte-produit" data-cats="{e(" ".join(p["categories"]))}" data-familles="{e("|".join(p["familles"]))}" '
            f'data-prix="{p["prix_min"]}" data-nouveau="{int(p["nouveaute"])}" data-slug="{e(p["slug"])}" data-recherche="{e(rech.lower())}">'
            f'<a href="{racine}produits/{e(p["slug"])}.html">'
            f'<span class="carte-produit__image">{img1}{img2}{badges}</span>'
            f'<span class="carte-produit__cat">{e(cat)}</span>'
            f'<span class="carte-produit__nom">{e(p["nom"])}</span>'
            f'<span class="carte-produit__prix">{prix_texte(p, court=True)}</span>'
            f'</a></li>')


def boutique():
    compte = {c: sum(c in p['categories'] for p in produits) for c, _ in CATEGORIES}
    puces = ['<li><button type="button" class="puce" data-cat="" aria-pressed="true">Tout<span>' + str(len(produits)) + '</span></button></li>']
    puces += [f'<li><button type="button" class="puce" data-cat="{c}" aria-pressed="false">{e(n)}<span>{compte[c]}</span></button></li>'
              for c, n in CATEGORIES if compte[c]]
    familles = ''.join(f'<option value="{e(f)}">{e(f)}</option>' for f in FAMILLES)
    cartes = '\n'.join(carte_produit(p) for p in produits)
    contenu = f'''
  <section class="entete-page entete-page--boutique">
    <div class="conteneur">
      <p class="surtitre">La boutique</p>
      <h1>Mes créations <em>parfumées</em></h1>
      <p class="chapo">Bougies naturelles, fondants, suspensions, diffuseurs et cadeaux personnalisés, coulés à la main près de Tours. Choisissez, personnalisez, et commandez en un message.</p>
    </div>
  </section>

  <section class="boutique">
    <div class="conteneur">
      <div class="filtres" role="search">
        <ul class="puces" aria-label="Catégories">{''.join(puces)}</ul>
        <div class="filtres__ligne">
          <label class="champ-recherche"><svg aria-hidden="true"><use href="#i-loupe"/></svg><span class="visuellement-cache">Rechercher</span><input type="search" id="recherche" placeholder="Rechercher une senteur, un produit…" autocomplete="off"></label>
          <label class="champ-select"><span class="visuellement-cache">Famille de senteurs</span><select id="famille"><option value="">Toutes les senteurs</option>{familles}</select></label>
          <label class="champ-select"><span class="visuellement-cache">Trier</span><select id="tri"><option value="">Mise en avant</option><option value="nouveau">Nouveautés d’abord</option><option value="prix-asc">Prix croissant</option><option value="prix-desc">Prix décroissant</option></select></label>
        </div>
        <p class="filtres__compte" id="compte" aria-live="polite">{len(produits)} créations</p>
      </div>
      <ul class="grille-produits" id="produits">
{cartes}
      </ul>
      <div class="boutique__vide" id="vide" hidden>
        <p>Aucune création ne correspond à votre recherche.</p>
        <button type="button" class="bouton bouton--contour" id="reinitialiser">Tout afficher</button>
      </div>
    </div>
  </section>

  <section class="appel-final">
    <div class="conteneur">
      <div class="appel-final__carte">
        <h2>Comment <em>commander</em> ?</h2>
        <p>Choisissez votre création et ses options, puis envoyez votre commande par WhatsApp ou par e-mail depuis la fiche produit. Je vous réponds pour confirmer la disponibilité, le total et le retrait ou l’envoi.</p>
        <div class="appel-final__actions">
          <a class="bouton" href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener"><svg><use href="#i-whatsapp"/></svg>Une question ?</a>
          <a class="bouton bouton--contour" href="personnalisation.html">La personnalisation</a>
        </div>
      </div>
    </div>
  </section>
'''
    ecrit('boutique.html', contenu, titre='Boutique | Cosmella, bougies et créations parfumées',
          description='Toutes les créations Cosmella : bougies naturelles rechargeables, bougies astro, fondants, suspensions parfumées, diffuseurs de voiture, coffrets et cadeaux personnalisés.',
          menu='boutique', classe='page-boutique')


# ---------------------------------------------------------------- fiches produit
def fiche(p):
    r = '../'
    imgs = p['images'] or [{'src': 'images/logo-cosmella-bougie-et-diffuseur.webp', 'alt': p['nom']}]
    principale = (f'<div class="galerie-produit__principale"><img id="image-principale" src="{r}{imgs[0]["src"]}" '
                  f'alt="{e(imgs[0]["alt"])}" width="800" height="800"></div>')
    miniatures = ''
    if len(imgs) > 1:
        miniatures = '<ul class="galerie-produit__miniatures">' + ''.join(
            f'<li><button type="button" data-src="{r}{im["src"]}" data-alt="{e(im["alt"])}" aria-label="Voir la photo {i + 1}"'
            f'{" aria-current=\"true\"" if i == 0 else ""}><img src="{r}{vignette(im["src"])}" alt="" width="120" height="120" loading="lazy"></button></li>'
            for i, im in enumerate(imgs)) + '</ul>'

    options = ''
    for i, o in enumerate(p['options']):
        choix = ''.join(f'<option>{e(v)}</option>' for v in o['valeurs'])
        options += (f'<label class="champ"><span>{e(o["nom"])}</span>'
                    f'<select name="{e(o["nom"])}" required><option value="">Choisir…</option>{choix}</select></label>')
    perso = any(re.search(r'ersonnalis|ravure|rénom', o['nom'] + ' '.join(o['valeurs'])) for o in p['options']) \
        or 'cadeaux-personnalises' in p['categories']
    precision = ('Votre gravure ou message (prénom, date, mot doux…)' if perso else 'Une précision ? (facultatif)')

    cat_principale = next((c for c, _ in CATEGORIES if c in p['categories']), '')
    fil = (f'<a href="{r}boutique.html?cat={cat_principale}">{e(NOM_CAT[cat_principale])}</a>' if cat_principale else '')
    voisins = [q for q in produits if q['slug'] != p['slug'] and cat_principale in q['categories']][:4]
    if len(voisins) < 4:
        voisins += [q for q in produits if q['slug'] != p['slug'] and q not in voisins][:4 - len(voisins)]

    dispo = ('' if p['disponible'] else
             '<p class="alerte">Victime de son succès : cette création est momentanément indisponible. Écrivez-moi pour connaître la prochaine fournée.</p>')
    description = f'''
    <section class="section section--serree description-produit">
      <div class="conteneur conteneur--etroit prose">
        <h2>Description</h2>
        {p["description"]}
      </div>
    </section>''' if texte(p['description']) else ''

    contenu = f'''
  <section class="produit">
    <div class="conteneur">
      <nav class="fil" aria-label="Fil d’Ariane"><a href="{r}boutique.html">Boutique</a>{" <span>/</span> " + fil if fil else ""} <span>/</span> <span aria-current="page">{e(p["nom"])}</span></nav>
      <div class="produit__grille">
        <div class="galerie-produit">{principale}{miniatures}</div>
        <div class="produit__infos">
          {"<p class='surtitre'>" + e(NOM_CAT[cat_principale]) + "</p>" if cat_principale else ""}
          <h1>{e(p["nom"])}</h1>
          <p class="produit__prix">{prix_texte(p)}</p>
          {"<ul class='familles'>" + "".join(f"<li>{e(f)}</li>" for f in p["familles"]) + "</ul>" if p["familles"] else ""}
          <div class="produit__resume prose">{p["resume"]}</div>
          {dispo}
          <form class="commande" data-commande data-produit="{e(p["nom"])}" data-prix="{e(prix_texte(p))}">
            {options}
            <div class="commande__ligne">
              <label class="champ champ--quantite"><span>Quantité</span><input type="number" name="Quantité" value="1" min="1" max="500" inputmode="numeric"></label>
            </div>
            <label class="champ"><span>{precision}</span><textarea name="Précisions" rows="2" maxlength="400"></textarea></label>
            <div class="commande__actions">
              <button class="bouton" type="submit" name="canal" value="whatsapp"><svg><use href="#i-whatsapp"/></svg>Commander sur WhatsApp</button>
              <button class="bouton bouton--contour" type="submit" name="canal" value="email"><svg><use href="#i-mail"/></svg>Par e-mail</button>
            </div>
            <p class="commande__note">Pas de paiement en ligne : votre message part avec tous les détails, je vous confirme disponibilité, total et délai. Retrait à l’atelier à Saché ou envoi, on s’organise ensemble.</p>
          </form>
          <ul class="engagements-mini">
            <li>Fait main près de Tours</li>
            <li>Rechargeable</li>
            <li>Personnalisable</li>
          </ul>
        </div>
      </div>
    </div>
  </section>
{description}
  <section class="section section--serree similaires">
    <div class="conteneur">
      <div class="entete-section"><h2>Vous aimerez <em>aussi</em></h2><a class="lien-fleche" href="{r}boutique.html">Toute la boutique</a></div>
      <ul class="grille-produits grille-produits--4">
{"".join(carte_produit(q, r) for q in voisins)}
      </ul>
    </div>
  </section>
'''
    produit_ld = {
        '@context': 'https://schema.org', '@type': 'Product', 'name': p['nom'],
        'description': resume_court(p, 300), 'brand': {'@type': 'Brand', 'name': 'Cosmella'},
        'image': [DOMAINE + im['src'] for im in p['images'][:3]],
        'offers': {'@type': 'AggregateOffer', 'priceCurrency': 'EUR', 'lowPrice': p['prix_min'], 'highPrice': p['prix_max'],
                   'availability': 'https://schema.org/' + ('InStock' if p['disponible'] else 'OutOfStock')},
    }
    ecrit(f'produits/{p["slug"]}.html', contenu, titre=f'{p["nom"]} | Cosmella', description=resume_court(p),
          menu='boutique', image=p['images'][0]['src'] if p['images'] else None, classe='page-produit',
          og_type='product', donnees=json_ld(produit_ld))


# ---------------------------------------------------------------- plan du site
def plan():
    urls = '\n'.join(f'  <url><loc>{DOMAINE}{"" if c == "index.html" else c}</loc></url>'
                     for c in sorted(pages_generees) if c != '404.html')
    (SITE / 'sitemap.xml').write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding='utf-8')
    (SITE / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /_src/\nSitemap: {DOMAINE}sitemap.xml\n', encoding='utf-8')


if __name__ == '__main__':
    # repartir d'un dossier produits propre (un produit retiré du JSON disparaît du site)
    for vieux in (SITE / 'produits').glob('*.html') if (SITE / 'produits').exists() else []:
        vieux.unlink()
    pages_simples()
    boutique()
    for p in produits:
        fiche(p)
    plan()
    print(f'{len(pages_generees)} pages générées dans {SITE}')
