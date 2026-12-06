// Cosmella V2 — comportements communs
const WHATSAPP = '33664540566';
const EMAIL = 'contact@cosmella.fr';

// En-tête : fond flouté dès qu'on défile
const entete = document.querySelector('.entete');
const majEntete = () => entete && entete.classList.toggle('defile', window.scrollY > 10);
majEntete();
window.addEventListener('scroll', majEntete, { passive: true });

// Menu mobile plein écran
const burger = document.querySelector('.burger');
const menu = document.getElementById('menu');
if (burger && menu) {
  const basculer = (ouvrir) => {
    burger.setAttribute('aria-expanded', String(ouvrir));
    burger.setAttribute('aria-label', ouvrir ? 'Fermer le menu' : 'Ouvrir le menu');
    menu.classList.toggle('ouvert', ouvrir);
    document.body.classList.toggle('menu-ouvert', ouvrir);
  };
  burger.addEventListener('click', () => basculer(burger.getAttribute('aria-expanded') !== 'true'));
  menu.addEventListener('click', (e) => { if (e.target.closest('a')) basculer(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') basculer(false); });
}

// Apparition douce des blocs au défilement
const blocs = document.querySelectorAll('.apparait');
if ('IntersectionObserver' in window) {
  const obs = new IntersectionObserver((entrees) => {
    entrees.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add('visible'); obs.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
  blocs.forEach((b) => obs.observe(b));
} else {
  blocs.forEach((b) => b.classList.add('visible'));
}

// Année du pied de page
document.querySelectorAll('[data-annee]').forEach((el) => { el.textContent = new Date().getFullYear(); });

// ------------------------------------------------------------------ envoi des messages
// Les formulaires n'envoient rien à un serveur : ils ouvrent WhatsApp ou la messagerie
// avec un message prérempli, que la personne envoie elle-même.
function ouvrirMessage(canal, sujet, texte) {
  if (canal === 'whatsapp') {
    window.open(`https://wa.me/${WHATSAPP}?text=${encodeURIComponent(texte)}`, '_blank', 'noopener');
  } else {
    window.location.href = `mailto:${EMAIL}?subject=${encodeURIComponent(sujet)}&body=${encodeURIComponent(texte)}`;
  }
}

function lignesFormulaire(form) {
  const valeurs = new Map();
  for (const [nom, val] of new FormData(form)) {
    if (nom === 'canal' || !String(val).trim()) continue;
    valeurs.set(nom, valeurs.has(nom) ? `${valeurs.get(nom)}, ${val}` : String(val).trim());
  }
  return [...valeurs].map(([nom, val]) => `• ${nom} : ${val}`);
}

function confirmer(form, canal) {
  let note = form.querySelector('.formulaire__envoye');
  if (!note) {
    note = document.createElement('p');
    note.className = 'formulaire__envoye';
    note.setAttribute('role', 'status');
    form.append(note);
  }
  note.textContent = canal === 'whatsapp'
    ? 'WhatsApp s’ouvre avec votre message : il ne reste qu’à l’envoyer.'
    : 'Votre messagerie s’ouvre avec le message prêt : il ne reste qu’à l’envoyer. Rien ne s’ouvre ? Écrivez à ' + EMAIL + '.';
}

// Commande depuis une fiche produit
document.querySelectorAll('form[data-commande]').forEach((form) => {
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const canal = e.submitter?.value || 'whatsapp';
    const produit = form.dataset.produit;
    const texte = [
      'Bonjour,',
      '',
      'Je souhaite commander :',
      `• ${produit} (${form.dataset.prix})`,
      ...lignesFormulaire(form),
      `• Page : ${location.href}`,
      '',
      'Merci !',
    ].join('\n');
    ouvrirMessage(canal, `Commande : ${produit}`, texte);
    confirmer(form, canal);
  });
});

// Formulaires de contact, devis, ateliers, professionnels
document.querySelectorAll('form[data-message]').forEach((form) => {
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const canal = e.submitter?.value || 'email';
    const sujet = form.dataset.message;
    const texte = [`Bonjour,`, '', `Demande : ${sujet}`, ...lignesFormulaire(form), '', 'Merci !'].join('\n');
    ouvrirMessage(canal, `${sujet} – demande depuis le site`, texte);
    confirmer(form, canal);
  });
});

// Liens « Je réserve » des ateliers : préremplissent le message
document.querySelectorAll('[data-sujet]').forEach((lien) => {
  lien.addEventListener('click', () => {
    const champ = document.getElementById('message-atelier');
    if (champ && !champ.value) champ.value = lien.dataset.sujet + ' : ';
    setTimeout(() => champ && champ.focus({ preventScroll: true }), 500);
  });
});

// ------------------------------------------------------------------ galerie produit
const principale = document.getElementById('image-principale');
document.querySelectorAll('.galerie-produit__miniatures button').forEach((bouton, _, tous) => {
  bouton.addEventListener('click', () => {
    principale.src = bouton.dataset.src;
    principale.alt = bouton.dataset.alt;
    tous.forEach((b) => b.removeAttribute('aria-current'));
    bouton.setAttribute('aria-current', 'true');
  });
});

// ------------------------------------------------------------------ onglets
document.querySelectorAll('[data-onglets]').forEach((zone) => {
  const onglets = [...zone.querySelectorAll('[role="tab"]')];
  const activer = (onglet) => {
    onglets.forEach((o) => {
      const actif = o === onglet;
      o.setAttribute('aria-selected', String(actif));
      o.tabIndex = actif ? 0 : -1;
      document.getElementById(o.getAttribute('aria-controls')).hidden = !actif;
    });
    onglet.focus();
  };
  onglets.forEach((o, i) => {
    o.addEventListener('click', () => activer(o));
    o.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight') activer(onglets[(i + 1) % onglets.length]);
      if (e.key === 'ArrowLeft') activer(onglets[(i - 1 + onglets.length) % onglets.length]);
    });
  });
});

