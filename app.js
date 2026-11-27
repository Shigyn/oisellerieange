(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // en-tete et menu mobile
  var tete = $('[data-tete]'), menu = $('[data-menu]'), burger = $('[data-burger]');
  addEventListener('scroll', function () { tete.classList.toggle('est-defile', scrollY > 10); }, { passive: true });
  burger.addEventListener('click', function () {
    var ouvert = menu.classList.toggle('est-ouvert');
    burger.setAttribute('aria-expanded', ouvert);
  });
  $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { menu.classList.remove('est-ouvert'); burger.setAttribute('aria-expanded', false); }); });

  // apparitions
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('est-vu'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    $$('.revele').forEach(function (el) { io.observe(el); });
  } else { $$('.revele').forEach(function (el) { el.classList.add('est-vu'); }); }

  // dome du hero : les oiseaux se relaient
  var photos = $$('.dome-photo'), fiche = $('[data-fiche-hero]');
  var noms = ['Inséparables · en magasin', 'Canari orangé · en magasin', 'Perruche ondulée · en magasin'];
  var calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (photos.length > 1 && !calme) {
    var i = 0;
    setInterval(function () {
      photos[i].classList.remove('est-visible');
      i = (i + 1) % photos.length;
      photos[i].classList.add('est-visible');
      if (fiche) fiche.textContent = noms[i];
    }, 4200);
  }

  // filtres de la boutique
  $$('[data-filtre]').forEach(function (b) {
    b.addEventListener('click', function () {
      var f = b.getAttribute('data-filtre');
      $$('[data-filtre]').forEach(function (x) { x.classList.toggle('est-actif', x === b); });
      $$('.produit').forEach(function (p) { p.hidden = f !== 'tout' && p.getAttribute('data-cat') !== f; });
    });
  });

  // commande
  var CLE = 'oisellerie-ange-panier', LIVRAISON = 5.9;
  var panier = {};
  try { panier = JSON.parse(localStorage.getItem(CLE)) || {}; } catch (e) { panier = {}; }
  var euro = function (n) { return n.toFixed(2).replace('.', ',') + ' €'; };
  var tiroir = $('[data-panier]'), voile = $('[data-voile]'), lignes = $('[data-lignes]'), form = $('[data-form]');

  function sauver() { try { localStorage.setItem(CLE, JSON.stringify(panier)); } catch (e) {} }
  function rendre() {
    var ids = Object.keys(panier), n = 0, total = 0;
    lignes.innerHTML = '';
    ids.forEach(function (id) {
      var l = panier[id]; n += l.q; total += l.q * l.prix;
      var li = document.createElement('li');
      li.innerHTML = '<span></span><span class="qte"><button type="button" aria-label="Retirer un">−</button><b></b><button type="button" aria-label="Ajouter un">+</button></span><span class="ligne-prix"></span>';
      li.children[0].textContent = l.nom;
      li.querySelector('b').textContent = l.q;
      li.children[2].textContent = euro(l.q * l.prix);
      var bt = li.querySelectorAll('button');
      bt[0].onclick = function () { l.q -= 1; if (l.q <= 0) delete panier[id]; sauver(); rendre(); };
      bt[1].onclick = function () { l.q += 1; sauver(); rendre(); };
      lignes.appendChild(li);
    });
    var livr = form.elements.mode.value === 'livraison' ? LIVRAISON : 0;
    $('[data-total]').textContent = euro(total + (ids.length ? livr : 0));
    $('[data-vide]').hidden = ids.length > 0;
    form.hidden = ids.length === 0;
    var badge = $('[data-panier-n]');
    badge.textContent = n;
    if (n) badge.removeAttribute('data-vide'); else badge.setAttribute('data-vide', '');
  }
  function ouvrir() { tiroir.hidden = false; voile.hidden = false; $('[data-fermer-panier]').focus(); }
  function fermer() { tiroir.hidden = true; voile.hidden = true; }

  $$('[data-ajouter]').forEach(function (b) {
    b.addEventListener('click', function () {
      var id = b.getAttribute('data-id');
      if (!panier[id]) panier[id] = { nom: b.getAttribute('data-nom'), prix: parseFloat(b.getAttribute('data-prix')), q: 0 };
      panier[id].q += 1; sauver(); rendre();
      b.classList.add('est-ajoute'); b.textContent = 'Ajouté ✓';
      setTimeout(function () { b.classList.remove('est-ajoute'); b.textContent = 'Ajouter'; }, 1400);
    });
  });
  $('[data-ouvrir-panier]').addEventListener('click', ouvrir);
  $('[data-fermer-panier]').addEventListener('click', fermer);
  voile.addEventListener('click', fermer);
  addEventListener('keydown', function (e) { if (e.key === 'Escape' && !tiroir.hidden) fermer(); });
  form.addEventListener('change', rendre);
  form.addEventListener('submit', function (e) { e.preventDefault(); $('[data-note]').hidden = false; });
  rendre();
})();
