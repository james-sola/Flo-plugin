#!/usr/bin/env python3
"""Flo studio check: render every email and test it against the rules code can see.

  python3 check.py <brand-dir> [file.html ...]

Renders each email in <brand-dir>/emails at 600px (desktop) and 390px (phone) in headless
Chrome, saves screenshots to <brand-dir>/shots/ (the whole email, plus slices to look at closely;
the phone view is drawn at twice the size), measures the real layout, and prints FAIL and WARN lines per email.
Exit code 1 when anything FAILs. The LOOK list printed at the end is for your own eyes on
the screenshots: code cannot judge it. Standard library only; needs Chrome, Chromium or Edge.

The emails mark their parts so the checks are exact:
  id="flo-email"        the email's root
  data-flo="hero"       the opening: photo with logo, H1, line and button on it
  data-flo="logo"       the header logo
  data-flo="cta"        every main button
  data-flo="footer"     the footer
  data-flo="badge"      a round badge
  data-flo-subjects     on the element showing an extended hero: extend_hero's subjects_attribute
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import emails as list_emails  # noqa: E402

CHROMES = [
    os.environ.get("FLO_CHROME") or "",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

SLICE = 1200
FOLD = {390: 700, 600: 820}

# Runs inside the page. Everything it reports is measured on the real render.
MEASURE = r"""
<script>
(function () {
  function rgb(c) { var m = /rgba?\(([^)]+)\)/.exec(c || ''); if (!m) return null; var p = m[1].split(',').map(parseFloat); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; }
  function lum(c) { var f = function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); }
  function contrast(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function near(a, b) { return a && b && Math.abs(a.r - b.r) + Math.abs(a.g - b.g) + Math.abs(a.b - b.b) < 36; }
  function solid(el) { var c = rgb(getComputedStyle(el).backgroundColor); return c && c.a > 0.85 ? c : null; }
  function ground(el) { for (var n = el.parentElement; n; n = n.parentElement) { var s = getComputedStyle(n); if (s.backgroundImage && s.backgroundImage !== 'none') return 'image'; var c = solid(n); if (c) return c; } return {r: 255, g: 255, b: 255, a: 1}; }
  function box(el) { var r = el.getBoundingClientRect(); return {x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height}; }
  function text(el) { return (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim(); }
  function run() {
    var out = {width: innerWidth, height: 0, problems: [], warnings: [], photos: [], headings: []};
    var fail = function (m) { out.problems.push(m); }, warn = function (m) { out.warnings.push(m); };
    var root = document.getElementById('flo-email');
    if (!root) { fail('no id="flo-email" root'); return out; }
    out.height = Math.ceil(Math.max(document.documentElement.scrollHeight, root.getBoundingClientRect().bottom + scrollY));
    var fold = innerWidth <= 400 ? __FOLD_PHONE__ : __FOLD_DESK__;
    var footer = root.querySelector('[data-flo="footer"]');
    var hero = root.querySelector('[data-flo="hero"]');
    var inFooter = function (el) { return footer && footer.contains(el); };

    if (document.documentElement.scrollWidth > innerWidth + 1) fail('content is wider than the ' + innerWidth + 'px screen (sideways scroll)');
    var copy = text(root);
    if (/[\u2014\u2013]/.test(copy)) fail('em or en dash in the copy');

    // Pictures that did not load.
    Array.prototype.forEach.call(root.querySelectorAll('img'), function (img) {
      if (!img.complete || !img.naturalWidth) fail('image did not load: ' + (img.getAttribute('src') || '').slice(0, 80));
      var b = box(img);
      if (b.w >= 120 && b.h >= 120 && !inFooter(img) && !img.closest('[data-flo="logo"]') && !img.closest('.product, .price, .quote, [data-flo="packshot"]')) out.photos.push(img.currentSrc || img.src);
    });
    Array.prototype.forEach.call(root.querySelectorAll('*'), function (el) {
      var bg = getComputedStyle(el).backgroundImage;
      var m = /url\(["']?([^"')]+)["']?\)/.exec(bg || '');
      var bb = box(el);
      if (m && !/^data:/.test(m[1])) { if (bb.w >= 120 && bb.h >= 120 && !inFooter(el)) out.photos.push(m[1]); if (window.__floBroken && window.__floBroken[m[1]]) fail('background image did not load: ' + m[1].slice(0, 80)); }
    });

    // Headline.
    var h1s = root.querySelectorAll('h1');
    if (!h1s.length) fail('no H1');
    if (h1s.length > 1) fail(h1s.length + ' H1s (one headline per email)');
    var h1 = h1s[0];
    Array.prototype.forEach.call(root.querySelectorAll('h1,h2,h3'), function (h) { var t = text(h); if (t) out.headings.push(t); });
    if (h1) {
      var hb = box(h1);
      if (getComputedStyle(h1).textAlign !== 'center') warn('headline is not centred');
      // An eyebrow: a small upper-case or letter-spaced line above the headline.
      Array.prototype.forEach.call(root.querySelectorAll('p,span,div,small,strong,em,a'), function (el) {
        if (el.children.length || !text(el) || el.closest('[data-flo="logo"]') || el.closest('[data-flo="badge"]') || el.closest('[data-flo="cta"]')) return;
        var b = box(el); if (b.y + b.h > hb.y + 2 || !b.h) return;
        var s = getComputedStyle(el), size = parseFloat(s.fontSize), track = parseFloat(s.letterSpacing) || 0;
        if (size <= 15 && (s.textTransform === 'uppercase' || track >= 1 || text(el) === text(el).toUpperCase() && /[A-Z]{3}/.test(text(el))))
          fail('eyebrow above the headline: "' + text(el).slice(0, 40) + '"');
      });
      if (hero && !hero.contains(h1)) fail('the headline is not inside the hero');
    }

    // An eyebrow above a section heading: a short small label or pill right over a centred H2.
    Array.prototype.forEach.call(root.querySelectorAll('h2'), function (h) {
      if (inFooter(h) || getComputedStyle(h).textAlign !== 'center') return;
      var hb2 = box(h), hsize = parseFloat(getComputedStyle(h).fontSize); if (!hb2.h) return;
      Array.prototype.forEach.call(root.querySelectorAll('p,span,div,small,strong,em,a'), function (el) {
        if (el.children.length || h.contains(el) || el.closest('[data-flo="cta"]')) return;
        var t = text(el); if (!t || t.length > 40 || !/[A-Za-z]{3}/.test(t)) return;
        var b = box(el); if (!b.h) return;
        var gap = hb2.y - (b.y + b.h);
        if (gap < -2 || gap > 40 || Math.abs(b.x + b.w / 2 - (hb2.x + hb2.w / 2)) > 24) return;
        var size = parseFloat(getComputedStyle(el).fontSize);
        if (size > 16 || size >= hsize * 0.6) return;
        fail('eyebrow above the heading "' + text(h).slice(0, 30) + '": "' + t + '". Take the label out: the heading opens the section on its own');
      });
    });

    // Cards that do not line up: wide rounded panels end on the same right edge.
    var panels = Array.prototype.filter.call(root.querySelectorAll('div,section,td,li,article,a'), function (el) {
      if (inFooter(el) || hero && hero.contains(el) || el.closest('[data-flo="cta"]')) return false;
      var b = box(el), s = getComputedStyle(el), r = parseFloat(s.borderTopLeftRadius) || 0;
      return r >= 8 && b.w >= innerWidth * 0.6 && b.w < innerWidth - 1 && b.h >= 60 && (solid(el) || parseFloat(s.borderTopWidth) > 0);
    });
    panels = panels.filter(function (el) { return !panels.some(function (o) { return o !== el && o.contains(el); }); });
    if (panels.length >= 3) {
      var insets = {}, most = null;
      panels.forEach(function (el) { var b = box(el), k = Math.round(innerWidth - (b.x + b.w)); insets[k] = (insets[k] || 0) + 1; });
      Object.keys(insets).forEach(function (k) { if (most === null || insets[k] > insets[most]) most = k; });
      var off = panels.filter(function (el) { var b = box(el), d = Math.abs(Math.round(innerWidth - (b.x + b.w)) - most); return d >= 3 && d <= 96; });
      if (off.length && insets[most] >= 2) warn(off.length + ' card' + (off.length > 1 ? 's do' : ' does') + ' not line up with the others (first: "' + text(off[0]).slice(0, 30) + '"): every card ends on the same right edge, ' + most + 'px in at ' + innerWidth + 'px wide');
    }

    // A widow: a heading whose last line is one short word.
    Array.prototype.forEach.call(root.querySelectorAll('h1,h2'), function (h) {
      if (inFooter(h) || !text(h)) return;
      var rg = document.createRange(); rg.selectNodeContents(h);
      var lines = [];
      Array.prototype.forEach.call(rg.getClientRects(), function (r) {
        if (r.width < 2 || r.height < 2) return;
        var l = lines.filter(function (x) { return Math.abs(x.top - r.top) < r.height * 0.5; })[0];
        if (l) { l.left = Math.min(l.left, r.left); l.right = Math.max(l.right, r.right); } else lines.push({top: r.top, left: r.left, right: r.right});
      });
      if (lines.length < 2) return;
      lines.sort(function (p, q) { return p.top - q.top; });
      var widest = Math.max.apply(null, lines.map(function (l) { return l.right - l.left; })), last = lines[lines.length - 1];
      var words = text(h).split(' '), lastWord = words[words.length - 1] || '';
      if (last.right - last.left < widest * 0.34 && lastWord.length <= 10) {
        var m = 'widow in "' + text(h).slice(0, 40) + '": the last line is one short word ("' + lastWord + '"). Balance the lines (text-wrap: balance, or break them by hand)';
        if (h === h1) fail(m); else warn(m);
      }
    });

    // Hero: a full-width photo behind the opening.
    if (!hero) fail('no data-flo="hero" opening');
    else {
      var hs = getComputedStyle(hero), hbx = box(hero), photo = hs.backgroundImage && /url\(/.test(hs.backgroundImage);
      if (!photo) Array.prototype.forEach.call(hero.querySelectorAll('img'), function (img) { var b = box(img); if (b.w >= innerWidth * 0.95 && b.h >= 200) photo = true; });
      Array.prototype.forEach.call(hero.querySelectorAll('*'), function (el) { var b = box(el); if (!photo && b.w >= innerWidth * 0.95 && /url\(/.test(getComputedStyle(el).backgroundImage)) photo = true; });
      if (!photo) fail('the hero has no full-width photo behind it');
      if (hbx.w < innerWidth - 1) fail('the hero is not full bleed');
      if (/gradient/.test(hs.backgroundImage)) warn('gradient on the hero: no gradients over the hero photo');
    }
    if (!root.querySelector('[data-flo="logo"]')) fail('no data-flo="logo" header logo');
    else { var lb = box(root.querySelector('[data-flo="logo"]')); if (Math.abs(lb.x + lb.w / 2 - innerWidth / 2) > 8) fail('the header logo is not centred'); }

    // Buttons.
    var ctas = Array.prototype.filter.call(root.querySelectorAll('[data-flo="cta"]'), function (el) { return !inFooter(el); });
    if (ctas.length < 2) fail('needs a button above the fold AND one at the end (found ' + ctas.length + ')');
    ctas.forEach(function (cta, i) {
      var t = text(cta), b = box(cta);
      if (/^(buy now|shop now|learn more|click here|read more|order now)$/i.test(t)) fail('generic button copy "' + t + '": make it the benefit or the offer');
      if (/[$£€]\s?\d/.test(t)) warn('price on a button: "' + t + '"');
      if (i === 0 && b.y + b.h > fold) fail('first button ends at ' + Math.round(b.y + b.h) + 'px, below the fold (' + fold + 'px) at ' + innerWidth + 'px wide');
      if (Math.abs(b.x + b.w / 2 - innerWidth / 2) > 10) warn('button "' + t.slice(0, 30) + '" is not centred');
      if (b.h < 44) warn('button "' + t.slice(0, 30) + '" is under 44px tall');
      var fill = solid(cta), g = ground(cta);
      if (fill && g !== 'image' && contrast(fill, g) < 2.2) fail('button "' + t.slice(0, 30) + '" blends into its background: change the card or ground behind it, or use the other button style from the site, never an outline');
      // Nothing beside a button, and nothing next to it in its own colour.
      Array.prototype.forEach.call(root.querySelectorAll('a,p,span,div,img,h2,h3,li'), function (el) {
        if (el === cta || el.contains(cta) || cta.contains(el) || inFooter(el)) return;
        var o = box(el); if (!o.w || !o.h) return;
        var overlapY = Math.min(o.y + o.h, b.y + b.h) - Math.max(o.y, b.y);
        var beside = overlapY > Math.min(o.h, b.h) * 0.5 && (o.x >= b.x + b.w - 1 || o.x + o.w <= b.x + 1);
        if (beside && !el.children.length && text(el) && o.w < innerWidth * 0.9) fail('"' + text(el).slice(0, 30) + '" sits beside the button "' + t.slice(0, 30) + '"');
        var gapY = Math.max(o.y - (b.y + b.h), b.y - (o.y + o.h));
        var card = solid(el);
        if (fill && card && near(fill, card) && gapY < 48 && gapY > -1 && o.w > b.w * 0.8 && o.h > 30 && el.getAttribute('data-flo') !== 'cta')
          fail('a block in the button\'s own colour sits right next to "' + t.slice(0, 30) + '": the button must be the highest-contrast thing in its area');
      });
    });
    if (ctas.length >= 2 && footer) {
      var last = box(ctas[ctas.length - 1]), fb = box(footer), first = box(ctas[0]);
      if (last.y < first.y + 400 || fb.y - (last.y + last.h) > 700) warn('no button near the end of the email');
    }

    // Round badges.
    var badges = Array.prototype.filter.call(root.querySelectorAll('*'), function (el) {
      if (inFooter(el) || el.tagName === 'IMG') return false;
      var b = box(el), s = getComputedStyle(el), r = parseFloat(s.borderTopLeftRadius) || 0;
      return b.w >= 56 && b.w <= 240 && Math.abs(b.w - b.h) < 6 && (r >= b.w / 2 - 1 || /%/.test(s.borderTopLeftRadius) && parseFloat(s.borderTopLeftRadius) >= 50) && text(el) && solid(el);
    });
    if (badges.length > 1) fail(badges.length + ' round badges (one at most)');

    // Fonts: each family the email asks for must really be drawn here, not a fallback.
    // Klaviyo images are drawn on Linux, so a family only installed on a Mac counts as missing.
    var cv = document.createElement('canvas').getContext('2d');
    function famOf(stack) { return (stack || '').split(',')[0].trim().replace(/^["']|["']$/g, ''); }
    function drawnHere(fam, el) {
      if (/^(serif|sans-serif|monospace|cursive|fantasy|system-ui|-apple-system|blinkmacsystemfont)$/i.test(fam)) return false;
      // A face file of this family that loaded is drawn: a page loads only the weights it uses,
      // so measuring at another weight would wrongly find a fallback (Grind's Baristica, 12-17).
      if (fileLoaded(fam)) return true;
      var t = 'Hamburgefonstiv 0123 WMQ';
      var cs = el ? getComputedStyle(el) : null;
      var lead = cs ? cs.fontStyle + ' ' + cs.fontWeight + ' ' : '';
      function w(f) { cv.font = lead + '40px ' + f; return cv.measureText(t).width; }
      return !(w('"' + fam + '", monospace') === w('monospace') && w('"' + fam + '", serif') === w('serif'));
    }
    function fileLoaded(fam) {
      var found = false;
      if (document.fonts) document.fonts.forEach(function (f) { if (famOf(f.family).toLowerCase() === fam.toLowerCase() && f.status === 'loaded') found = true; });
      return found;
    }
    var roleEls = [['headline', h1]];
    Array.prototype.forEach.call(root.querySelectorAll('h2,h3'), function (h) { roleEls.push(['heading', h]); });
    var bodyEl = Array.prototype.filter.call(root.querySelectorAll('p,li'), function (p) { return text(p).length > 30 && !inFooter(p); })[0];
    if (bodyEl) roleEls.push(['body copy', bodyEl]);
    if (ctas[0]) roleEls.push(['button', ctas[0]]);
    var famSeen = {};
    roleEls.forEach(function (pair) {
      if (!pair[1]) return;
      var fam = famOf(getComputedStyle(pair[1]).fontFamily);
      if (!fam || famSeen[fam]) return;
      famSeen[fam] = 1;
      if (/^(helvetica( neue)?|arial|sf pro.*|segoe ui|avenir( next)?|san francisco|georgia|times( new roman)?|verdana|tahoma|trebuchet ms|courier( new)?|calibri|cambria|system-ui|-apple-system|blinkmacsystemfont)$/i.test(fam)) {
        // A system font has no web file, so the site is not at fault and nobody can send one: it
        // never fails an email (Arial, 2026-12-21). Flo hosts files for Helvetica and Arial.
        if (!fileLoaded(fam)) warn('the ' + pair[0] + ' font "' + fam + '" is a system font, only on some computers: load the font_faces research_site gave for it with @font-face, or the closest Google Font when it gave none');
      }
      else if (!drawnHere(fam, pair[1])) fail('the ' + pair[0] + ' font "' + fam + '" did not load, so a fallback shows: load the site\'s own font file with @font-face (research_site with design: true lists them), never a stand-in');
    });

    // Type that touches: lines inside one block, or two blocks, whose letters overlap.
    function ink(el) {
      var s = getComputedStyle(el), lh = parseFloat(s.lineHeight), size = parseFloat(s.fontSize);
      if (!(lh > 0)) lh = size * 1.2;
      cv.font = s.fontStyle + ' ' + s.fontWeight + ' ' + s.fontSize + ' ' + s.fontFamily;
      var m = cv.measureText(text(el) || 'Hg'), fa = m.fontBoundingBoxAscent || size * 0.8, fd = m.fontBoundingBoxDescent || size * 0.2;
      // Where the letters really are: the text's own line boxes, never the element's box, which
      // a grid or flex cell stretches to its row (with padding) and would push into the next row.
      var rg = document.createRange(); rg.selectNodeContents(el);
      var rects = Array.prototype.filter.call(rg.getClientRects(), function (r) { return r.width > 0 && r.height > 0; });
      if (rects.length) {
        var tops = [], x0 = Infinity, x1 = -Infinity;
        rects.forEach(function (r) {
          x0 = Math.min(x0, r.left); x1 = Math.max(x1, r.right);
          if (!tops.some(function (t) { return Math.abs(t - r.top) < Math.min(size, lh) * 0.5; })) tops.push(r.top);
        });
        tops.sort(function (p, q) { return p - q; });
        var first = tops[0] + scrollY + fa, last = tops[tops.length - 1] + scrollY + fa;
        return {el: el, x: x0 + scrollX, w: x1 - x0, top: first - m.actualBoundingBoxAscent, bottom: last + m.actualBoundingBoxDescent, lines: tops.length, lh: lh, a: m.actualBoundingBoxAscent, d: m.actualBoundingBoxDescent, size: size};
      }
      var b = box(el), lines = Math.max(1, Math.round(b.h / lh));
      var base = b.y + (lh - fa - fd) / 2 + fa;
      return {el: el, x: b.x, w: b.w, top: base - m.actualBoundingBoxAscent, bottom: base + (lines - 1) * lh + m.actualBoundingBoxDescent, lines: lines, lh: lh, a: m.actualBoundingBoxAscent, d: m.actualBoundingBoxDescent, size: size};
    }
    var inks = Array.prototype.filter.call(root.querySelectorAll('h1,h2,h3,h4,p,span,a,div,li,strong,em,small'), function (el) {
      if (inFooter(el) || !text(el)) return false;
      for (var c = el.firstElementChild; c; c = c.nextElementSibling) if (text(c) && getComputedStyle(c).display !== 'inline') return false;
      var b = box(el); return b.w > 0 && b.h > 0;
    }).map(ink);
    inks.forEach(function (k) {
      if (k.lines > 1 && k.lh < k.a + k.d - 1) fail('the lines of "' + text(k.el).slice(0, 30) + '" overlap: line-height ' + Math.round(k.lh) + 'px for letters ' + Math.round(k.a + k.d) + 'px tall at ' + innerWidth + 'px wide (raise line-height to about ' + (Math.ceil((k.a + k.d) / k.size * 100 + 4) / 100) + ')');
    });
    for (var i = 0; i < inks.length; i++) for (var j = i + 1; j < inks.length; j++) {
      var p = inks[i], q = inks[j];
      if (p.el.contains(q.el) || q.el.contains(p.el)) continue;
      var ox = Math.min(p.x + p.w, q.x + q.w) - Math.max(p.x, q.x), oy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
      if (ox > 4 && oy > 1) fail('"' + text(p.el).slice(0, 24) + '" and "' + text(q.el).slice(0, 24) + '" overlap at ' + innerWidth + 'px wide: give them their own lines and enough line-height');
    }

    // Faces and hands: extend_hero's data-flo-subjects boxes, mapped through the element's own
    // background or object-fit at this width. Nothing may sit over a face or hand, and type ends
    // at least 40px above one.
    function placed(el, W, H) {
      var b = box(el), s = getComputedStyle(el), rw, rh, px, py;
      function len(v, whole, auto) { if (!v || v === 'auto') return auto; return /%$/.test(v) ? whole * parseFloat(v) / 100 : parseFloat(v); }
      if (el.tagName === 'IMG') {
        var fit = s.objectFit, k = fit === 'cover' ? Math.max(b.w / W, b.h / H) : fit === 'contain' || fit === 'scale-down' ? Math.min(b.w / W, b.h / H) : 0;
        if (fit === 'none') k = 1;
        rw = k ? W * k : b.w; rh = k ? H * k : b.h;
        var op = s.objectPosition.split(' ');
        px = /%$/.test(op[0]) ? (b.w - rw) * parseFloat(op[0]) / 100 : parseFloat(op[0]) || 0;
        py = /%$/.test(op[1] || '50%') ? (b.h - rh) * parseFloat(op[1] || '50') / 100 : parseFloat(op[1]) || 0;
        return {x: b.x + px, y: b.y + py, w: rw, h: rh, clip: b};
      }
      var size = s.backgroundSize.split(',')[0].trim();
      if (size === 'cover' || size === 'contain') { var k2 = size === 'cover' ? Math.max(b.w / W, b.h / H) : Math.min(b.w / W, b.h / H); rw = W * k2; rh = H * k2; }
      else {
        var t = size.split(/\s+/);
        rw = len(t[0], b.w, null); rh = len(t[1] || 'auto', b.h, null);
        if (rw === null && rh === null) { rw = W; rh = H; } else if (rw === null) rw = rh * W / H; else if (rh === null) rh = rw * H / W;
      }
      function pos(v, room) { v = (v || '0%').split(',')[0].trim(); return /%$/.test(v) ? room * parseFloat(v) / 100 : parseFloat(v) || 0; }
      return {x: b.x + pos(s.backgroundPositionX, b.w - rw), y: b.y + pos(s.backgroundPositionY, b.h - rh), w: rw, h: rh, clip: b};
    }
    var marks = [];
    Array.prototype.forEach.call(root.querySelectorAll('[data-flo-subjects]'), function (el) {
      var parts = (el.getAttribute('data-flo-subjects') || '').trim().split(/\s+/), dim = /^(\d+)x(\d+)$/.exec(parts[0] || '');
      if (!dim) { if (parts[0] !== 'none') warn('data-flo-subjects should start with the image size, like 1024x2304 (copy it from extend_hero)'); return; }
      var at = placed(el, +dim[1], +dim[2]);
      parts.slice(1).forEach(function (p) {
        var m = /^(face|hand|person):([\d.]+),([\d.]+),([\d.]+),([\d.]+)$/.exec(p); if (!m) return;
        var x0 = Math.max(at.x + at.w * m[2], at.clip.x), y0 = Math.max(at.y + at.h * m[3], at.clip.y);
        var x1 = Math.min(at.x + at.w * m[4], at.clip.x + at.clip.w), y1 = Math.min(at.y + at.h * m[5], at.clip.y + at.clip.h);
        if (x1 - x0 > 2 && y1 - y0 > 2) marks.push({kind: m[1], x0: x0, y0: y0, x1: x1, y1: y1, el: el});
      });
    });
    if (hero && !marks.length && !hero.querySelector('[data-flo-subjects]') && !hero.hasAttribute('data-flo-subjects')) warn('the hero has no data-flo-subjects: put extend_hero\'s subjects_attribute on the element that shows the hero photo (data-flo-subjects="none" for a photo with no people)');
    if (marks.length) {
      var covers = [];
      var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      for (var tn = walker.nextNode(); tn; tn = walker.nextNode()) {
        if (!tn.nodeValue.trim() || inFooter(tn.parentElement)) continue;
        var rg = document.createRange(); rg.selectNodeContents(tn);
        Array.prototype.forEach.call(rg.getClientRects(), function (r) { if (r.width && r.height) covers.push({what: '"' + tn.nodeValue.trim().slice(0, 30) + '"', x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height, text: true, el: tn.parentElement}); });
      }
      Array.prototype.forEach.call(root.querySelectorAll('[data-flo="cta"],[data-flo="logo"],[data-flo="badge"],*'), function (el) {
        if (inFooter(el)) return;
        var s = getComputedStyle(el), c = rgb(s.backgroundColor), panel = s.backdropFilter && s.backdropFilter !== 'none' || c && c.a > 0.05 && c.a < 0.95;
        var named = el.getAttribute('data-flo'); if (!panel && !/^(cta|logo|badge)$/.test(named || '')) return;
        var b = box(el); if (b.w && b.h && b.w < innerWidth * 0.98) covers.push({what: named ? 'the ' + named : 'a see-through panel', x: b.x, y: b.y, w: b.w, h: b.h, el: el});
      });
      var said = {};
      marks.forEach(function (f) {
        covers.forEach(function (o) {
          if (o.el === f.el) return;
          var head = f.kind !== 'person', gap = head && o.text ? 40 : head ? 8 : 0;
          var ox = Math.min(o.x + o.w, f.x1 + (head ? 8 : 0)) - Math.max(o.x, f.x0 - (head ? 8 : 0)), oy = Math.min(o.y + o.h, f.y1) - Math.max(o.y, f.y0 - gap);
          if (ox <= 1 || oy <= 1) return;
          var key = f.kind + o.what; if (said[key]) return; said[key] = 1;
          if (head) fail(o.what + ' sits over a ' + f.kind + ' in the photo at ' + innerWidth + 'px wide' + (o.text ? ' (type must end at least 40px above it)' : '') + ': move it, or show the photo lower');
          else if (o.text) warn(o.what + ' sits over the person in the photo at ' + innerWidth + 'px wide: keep type on the open backdrop');
        });
      });
    }

    // Footer.
    if (!footer) fail('no data-flo="footer" footer');
    else {
      var ft = text(footer), fb2 = box(footer);
      if (!/organization\.full_address/.test(footer.innerHTML)) fail('footer is missing {{ organization.full_address }}');
      var unsub = Array.prototype.filter.call(footer.querySelectorAll('a'), function (a) { return /unsubscribe/i.test(text(a)); })[0];
      if (!unsub) fail('footer is missing a live Unsubscribe link');
      else if (!/underline/.test(getComputedStyle(unsub).textDecorationLine)) warn('Unsubscribe is not underlined');
      if (/getting this (email )?because|you received this/i.test(ft)) fail('footer has a "you\'re getting this because" line');
      var pills = Array.prototype.filter.call(footer.querySelectorAll('a'), function (a) { var s = getComputedStyle(a); return parseFloat(s.borderTopWidth) >= 1 && parseFloat(s.borderTopLeftRadius) >= 16 && text(a); });
      if (pills.length !== 3) warn('footer should have 3 stacked outline pill links (found ' + pills.length + ')');
      else if (Math.abs(box(pills[0]).y - box(pills[1]).y) < 10) warn('footer pill links should be stacked, not in a row');
      if (!footer.querySelector('svg, img[alt], a[aria-label]')) warn('footer has no social icons: add the networks the brand\'s site links to. If it links to none, leave them out: never guess a profile and never ask for one');
      if (!footer.querySelector('[data-flo="footer-logo"], img, svg')) warn('footer is missing the wordmark');
      if (!solid(footer)) warn('footer should be a solid brand colour with a hard top edge');
      if (/gradient/.test(getComputedStyle(footer).backgroundImage)) fail('gradient in the footer');
      if (fb2.y + fb2.h < out.height - 4) warn('something sits below the footer');
      Array.prototype.forEach.call(root.querySelectorAll('p,small,div,span'), function (el) {
        if (el.children.length || !/not been evaluated|food and drug|\bFDA\b|results may vary|terms apply/i.test(text(el))) return;
        if (inFooter(el)) fail('fine print sits inside the footer: it goes right above it');
      });
    }
    return out;
  }
  // Check CSS background images really load before measuring.
  window.__floBroken = {};
  var urls = [];
  Array.prototype.forEach.call(document.querySelectorAll('*'), function (el) { var m = /url\(["']?([^"')]+)["']?\)/.exec(getComputedStyle(el).backgroundImage || ''); if (m && !/^data:/.test(m[1]) && urls.indexOf(m[1]) < 0) urls.push(m[1]); });
  var left = urls.length;
  function done() {
    var result; try { result = run(); } catch (e) { result = {problems: ['check script error: ' + e.message], warnings: [], photos: [], headings: [], height: 0, width: innerWidth}; }
    var pre = document.createElement('script'); pre.type = 'application/json'; pre.id = 'flo-measure'; pre.textContent = JSON.stringify(result).replace(/</g, '\\u003c'); document.documentElement.appendChild(pre);
    try { parent.postMessage({flo: pre.textContent}, '*'); } catch (e) {}
  }
  if (!left) return setTimeout(done, 50);
  urls.forEach(function (u) { var i = new Image(); i.onload = i.onerror = function (ev) { if (ev.type === 'error') window.__floBroken[u] = 1; if (--left === 0) done(); }; i.src = u; });
  setTimeout(function () { if (left > 0) { left = -1; done(); } }, 4000);
})();
</script>
"""


def find_chrome():
    for candidate in CHROMES:
        if not candidate:
            continue
        if os.path.isabs(candidate) and os.path.exists(candidate):
            return candidate
        found = shutil.which(candidate)
        if found:
            return found
    return None


def chrome(binary, profile, args, timeout=90):
    base = [binary, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
            "--force-device-scale-factor=1", "--no-first-run", "--disable-extensions",
            "--allow-file-access-from-files", f"--user-data-dir={profile}"]
    try:
        return subprocess.run(base + args, capture_output=True, text=True, timeout=timeout,
                              encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 1, "", "Chrome did not finish in time")


def with_script(source, extra):
    lower = source.lower()
    i = lower.rfind("</body>")
    return source[:i] + extra + source[i:] if i >= 0 else source + extra


# Chrome will not lay a window out narrower than about 500px, so the email is always
# rendered inside a frame of the exact width (its media queries see that width). The phone
# view is drawn at twice the size, like a phone's screen (CSS zoom: a scaled transform left
# long emails blank below the first screens).
SCALE = {600: 1, 390: 2}
WRAPPER = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#fff;overflow:hidden}
iframe{border:0;display:block;width:__W__px;height:__H__px;zoom:__S__;margin-top:-__TOP__px}
</style></head><body><iframe src="__SRC__"></iframe><script>
addEventListener('message', function (e) {
  if (!e.data || !e.data.flo) return;
  var s = document.createElement('script'); s.type = 'application/json'; s.id = 'flo-measure';
  s.textContent = e.data.flo; document.documentElement.appendChild(s);
});
</script></body></html>"""


def framed(path, width, height, top, extra=""):
    """Temp copies beside the email: the email (plus any script) and the frame around it."""
    folder = os.path.dirname(path)
    base = os.path.basename(path)
    inner = os.path.join(folder, f".flo-inner-{width}-{base}")
    outer = os.path.join(folder, f".flo-frame-{width}-{base}")
    with open(path, encoding="utf-8") as f:
        source = f.read()
    with open(inner, "w", encoding="utf-8") as f:
        f.write(with_script(source, extra) if extra else source)
    scale = SCALE.get(width, 1)
    with open(outer, "w", encoding="utf-8") as f:
        f.write(WRAPPER.replace("__W__", str(width)).replace("__H__", str(height))
                .replace("__S__", str(scale)).replace("__TOP__", str(top))
                .replace("__SRC__", pathlib.Path(inner).resolve().as_uri()))
    return inner, outer


def measure(binary, profile, path, width):
    script = MEASURE.replace("__FOLD_PHONE__", str(FOLD[390])).replace("__FOLD_DESK__", str(FOLD[600]))
    inner, outer = framed(path, width, 900, 0, script)
    try:
        out = chrome(binary, profile, ["--window-size=1000,900", "--virtual-time-budget=9000",
                                       "--dump-dom", pathlib.Path(outer).resolve().as_uri()])
    finally:
        os.remove(inner)
        os.remove(outer)
    m = re.search(r'<script type="application/json" id="flo-measure">(.*?)</script>', out.stdout, re.S)
    if not m:
        return {"problems": ["the email could not be rendered: " + (out.stderr or "no output")[-200:]],
                "warnings": [], "photos": [], "headings": [], "height": 0, "width": width}
    got = json.loads(m.group(1))
    # Never pass a view that was really measured at another width.
    if abs((got.get("width") or width) - width) > 2:
        got["problems"].insert(0, f"rendered {got.get('width')}px wide instead of {width}px, so this view was not checked")
    return got


def shoot(binary, profile, path, width, height, out_png, offset=0, full=None):
    """A screenshot at this width: `height` CSS px of the email, starting `offset` px down."""
    scale = SCALE.get(width, 1)
    inner, outer = framed(path, width, full or (offset + height), offset)
    try:
        chrome(binary, profile, [f"--window-size={max(width * scale, 500)},{height * scale}",
                                 "--virtual-time-budget=6000", f"--screenshot={out_png}",
                                 pathlib.Path(outer).resolve().as_uri()])
    finally:
        os.remove(inner)
        os.remove(outer)
    return os.path.exists(out_png)


def static_checks(path, meta, fail, warn):
    with open(path, encoding="utf-8") as f:
        source = f.read()
    if not meta["subject"]:
        fail("no subject line in the flo comment")
    if not meta["preview"]:
        fail("no preview text in the flo comment")
    elif not 35 <= len(meta["preview"]) <= 120:
        warn(f"preview text is {len(meta['preview'])} characters (aim for 40 to 110)")
    for field in ("subject", "preview"):
        if "\u2014" in meta[field] or "\u2013" in meta[field]:
            fail(f"em or en dash in the {field}")
    if re.search(r"when you (register|sign up)", source, re.I):
        fail('"when you register" offer wording: the hero offer is the live sale or the welcome offer')
    if re.search(r"\bday \d+ of \d+\b", source, re.I):
        fail('"Day X of X" label')
    if len(re.findall(r"<marquee|data-flo=\"ticker\"", source, re.I)) > 1:
        fail("more than one ticker")


def main(argv):
    if len(argv) < 2 or argv[1] in ('-h', '--help'):
        print(__doc__)
        return 2
    brand_dir = os.path.abspath(argv[1])
    only = set(os.path.basename(a) for a in argv[2:])
    binary = find_chrome()
    if not binary:
        print("FAIL no Chrome, Chromium or Edge found. Install Google Chrome, or set FLO_CHROME to a browser binary.")
        return 1
    shots = os.path.join(brand_dir, "shots")
    os.makedirs(shots, exist_ok=True)
    listed = list_emails(brand_dir)
    if not listed:
        print(f"No emails in {os.path.join(brand_dir, 'emails')}")
        return 1
    fails = 0
    photo_use, heading_use = {}, {}
    profile = tempfile.mkdtemp(prefix="flo-chrome-")
    try:
        for meta in listed:
            name = meta["file"]
            path = os.path.join(brand_dir, "emails", name)
            problems, warnings = [], []
            static_checks(path, meta, problems.append, warnings.append)
            if only and name not in only:
                # Still read its photos and headings, so repeats across the flow are caught.
                m = measure(binary, profile, path, 600)
            else:
                m = None
                for width in (600, 390):
                    got = measure(binary, profile, path, width)
                    label = "phone" if width == 390 else "desktop"
                    for p in got["problems"]:
                        line = p if width == 600 else f"{p} ({label})"
                        base = re.sub(r" \((phone|desktop)\)$| at \d+px wide|\d+px", "", line)
                        if not any(re.sub(r" \((phone|desktop)\)$| at \d+px wide|\d+px", "", x) == base for x in problems):
                            problems.append(line)
                    for w in got["warnings"]:
                        if w not in warnings:
                            warnings.append(w)
                    stem = os.path.join(shots, f"{name[:-5]}-{width}")
                    height = max(got.get("height") or 0, 400)
                    step = SLICE // SCALE[width]
                    if shoot(binary, profile, path, width, min(height, 16000 // SCALE[width]), stem + ".png", 0, height):
                        for i, top in enumerate(range(0, height, step)):
                            shoot(binary, profile, path, width, min(step, height - top), f"{stem}-part{i + 1}.png", top, height)
                    if width == 600:
                        m = got
            for src in set(m.get("photos", [])):
                photo_use.setdefault((meta["flow"], src), []).append(name)
            for h in set(m.get("headings", [])):
                heading_use.setdefault(h.lower(), []).append(name)
            if only and name not in only:
                continue
            for p in problems:
                fails += 1
                print(f"FAIL {name}: {p}")
            for w in warnings:
                print(f"WARN {name}: {w}")
            if not problems and not warnings:
                print(f"OK   {name}")
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    in_flow = {}
    for meta in listed:
        in_flow[meta["flow"]] = in_flow.get(meta["flow"], 0) + 1
    for (flow, src), used in sorted(photo_use.items()):
        # A picture in every email of a flow of 3 or more is a shared part (a texture);
        # in only some of them, or in both emails of a pair, it is a repeat.
        if 1 < len(used) < max(in_flow[flow], 3):
            fails += 1
            print(f"FAIL photo used in {len(used)} {flow} emails ({', '.join(sorted(used))}): {src[-60:]} (no photo repeats in a flow)")
    across = {}
    for (flow, src), used in photo_use.items():
        across.setdefault(src, set()).add(flow)
    for src, flows in sorted(across.items()):
        if len(flows) > 1:
            print(f"WARN photo used in more than one flow ({', '.join(sorted(flows))}): {src[-60:]}")
    for heading, used in sorted(heading_use.items()):
        if len(used) > 1 and len(heading) > 12:
            fails += 1
            print(f'FAIL heading "{heading[:50]}" repeats in {", ".join(sorted(used))}')
    print(f"\nScreenshots: {shots} (NAME-600.png and NAME-390.png, plus -partN slices)")
    print("""
LOOK (open every email's slices and judge these by eye; fix what fails, at most two passes):
 1 Above the fold it looks striking: a real photo, the offer or promise huge, the button obvious.
 2 Seamless hero: the type sits on the photo's own backdrop. No visible join where the photo was
   extended, and no hard seam or muddy fade where any photo ends.
 3 The header logo is the same colour as the headline.
 4 Type is never over a face, a product or a busy part of the photo, and reads easily.
 5 No person is cropped or cut off. No ragged cutouts. No ad creative with baked-in text.
 6 The button is the highest-contrast thing in its area.
 7 Equal gaps between sections. Nothing cramped, nothing floating.
 8 The same header, type, button, card style and footer in every email of the flow.
 9 It leads with the same pain or dream outcome, and the same offer, as the site and the live ads.
10 Welcome email 1: the hero shows the core offer AND the product range.
11 Every claim, price, review, stat and guarantee is on the brand's site or in its ads.
12 Reviews look like the site's own review cards; buttons and colours follow the site.
13 The ground is one of the brand's own colours, never a colour picked from the photo, and the
   hero runs into the first section with no visible join.
14 Press shows real publication logos, centred. No heading ends on a one-word line.
""")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
