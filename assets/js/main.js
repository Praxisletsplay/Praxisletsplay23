/* ==========================================================================
   Vintage Clothing Store — Interaktion
   Vanilla JS, keine Abhängigkeiten. Alle Funktionen sind Progressive
   Enhancement: ohne JavaScript bleibt die Seite vollständig nutzbar.
   ========================================================================== */
(function () {
  'use strict';

  var wenigerBewegung = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── Kopfzeile: Hintergrund ab dem ersten Scrollen ─────────────────────── */
  (function kopfzeile() {
    var kopf = document.querySelector('.site-header');
    // Unterseiten tragen die feste Variante und brauchen keinen Scroll-Zustand.
    if (!kopf || kopf.classList.contains('site-header--fest')) return;
    var laeuft = false;
    function pruefen() {
      kopf.classList.toggle('is-gescrollt', window.scrollY > 40);
      laeuft = false;
    }
    window.addEventListener('scroll', function () {
      if (laeuft) return;
      laeuft = true;
      window.requestAnimationFrame(pruefen);
    }, { passive: true });
    pruefen();
  })();

  /* ── Mobile Navigation ─────────────────────────────────────────────────── */
  (function navigation() {
    var schalter = document.querySelector('[data-nav-toggle]');
    var nav = document.getElementById('hauptnavigation');
    if (!schalter || !nav) return;

    function setzen(offen) {
      schalter.setAttribute('aria-expanded', String(offen));
      nav.classList.toggle('is-offen', offen);
      document.body.style.overflow = offen ? 'hidden' : '';
      schalter.querySelector('.nav-toggle__label').textContent = offen ? 'Schließen' : 'Menü';
    }

    schalter.addEventListener('click', function () {
      setzen(schalter.getAttribute('aria-expanded') !== 'true');
    });

    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setzen(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && schalter.getAttribute('aria-expanded') === 'true') {
        setzen(false);
        schalter.focus();
      }
    });

    // Beim Wechsel auf Desktop-Breite zurücksetzen
    var breit = window.matchMedia('(min-width: 861px)');
    (breit.addEventListener ? breit.addEventListener.bind(breit, 'change')
                            : breit.addListener.bind(breit))(function (e) {
      if (e.matches) setzen(false);
    });
  })();

  /* ── Laufband: Inhalt verdoppeln für nahtlose Schleife ─────────────────── */
  (function laufband() {
    var band = document.querySelector('[data-marquee] .marquee__track');
    if (!band || wenigerBewegung) return;
    band.innerHTML += band.innerHTML;
  })();

  /* ── Einblenden beim Scrollen ──────────────────────────────────────────── */
  (function einblenden() {
    var elemente = document.querySelectorAll('.reveal');
    if (!elemente.length) return;

    if (wenigerBewegung || !('IntersectionObserver' in window)) {
      elemente.forEach(function (el) { el.classList.add('is-sichtbar'); });
      return;
    }

    var beobachter = new IntersectionObserver(function (eintraege) {
      eintraege.forEach(function (eintrag) {
        if (!eintrag.isIntersecting) return;
        var el = eintrag.target;
        // Geschwister leicht versetzt einblenden — ruhiger Rhythmus
        var geschwister = Array.prototype.filter.call(
          el.parentElement ? el.parentElement.children : [],
          function (k) { return k.classList.contains('reveal'); }
        );
        var i = geschwister.indexOf(el);
        el.style.setProperty('--verzoegerung', (i > 0 ? Math.min(i, 5) * 90 : 0) + 'ms');
        el.classList.add('is-sichtbar');
        beobachter.unobserve(el);
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.08 });

    elemente.forEach(function (el) { beobachter.observe(el); });
  })();

  /* ── Öffnungszeiten: Live-Status in Berliner Zeit ──────────────────────── */
  (function oeffnungszeiten() {
    var box = document.querySelector('[data-status]');
    var text = document.querySelector('[data-status-text]');
    if (!box || !text) return;

    // Minuten seit Mitternacht, Index 0 = Sonntag
    var PLAN = {
      0: null,
      1: [720, 1140], 2: [720, 1140], 3: [720, 1140], 4: [720, 1140], 5: [720, 1140],
      6: [720, 1200]
    };
    var TAGE = ['Sonntag', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag'];

    function berlin() {
      try {
        var teile = new Intl.DateTimeFormat('en-US', {
          timeZone: 'Europe/Berlin', weekday: 'short',
          hour: '2-digit', minute: '2-digit', hour12: false
        }).formatToParts(new Date());
        var hole = function (t) {
          var p = teile.find(function (x) { return x.type === t; });
          return p ? p.value : '';
        };
        var karte = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 };
        var tag = karte[hole('weekday')];
        if (tag === undefined) return null;
        return { tag: tag, min: (parseInt(hole('hour'), 10) % 24) * 60 + parseInt(hole('minute'), 10) };
      } catch (e) {
        return null;
      }
    }

    function hhmm(m) {
      return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
    }

    var jetzt = berlin();
    if (!jetzt) return;

    // Heutige Zeile in der Tabelle markieren
    document.querySelectorAll('.zeiten tr[data-tag]').forEach(function (tr) {
      if (tr.getAttribute('data-tag').split(' ').indexOf(String(jetzt.tag)) !== -1) {
        tr.classList.add('is-heute');
      }
    });

    var heute = PLAN[jetzt.tag];
    var offen = heute && jetzt.min >= heute[0] && jetzt.min < heute[1];

    if (offen) {
      box.classList.add('is-offen');
      text.textContent = 'Jetzt geöffnet — bis ' + hhmm(heute[1]) + ' Uhr';
    } else {
      box.classList.add('is-zu');
      // Nächste Öffnung suchen (heute später, sonst folgende Tage)
      var ziel = null;
      if (heute && jetzt.min < heute[0]) {
        ziel = 'heute um ' + hhmm(heute[0]) + ' Uhr';
      } else {
        for (var i = 1; i <= 7; i++) {
          var t = (jetzt.tag + i) % 7;
          if (PLAN[t]) {
            ziel = (i === 1 ? 'morgen' : TAGE[t]) + ' um ' + hhmm(PLAN[t][0]) + ' Uhr';
            break;
          }
        }
      }
      text.textContent = 'Gerade geschlossen' + (ziel ? ' — öffnet ' + ziel : '');
    }
    box.hidden = false;
  })();

  /* ── Karte erst nach ausdrücklicher Einwilligung laden ─────────────────── */
  (function karte() {
    var wrapper = document.querySelector('[data-karte]');
    var knopf = document.querySelector('[data-karte-laden]');
    var hinweis = document.querySelector('[data-einwilligung]');
    if (!wrapper || !knopf) return;

    knopf.addEventListener('click', function () {
      var rahmen = document.createElement('iframe');
      rahmen.src = 'https://www.openstreetmap.org/export/embed.html' +
                   '?bbox=13.3962%2C52.5273%2C13.4082%2C52.5333&layer=mapnik' +
                   '&marker=52.5303%2C13.4022';
      rahmen.title = 'Karte: Weinbergsweg 22, 10119 Berlin (OpenStreetMap)';
      rahmen.loading = 'lazy';
      rahmen.referrerPolicy = 'no-referrer';
      rahmen.setAttribute('allowfullscreen', '');
      wrapper.textContent = '';
      wrapper.appendChild(rahmen);
      if (hinweis) hinweis.hidden = true;
      rahmen.focus();
    });
  })();

  /* ── Kontaktformular: Prüfung und E-Mail-Entwurf ───────────────────────── */
  (function formular() {
    var form = document.querySelector('[data-formular]');
    if (!form) return;
    var status = form.querySelector('[data-formular-status]');
    var empfaenger = (form.getAttribute('action') || '').replace(/^mailto:/, '');

    var MELDUNGEN = {
      name: 'Bitte trag deinen Namen ein.',
      email: 'Bitte trag eine gültige E-Mail-Adresse ein.',
      nachricht: 'Bitte schreib uns ein paar Worte.'
    };

    function fehlerZeigen(feldEl, meldung) {
      var huelle = feldEl.closest('.feld');
      var ausgabe = huelle.querySelector('[data-fehler]');
      huelle.classList.toggle('hat-fehler', Boolean(meldung));
      feldEl.setAttribute('aria-invalid', meldung ? 'true' : 'false');
      if (ausgabe) {
        ausgabe.textContent = meldung || '';
        ausgabe.hidden = !meldung;
      }
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      status.textContent = '';

      // Honigtopf: stille Abweisung für Bots
      if (form.elements.website && form.elements.website.value) return;

      var felder = ['name', 'email', 'nachricht'];
      var erstesFehlerfeld = null;

      felder.forEach(function (schluessel) {
        var el = form.elements[schluessel];
        var wert = el.value.trim();
        var ok = schluessel === 'email'
          ? /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(wert)
          : wert.length > 1;
        fehlerZeigen(el, ok ? '' : MELDUNGEN[schluessel]);
        if (!ok && !erstesFehlerfeld) erstesFehlerfeld = el;
      });

      if (erstesFehlerfeld) {
        erstesFehlerfeld.focus();
        status.textContent = 'Bitte prüf noch einmal die markierten Felder.';
        return;
      }

      var betreff = 'Anfrage über die Website — ' + form.elements.name.value.trim();
      var koerper = form.elements.nachricht.value.trim() +
                    '\n\n—\n' + form.elements.name.value.trim() +
                    '\n' + form.elements.email.value.trim();

      window.location.href = 'mailto:' + empfaenger +
        '?subject=' + encodeURIComponent(betreff) +
        '&body=' + encodeURIComponent(koerper);

      status.textContent = 'Dein E-Mail-Programm öffnet sich mit der fertigen Nachricht. ' +
        'Falls nicht, schreib uns direkt an ' + empfaenger + '.';
    });

    // Fehlermarkierung entfernen, sobald korrigiert wird
    form.addEventListener('input', function (e) {
      if (e.target.closest('.feld.hat-fehler')) fehlerZeigen(e.target, '');
    });
  })();

  /* ── Jahreszahl im Footer ──────────────────────────────────────────────── */
  (function jahr() {
    var el = document.querySelector('[data-jahr]');
    if (el) el.textContent = String(new Date().getFullYear());
  })();
})();
