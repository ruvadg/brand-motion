/* Personalidad «juguetón»: las cosas caen, rebotan, saltan y giran.
   Sustituye la animación de paleta, patrón, tipografía, versiones, mockups, frase y cierre.
   La construcción del logo la mueve film.js con las curvas de PIEL (estilos/jugueton.py). */
(window.BM_ESTILOS = window.BM_ESTILOS || []).push(function (ESC, m) {
  "use strict";
  const tl = m.tl;
  const $ = m.$;
  const $$ = m.$$;
  const REBOTE = "back.out(1.9)";
  const GOMA = "elastic.out(1, 0.55)";

  /* PALETA: cartas que caen boca abajo, rebotan y se voltean una por una */
  ESC.paleta = function (e) {
    const R = "#" + e.id + " ";
    if (e.formato === "franjas") {
      // franjas a todo lo alto: caen una tras otra, rebotan y más tarde hacen una ola, como teclas
      $$(R + ".pf").forEach((el, i) => {
        const t = e.k.cae + i * 0.09;
        tl.fromTo(el, { y: -1520 }, { y: 0, duration: 0.95, ease: "bounce.out" }, t);
        tl.fromTo(el.querySelector(".pf-num"), { scale: 0, rotation: -18 }, { scale: 1, rotation: 0, duration: 0.6, ease: "back.out(2.2)", transformOrigin: "0% 100%" }, t + 0.72);
        tl.fromTo(el.querySelectorAll(".pf-role, .pf-name, .pf-code"), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: REBOTE, stagger: 0.08 }, t + 0.84);
        tl.fromTo(el, { y: 0 }, { keyframes: { y: [0, -64, 0] }, duration: 0.6, ease: "sine.inOut", immediateRender: false }, e.k.ola + i * 0.1);
      });
      return;
    }
    $$(R + ".pj").forEach((el, i) => {
      const giro = parseFloat(el.getAttribute("data-giro"));
      const flip = el.querySelector(".pj-flip");
      tl.fromTo(el, { y: -1250, rotation: giro * 5 }, { y: 0, rotation: giro, duration: 0.85, ease: "bounce.out" }, e.k.cae + i * 0.1);
      tl.fromTo(flip, { rotationY: 180 }, { rotationY: 0, duration: 0.6, ease: "back.out(1.6)" }, e.k.gira + i * 0.13);
      tl.fromTo(el.querySelectorAll(".pj-ico .ico"), { scale: 0, rotation: -40 }, { scale: 1, rotation: 0, duration: 0.6, ease: "back.out(2.4)", transformOrigin: "50% 50%" }, e.k.gira + i * 0.13 + 0.28);
      tl.fromTo(el, { scale: 1 }, { scale: 0, rotation: giro + 22, duration: 0.34, ease: "back.in(1.8)", immediateRender: false }, e.k.sale + i * 0.05);
    });
  };

  /* PATRÓN: el mosaico se arma ficha por ficha, los renglones se deslizan y los íconos dan una vuelta */
  ESC.patron = function (e) {
    const R = "#" + e.id + " ";
    const t = e.k.entra;
    const dur = Math.max(1.5, e.t1 - t + 0.7);
    $$(R + ".pt-fila").forEach((fila) => {
      const dir = parseFloat(fila.getAttribute("data-dir"));
      tl.fromTo(fila, { x: dir * 150 }, { x: dir * -230, duration: dur, ease: "sine.inOut" }, t);
    });
    $$(R + ".pt").forEach((el) => {
      const o = parseFloat(el.getAttribute("data-o"));
      const ico = el.querySelector(".ico");
      tl.fromTo(el, { scale: 0 }, { scale: 1, duration: 0.45, ease: "back.out(1.7)" }, t + o * 0.028);
      if (!ico) return;
      tl.fromTo(ico, { scale: 0, rotation: -90 }, { scale: 1, rotation: 0, duration: 0.55, ease: "back.out(2.2)", transformOrigin: "50% 50%" }, t + 0.16 + o * 0.028);
      tl.fromTo(ico, { rotation: 0 }, { rotation: 360, duration: 0.9, ease: "back.inOut(1.3)", transformOrigin: "50% 50%", immediateRender: false }, t + 1.35 + o * 0.035);
    });
  };

  /* TIPOGRAFÍA: la muestra crece como de goma y los pesos entran rebotando */
  ESC.tipografia = function (e) {
    const R = "#" + e.id + " ";
    const t = e.k.entra + (e.tr ? 0.2 : 0);
    tl.fromTo(R + ".ty-aa", { scale: 0, rotation: -12 }, { scale: 1, rotation: 0, duration: 1.2, ease: GOMA, transformOrigin: "35% 70%" }, t);
    tl.fromTo(R + ".ty-label, " + R + ".ty-count", { opacity: 0, y: -16 }, { opacity: 1, y: 0, duration: 0.5, ease: REBOTE }, t + 0.15);
    tl.fromTo(R + ".ty-name", { yPercent: 130 }, { yPercent: 0, duration: 0.7, ease: REBOTE }, t + 0.35);
    tl.fromTo(R + ".ty-w", { x: 140, opacity: 0 }, { x: 0, opacity: 1, duration: 0.55, ease: REBOTE, stagger: 0.09 }, t + 0.6);
    tl.fromTo(R + ".ty-rule", { scaleX: 0 }, { scaleX: 1, transformOrigin: "0% 50%", duration: 0.5, ease: "power2.out", stagger: 0.09 }, t + 0.7);
    tl.fromTo(R + ".ty-par", { opacity: 0, y: 18 }, { opacity: 0.92, y: 0, duration: 0.6, ease: REBOTE }, t + 1.2);
    tl.fromTo(R + ".ty-aa", { rotation: 0 }, { rotation: 2.4, duration: Math.max(1, e.t1 - t - 1.3), ease: "sine.inOut", immediateRender: false }, t + 1.25);
  };

  /* VERSIONES DEL LOGO: cada marco salta y su logo se arma a saltos */
  ESC.versiones = function (e) {
    const R = "#" + e.id + " ";
    $$(R + ".vs-celda").forEach((el, i) => {
      const t = e.k.entra + i * 0.2;
      tl.fromTo(el, { scale: 0.5, opacity: 0, rotation: i % 2 ? 4 : -4 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.6, ease: "back.out(1.8)" }, t);
      el.querySelectorAll(".vs-p").forEach((p, j) => {
        tl.fromTo(p, { scale: 0, rotation: j % 2 ? 18 : -18 }, { scale: 1, rotation: 0, duration: 0.55, ease: "back.out(2.2)", transformOrigin: "50% 50%" }, t + 0.22 + j * 0.045);
      });
      tl.fromTo(el.querySelector(".vs-nom"), { opacity: 0 }, { opacity: 0.75, duration: 0.4 }, t + 0.5);
    });
  };

  /* MOCKUPS: cartas premium que se desbloquean y después llenan la pantalla con un zoom leve */
  ESC.toma_imagen = function (e) {
    const R = "#" + e.id + " ";
    const k = e.k;
    const lado = e.lado;
    const s0 = e.s0;                       // escala de la carta mientras es carta (a escala 1 llena la pantalla)
    const fin = k.sale != null ? k.sale : e.t1 + 0.7;
    // los rayos giran según el tiempo absoluto: no saltan de una carta a la siguiente
    tl.fromTo(R + ".pr-rayos", { rotation: e.t0 * 16 }, { rotation: (e.t1 + 0.4) * 16, duration: e.t1 - e.t0 + 0.4, ease: "none" }, e.t0);
    tl.fromTo(R + ".pr-halo", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.45, ease: "power2.out" }, k.entra + 0.1);
    // entra boca abajo, desde abajo
    tl.fromTo(R + ".pr-pos", { y: 950, rotation: lado * -14, scale: s0 * 0.78 }, { y: 0, rotation: lado * -3, scale: s0 * 0.9, duration: 0.42, ease: "back.out(1.5)" }, k.entra);
    // se carga: tiembla, y el sello se rompe
    tl.fromTo(R + ".pr-pos", { rotation: lado * -3 }, { keyframes: { rotation: [lado * -3, 2.6, -2.6, 2, -1.4, 0] }, duration: 0.26, ease: "none", immediateRender: false }, k.gira - 0.26);
    tl.fromTo(R + ".pr-sello", { scale: 1, opacity: 1 }, { scale: 2, opacity: 0, duration: 0.3, ease: "power2.out" }, k.gira - 0.1);
    // gira
    tl.fromTo(R + ".pr-flip", { rotationY: 180 }, { rotationY: 0, duration: 0.5, ease: "back.out(1.3)" }, k.gira);
    tl.fromTo(R + ".pr-pos", { scale: s0 * 0.9 }, { scale: s0 * 1.06, duration: 0.35, ease: "power2.out", immediateRender: false }, k.gira);
    // destello y chispas
    tl.fromTo(R + ".pr-flash", { opacity: 0 }, { keyframes: { opacity: [0, 0.32, 0] }, duration: 0.3, ease: "none" }, k.gira + 0.1);
    $$(R + ".pr-ch").forEach((el, i) => {
      const dx = parseFloat(el.getAttribute("data-dx"));
      const dy = parseFloat(el.getAttribute("data-dy"));
      tl.fromTo(el, { x: 0, y: 0, scale: 0 }, { x: dx, y: dy, scale: 1, duration: 0.6, ease: "power3.out" }, k.gira + 0.12 + i * 0.008);
      tl.fromTo(el, { scale: 1 }, { scale: 0, duration: 0.3, ease: "power2.in", immediateRender: false }, k.gira + 0.7 + (i % 5) * 0.03);
    });
    // la carta crece hasta llenar la pantalla y sigue con un zoom leve; un brillo la cruza
    tl.fromTo(R + ".pr-pos", { scale: s0 * 1.06 }, { scale: 1, duration: 0.5, ease: "power3.inOut", immediateRender: false }, k.llena);
    tl.fromTo(R + ".pr-pos", { scale: 1 }, { scale: 1.07, duration: Math.max(0.4, fin - k.llena - 0.5), ease: "none", immediateRender: false }, k.llena + 0.5);
    tl.fromTo(R + ".pr-brillo", { xPercent: -180 }, { xPercent: 320, duration: 0.9, ease: "power2.inOut" }, k.llena + 0.35);
    // se va atravesando la cámara para dejar sitio a la siguiente
    if (k.sale != null) {
      tl.fromTo(R + ".pr-pos", { opacity: 1 }, { opacity: 0, duration: 0.2, ease: "power1.in", immediateRender: false }, k.sale);
    }
  };

  /* FRASE: palabras que saltan y confeti de la paleta */
  ESC.frase = function (e) {
    const R = "#" + e.id + " ";
    const t = e.k.entra;
    $$(R + ".fj .w").forEach((el, i) => {
      tl.fromTo(el, { scale: 0, rotation: i % 2 ? 14 : -14, y: 40 }, { scale: 1, rotation: 0, y: 0, duration: 0.6, ease: REBOTE }, t + 0.1 + i * 0.13);
      tl.fromTo(el, { scale: 1 }, { scale: 0, duration: 0.3, ease: "back.in(1.8)", immediateRender: false }, e.t1 - 1.0 + i * 0.03);
    });
    tl.fromTo(R + ".fr-sub", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.6, ease: REBOTE }, t + 0.9);
    tl.to(R + ".fr-sub", { opacity: 0, duration: 0.3 }, e.t1 - 1.0);
    $$(R + ".cf").forEach((el, i) => {
      const dx = parseFloat(el.getAttribute("data-dx"));
      const dy = parseFloat(el.getAttribute("data-dy"));
      const rot = parseFloat(el.getAttribute("data-rot"));
      tl.fromTo(el, { x: 0, y: 0, scale: 0, rotation: 0 }, { x: dx, y: dy, scale: 1, rotation: rot, duration: 1.0, ease: "power3.out" }, t + 0.2 + i * 0.015);
      tl.fromTo(el, { y: dy }, { y: dy + 46, rotation: rot + 40, duration: Math.max(1, e.t1 - t - 1.2), ease: "sine.inOut", immediateRender: false }, t + 1.2 + i * 0.015);
      tl.to(el, { scale: 0, duration: 0.3, ease: "back.in(2)" }, e.t1 - 1.0 + (i % 6) * 0.03);
    });
  };

  /* CIERRE: el logo se arma pieza por pieza */
  ESC.cierre = function (e) {
    const R = "#" + e.id + " ";
    $$(R + ".cj").forEach((el) => {
      const i = parseInt(el.getAttribute("data-i"), 10);
      tl.fromTo(el, { scale: 0, rotation: i % 2 ? 18 : -18 }, { scale: 1, rotation: 0, duration: 0.65, ease: "back.out(2.2)", transformOrigin: "50% 50%" }, e.k.golpe + i * e.k.cada);
    });
    tl.fromTo(R + ".ci-txt", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.6, ease: REBOTE }, e.k.golpe + 1.3);
    tl.fromTo(R + ".ci-lock", { scale: 1 }, { scale: 1.03, duration: Math.max(1.5, e.t1 - e.k.golpe - 1.4), ease: "sine.inOut", svgOrigin: m.CX + " " + m.CY }, e.k.golpe + 1.4);
    if (e.k.fade != null) tl.fromTo(R + ".ci-fade", { opacity: 0 }, { opacity: 1, duration: 0.65, ease: "sine.inOut" }, e.k.fade);
  };
});