// ------------------------------------------------------------------ boutique
const grille = document.getElementById('produits');
if (grille && document.querySelector('.filtres')) {
  const cartes = [...grille.children];
  const ordreInitial = cartes.slice();
  const puces = [...document.querySelectorAll('.puce')];
  const recherche = document.getElementById('recherche');
  const famille = document.getElementById('famille');
  const tri = document.getElementById('tri');
  const compte = document.getElementById('compte');
  const vide = document.getElementById('vide');
  const sansAccent = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

  const params = new URLSearchParams(location.search);
  let cat = params.get('cat') || '';
  let signe = sansAccent(params.get('signe') || '').replace(/s$/, '');
  recherche.value = params.get('q') || '';
  if (!puces.some((p) => p.dataset.cat === cat)) cat = '';

  function appliquer() {
    const q = sansAccent(recherche.value.trim());
    const f = famille.value;
    let n = 0;
    cartes.forEach((c) => {
      const ok = (!cat || c.dataset.cats.split(' ').includes(cat))
        && (!f || c.dataset.familles.split('|').includes(f))
        && (!q || q.split(/\s+/).every((mot) => sansAccent(c.dataset.recherche).includes(mot)))
        && (!signe || c.dataset.slug.includes(signe));
      c.hidden = !ok;
      if (ok) n++;
    });
    const ordre = ordreInitial.slice();
    if (tri.value === 'prix-asc') ordre.sort((a, b) => a.dataset.prix - b.dataset.prix);
    if (tri.value === 'prix-desc') ordre.sort((a, b) => b.dataset.prix - a.dataset.prix);
    if (tri.value === 'nouveau') ordre.sort((a, b) => b.dataset.nouveau - a.dataset.nouveau);
    grille.append(...ordre);
    puces.forEach((p) => p.setAttribute('aria-pressed', String(p.dataset.cat === cat)));
    compte.textContent = n + (n > 1 ? ' créations' : ' création') + (signe ? ' pour votre signe' : '');
    vide.hidden = n > 0;
    const url = new URLSearchParams();
    if (cat) url.set('cat', cat);
    if (signe) url.set('signe', signe);
    if (recherche.value.trim()) url.set('q', recherche.value.trim());
    history.replaceState(null, '', location.pathname + (url.toString() ? '?' + url : ''));
  }

  puces.forEach((p) => p.addEventListener('click', () => { cat = p.dataset.cat; signe = ''; appliquer(); }));
  recherche.addEventListener('input', () => { signe = ''; appliquer(); });
  famille.addEventListener('change', appliquer);
  tri.addEventListener('change', appliquer);
  document.getElementById('reinitialiser').addEventListener('click', () => {
    cat = ''; signe = ''; recherche.value = ''; famille.value = ''; tri.value = ''; appliquer();
  });
  appliquer();
  const active = puces.find((p) => p.dataset.cat === cat);
  if (active && cat) active.scrollIntoView({ block: 'nearest', inline: 'center' });
}
