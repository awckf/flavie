# Site Cosmella (V2)

Site statique : HTML, CSS et un peu de JavaScript. Pas de base de données, pas de WordPress.
Les fichiers `.html` à la racine et dans `produits/` sont **générés** : on ne les modifie pas à la main.

## Modifier le site

| Je veux…                         | Je modifie…                                    |
| -------------------------------- | ---------------------------------------------- |
| changer un texte d'une page      | `_src/pages/<page>.html`                       |
| changer le menu ou le pied de page | `_src/gabarit.html`                          |
| ajouter / modifier un produit    | `_src/data/produits.json` (+ photos dans `images/produits/`) |
| changer les couleurs, polices    | `css/style.css` (variables en haut du fichier) |

Puis on régénère :

```
python3 _src/build.py
```

## Ajouter un produit

Copier un bloc existant dans `_src/data/produits.json` et adapter :

- `slug` : nom de la page, sans espace ni accent (ex. `bougie-vanille`) ;
- `categories` : une ou plusieurs parmi `bougies-naturelles`, `bougies-astro`, `suspension-parfumee`,
  `diffuseur-de-voiture`, `recharges`, `fondants-parfumes`, `coffrets`, `cadeaux-personnalises`,
  `ateliers-diy`, `cartes-cadeaux`, `cosmetiques`, `accessoires` ;
- `familles` : familles de senteurs pour le filtre (`Florales`, `Fruitées`, `Agrumes`,
  `Sucrées et Épicées`, `Boisées`, `Sans parfum`) ;
- `options` : les choix proposés à la commande (senteur, personnalisation…) ;
- `disponible` : `false` affiche « Victime de son succès » ;
- `nouveaute` : `true` affiche le badge « Nouveau ».

Les vignettes de la boutique (`images/produits/vignettes/`) sont facultatives : sans vignette,
la photo d'origine est utilisée.

## Voir le site en local

```
python3 -m http.server 8766 --bind 127.0.0.1
```

puis ouvrir http://localhost:8766.

## Commandes et formulaires

Aucun paiement en ligne. Les boutons « Commander » et les formulaires préparent un message
(WhatsApp ou e-mail) que le visiteur envoie lui-même : rien n'est stocké sur le site.
Numéro WhatsApp et e-mail : en haut de `js/site.js` et de `_src/build.py`.

## Avant la mise en ligne

- `_src/pages/mentions-legales.html` : renseigner l'hébergeur.
- `_src/pages/cgv.html` : adapter les articles commande / paiement / livraison (texte repris de l'ancien site).
- `_src/pages/confidentialite.html` : faire valider.
- Mettre en ligne tout le dossier **sauf** `_src/` et `audit-reports/`.
