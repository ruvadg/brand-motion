/* brand-motion · motor de la línea de tiempo.
   DATA lo inyecta scripts/bmlib/construir.py: escenas, tiempos absolutos y geometría del logo.
   Reglas de HyperFrames que este archivo respeta:
   - una sola línea de tiempo GSAP en pausa, registrada en window.__timelines["main"];
   - todo depende solo del tiempo (sin timers, sin azar, sin red);
   - se animan los hijos de cada .clip, nunca el .clip;
   - lo que se dibuja a mano (logo, recortes) usa propiedades con setter, para que
     cualquier salto en el tiempo lo redibuje. */
(function () {
  "use strict";
  window.__timelines = window.__timelines || {};
  const tl = gsap.timeline({ paused: true });
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  const SLOW = "power2.inOut";
  const SOFT = "power3.inOut";
  const CX = DATA.W / 2;
  const CY = DATA.H / 2;
  const FAR = 3200;

  /* Objeto con propiedades que avisan al cambiar: GSAP las anima y `fn` redibuja. */
  function vigia(vals, fn) {
    const o = {};
    Object.keys(vals).forEach((k) =>
      Object.defineProperty(o, k, {
        get: () => vals[k],
        set: (v) => { vals[k] = v; fn(); },
      }),
    );
    return o;
  }

  /* =====================================================================
     TRANSICIONES FIRMA
     plano: un borde recto (con el ángulo del logo) que cruza el cuadro
     círculo: una apertura circular
     ===================================================================== */
  function franja(n, dA, dB) {
    // polígono entre dos rectas paralelas, medido desde el centro del cuadro
    const tx = -n[1], ty = n[0];
    const p = (d, s) => (CX + n[0] * d + tx * s).toFixed(1) + "px " + (CY + n[1] * d + ty * s).toFixed(1) + "px";
    return "polygon(" + p(dA, FAR) + "," + p(dA, -FAR) + "," + p(dB, -FAR) + "," + p(dB, FAR) + ")";
  }
  function revelar(el, tr, at, dur) {
    // descubre `el` de un lado al otro (o desde el centro)
    if (!el) return;
    const v = { d: 0 };
    const pinta = () => {
      if (v.d >= 0.9999) { el.style.clipPath = "none"; return; }
      if (tr.forma === "circulo") {
        el.style.clipPath = "circle(" + (v.d * tr.rmax).toFixed(1) + "px at " + tr.c[0] + "px " + tr.c[1] + "px)";
      } else {
        el.style.clipPath = franja(tr.n, -FAR, tr.dmin + (tr.dmax - tr.dmin) * v.d);
      }
    };
    const o = vigia(v, pinta);
    pinta();
    tl.fromTo(o, { d: 0 }, { d: 1, duration: dur, ease: SOFT }, at);
  }
  function telon(el, tr, at, dur) {
    // un panel cruza el cuadro: lo cubre a la mitad del recorrido y lo descubre
    if (!el) return;
    const v = { d: 0 };
    const ancho = (tr.dmax - tr.dmin) * 1.6;
    const pinta = () => {
      if (tr.forma === "circulo") {
        if (v.d <= 0.5) {
          el.style.maskImage = el.style.webkitMaskImage = "none";
          el.style.clipPath = "circle(" + (v.d * 2 * tr.rmax).toFixed(1) + "px at " + tr.c[0] + "px " + tr.c[1] + "px)";
        } else {
          const r = ((v.d - 0.5) * 2 * tr.rmax).toFixed(1);
          const m = "radial-gradient(circle at " + tr.c[0] + "px " + tr.c[1] + "px, transparent " + r + "px, #000 " + r + "px)";
          el.style.clipPath = "none";
          el.style.maskImage = el.style.webkitMaskImage = m;
        }
      } else {
        const lead = tr.dmin + (tr.dmax + ancho - tr.dmin) * v.d;
        el.style.clipPath = franja(tr.n, lead - ancho, lead);
      }
    };
    const o = vigia(v, pinta);
    pinta();
    tl.fromTo(o, { d: 0 }, { d: 1, duration: dur, ease: tr.forma === "circulo" ? "sine.inOut" : SOFT }, at);
  }
  function entrada(e) {
    const tr = e.tr;
    if (!tr) return;
    if (tr.tipo === "revelar") {
      revelar($("#" + e.id + "-band"), tr, tr.t, tr.d);
      revelar($("#" + e.id + "-in"), tr, tr.t + 0.12, tr.d);
    } else if (tr.tipo === "telon") {
      telon($("#" + e.id + "-tla"), tr, tr.t, tr.d);
      telon($("#" + e.id + "-tlb"), tr, tr.t + 0.1, tr.d);
    } else if (tr.tipo === "fundido") {
      tl.fromTo("#" + e.id + "-in", { opacity: 0 }, { opacity: 1, duration: tr.d, ease: "sine.inOut" }, tr.t);
    } else if (tr.tipo === "tablero") {
      fichas("#" + e.id + "-tb .tb", tr.t, true);
    }
  }
  /* Firma «tablero»: una cuadrícula de fichas cubre el cuadro en diagonal y se retira.
     El corte entre escenas ocurre debajo, cuando todas están puestas (a los 0.62 s). */
  function fichas(sel, at, retira) {
    $$(sel).forEach((el) => {
      const d = parseFloat(el.getAttribute("data-d")) * 0.025;
      tl.fromTo(el, { scale: 0 }, { scale: 1.02, duration: 0.3, ease: "back.out(1.6)" }, at + d);
      if (retira) tl.fromTo(el, { scale: 1.02 }, { scale: 0, duration: 0.3, ease: "back.in(1.6)", immediateRender: false }, at + 0.66 + d);
    });
  }

  /* Trazo que se dibuja: se mide el contorno ya con su `d` puesto. */
  function trazar(el, at, dur, ease) {
    const len = el.getTotalLength();
    el.style.strokeDasharray = len.toFixed(3) + " " + (len + 2).toFixed(3);
    el.style.strokeDashoffset = (len + 1).toFixed(3);
    tl.fromTo(el, { strokeDashoffset: len + 1 }, { strokeDashoffset: 0, duration: dur, ease: ease || SLOW }, at);
  }
  /* Dibuja un trazo con una punta que avanza por él (la línea que arma el logo). */
  function lineaConPunta(el, punta, at, dur) {
    if (!el) return;
    const len = el.getTotalLength();
    el.style.strokeDasharray = len.toFixed(3) + " " + (len + 2).toFixed(3);
    const v = { p: 0 };
    const pinta = () => {
      const p = Math.max(0, Math.min(1, v.p));
      el.style.strokeDashoffset = ((len + 1) * (1 - p)).toFixed(3);
      if (punta) {
        const pt = el.getPointAtLength(len * p);
        punta.setAttribute("cx", pt.x.toFixed(3));
        punta.setAttribute("cy", pt.y.toFixed(3));
        punta.style.opacity = p > 0.002 && p < 0.998 ? "1" : "0";
      }
    };
    const o = vigia(v, pinta);
    pinta();
    tl.fromTo(o, { p: 0 }, { p: 1, duration: dur, ease: "power1.inOut" }, at);
  }

  /* Descubre lo que hay dentro de un rectángulo de recorte, de un lado al otro.
     Se cambian los atributos del rectángulo (no una transformación): funciona igual con
     cualquier origen y en cualquier salto de tiempo. org: "0% 50%" izquierda, "100% 50%" derecha,
     "50% 0%" arriba, "50% 100%" abajo. */
  function barrer(el, org, at, dur) {
    if (!el) return;
    const x = parseFloat(el.getAttribute("x"));
    const y = parseFloat(el.getAttribute("y"));
    const w = parseFloat(el.getAttribute("width"));
    const h = parseFloat(el.getAttribute("height"));
    const v = { p: 0 };
    const pinta = () => {
      const p = Math.max(0, Math.min(1, v.p));
      if (org === "100% 50%") { el.setAttribute("x", (x + w * (1 - p)).toFixed(3)); el.setAttribute("width", (w * p).toFixed(3)); }
      else if (org === "50% 0%") { el.setAttribute("height", (h * p).toFixed(3)); }
      else if (org === "50% 100%") { el.setAttribute("y", (y + h * (1 - p)).toFixed(3)); el.setAttribute("height", (h * p).toFixed(3)); }
      else { el.setAttribute("width", (w * p).toFixed(3)); }
    };
    const o = vigia(v, pinta);
    pinta();
    tl.fromTo(o, { p: 0 }, { p: 1, duration: dur, ease: SOFT }, at);
  }

  /* Entrada de las piezas del isotipo según la firma. */
  function piezas(sel, ent, at) {
    if (ent.tipo === "escala") {
      // cada pieza crece desde su propio centro (transform-box: fill-box en el CSS)
      tl.fromTo(sel, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 1.1, ease: "back.out(1.4)", stagger: 0.12, transformOrigin: "50% 50%" }, at);
    } else {
      tl.fromTo(sel, { x: ent.x, y: ent.y }, { x: 0, y: 0, duration: 1.25, ease: "expo.out", stagger: 0.12 }, at);
    }
  }

  const ESC = {};

  /* =====================================================================
     LOGO: caja -> vértices -> curvas -> relleno -> logotipo (-> espacios)
     ===================================================================== */
  ESC.logo = function (e) {
    const R = "#" + e.id + " ";
    const k = e.k;
    const camG = $(R + ".lg-cam");
    const svg = $(R + ".lg-svg");
    const strokeEls = $$(R + ".lg-bs");
    const fillEls = $$(R + ".lg-bf");
    const anchorEls = $$(R + ".lg-an");
    const handleEls = $$(R + ".lg-hd");
    const readout = $(R + ".hud-br");
    const PIEL = e.piel || {};          // la personalidad cambia curvas de movimiento y entradas, no la geometría
    const A_PX = PIEL.ancla || 9;
    // la cámara guarda el zoom como su inverso (iz = 1 / escala): así, al alejarse y desplazarse a la vez,
    // lo que estaba en cuadro no se sale por un lado a mitad del movimiento
    const st = { fx: e.cam[0].a[0], fy: e.cam[0].a[1], iz: 1 / e.cam[0].a[2], hk: 0 };
    const LINEA = e.modo === "linea";  // la forma no se transforma: una línea la dibuja ya terminada
    const p1 = e.pz.map(() => (LINEA ? 1 : 0));
    const p2 = e.pz.map(() => (LINEA || !e.curvas ? 1 : 0));
    const pops = anchorEls.map(() => 0);
    const f2 = (p) => p[0].toFixed(3) + "," + p[1].toFixed(3);

    function draw() {
      const s = 1 / st.iz;
      const inv = st.iz;
      camG.setAttribute("transform", "translate(" + (CX - st.fx * s).toFixed(3) + " " + (CY - st.fy * s).toFixed(3) + ") scale(" + s.toFixed(5) + ")");
      svg.style.setProperty("--inv", inv.toFixed(6));
      let ai = 0;
      let hi = 0;
      e.pz.forEach((pz, b) => {
        const a1 = 1 - p1[b];
        const a2 = 1 - p2[b];
        const pos = (P) => [P[0] + a2 * P[2] + a1 * P[4], P[1] + a2 * P[3] + a1 * P[5]];
        let d = "";
        pz.subs.forEach((segs) => {
          let prev = pos(segs[segs.length - 1].p[segs[segs.length - 1].p.length - 1]);
          d += "M" + f2(prev);
          segs.forEach((seg) => {
            const P = seg.p.map(pos);
            const end = P[P.length - 1];
            if (seg.c === "L") d += "L" + f2(P[0]);
            else d += "C" + f2(P[0]) + " " + f2(P[1]) + " " + f2(P[2]);
            const el = anchorEls[ai];
            const side = A_PX * inv * pops[ai];
            el.setAttribute("x", (end[0] - side / 2).toFixed(3));
            el.setAttribute("y", (end[1] - side / 2).toFixed(3));
            el.setAttribute("width", side.toFixed(3));
            el.setAttribute("height", side.toFixed(3));
            ai++;
            if (seg.c === "C") {
              [[prev, P[0]], [end, P[1]]].forEach((pair) => {
                const g = handleEls[hi++];
                const a = pair[0];
                const c = pair[1];
                const len = Math.hypot(a[0] - c[0], a[1] - c[1]);
                const ln = g.firstChild;
                const dot = g.lastChild;
                ln.setAttribute("x1", a[0].toFixed(3)); ln.setAttribute("y1", a[1].toFixed(3));
                ln.setAttribute("x2", c[0].toFixed(3)); ln.setAttribute("y2", c[1].toFixed(3));
                dot.setAttribute("cx", c[0].toFixed(3)); dot.setAttribute("cy", c[1].toFixed(3));
                dot.setAttribute("r", (3.4 * inv).toFixed(3));
                g.style.opacity = (st.hk * Math.min(1, (len * s) / 14)).toFixed(3);
              });
            }
            prev = end;
          });
          d += "Z";
        });
        strokeEls[b].setAttribute("d", d);
        fillEls[b].setAttribute("d", d);
      });
      readout.textContent = "X " + st.fx.toFixed(1).padStart(5, "0") + "  Y " + st.fy.toFixed(1).padStart(5, "0") + "  ×" + s.toFixed(2);
    }
    const cam = vigia(st, draw);
    const P1 = e.pz.map((_, b) => { const o = {}; Object.defineProperty(o, "v", { get: () => p1[b], set: (v) => { p1[b] = v; draw(); } }); return o; });
    const P2 = e.pz.map((_, b) => { const o = {}; Object.defineProperty(o, "v", { get: () => p2[b], set: (v) => { p2[b] = v; draw(); } }); return o; });
    const POP = anchorEls.map((_, i) => { const o = {}; Object.defineProperty(o, "v", { get: () => pops[i], set: (v) => { pops[i] = v; draw(); } }); return o; });
    draw();

    // fondo, HUD y pasos
    // el primer cuadro ya muestra la mesa de trabajo (también es la miniatura del video)
    tl.fromTo(R + ".gridbg", { opacity: 0.55 }, { opacity: 1, duration: 1.2, ease: "sine.out" }, e.t0);
    tl.fromTo(R + ".hud-fix", { opacity: 0.6 }, { opacity: 1, duration: 0.8 }, e.t0);
    e.pasos.forEach((p, i) => {
      tl.fromTo("#" + e.id + "-s" + i, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, p[0]);
      tl.to("#" + e.id + "-s" + i, { opacity: 0, duration: 0.3 }, p[1]);
    });
    // cámara
    e.cam.forEach((c) => {
      tl.fromTo(cam, { fx: c.a[0], fy: c.a[1], iz: 1 / c.a[2] }, { fx: c.b[0], fy: c.b[1], iz: 1 / c.b[2], duration: c.d, ease: c.e }, c.t);
    });

    const llegaL = (f) => (f < 0.5 ? Math.sqrt(f / 2) : 1 - Math.sqrt((1 - f) / 2));
    if (LINEA) {
      // retícula de construcción: cada línea se tiende desde la altura del isotipo, las más cercanas primero.
      // El primer cuadro ya la insinúa (también es la miniatura del video).
      const tiende = (el, at, dur, f0) => {
        const a = ["x1", "y1", "x2", "y2"].map((n) => parseFloat(el.getAttribute(n)));
        const vert = el.classList.contains("v");
        const horiz = el.classList.contains("h");
        const mx = horiz ? e.ci[0] : (a[0] + a[2]) / 2;
        const my = vert ? e.ci[1] : (a[1] + a[3]) / 2;
        const v = { p: f0 };
        const pinta = () => {
          const p = v.p;
          el.setAttribute("x1", (mx + (a[0] - mx) * p).toFixed(2));
          el.setAttribute("y1", (my + (a[1] - my) * p).toFixed(2));
          el.setAttribute("x2", (mx + (a[2] - mx) * p).toFixed(2));
          el.setAttribute("y2", (my + (a[3] - my) * p).toFixed(2));
        };
        const o = vigia(v, pinta);
        pinta();
        tl.fromTo(o, { p: f0 }, { p: 1, duration: dur, ease: SOFT }, at);
        return vert ? Math.abs(a[0] - e.ci[0]) : Math.abs(a[1] - e.ci[1]);
      };
      const lejos = (el) => (el.classList.contains("v") ? Math.abs(parseFloat(el.getAttribute("x1")) - e.ci[0]) : Math.abs(parseFloat(el.getAttribute("y1")) - e.ci[1])) / (e.modulo || 1);
      $$(R + ".lg-gr").forEach((el) => tiende(el, e.t0 + Math.min(0.3, lejos(el) * 0.018), 1.0, 0.03));
      $$(R + ".lg-gm").forEach((el, i) => {
        const at = e.t0 + 0.25 + Math.min(0.35, i * 0.03);
        tiende(el, at, 1.1, 0);
        tl.fromTo(el, { opacity: 0 }, { opacity: 0.8, duration: 0.3, ease: "sine.out" }, at);
      });
      // paso a paso: en cada grupo, una o varias plumas dibujan los contornos uno tras otro.
      // Cada pluma deja sus anclas, enseña los manejadores de la curva que está trazando y resalta el ancla recién puesta.
      const trazosL = $$(R + ".lg-ls");
      const capas = $$(R + ".lg-vec");
      const n2 = (v) => v.toFixed(2);
      // `suavizado`: en cada paso la pluma acelera al salir y frena al llegar, en vez de ir a velocidad constante.
      // La curva se aplica al paso entero (no a cada contorno), así que la pluma no se detiene entre contornos.
      const EP = e.easePluma ? gsap.parseEase(e.easePluma) : null;
      const llegaEP = (y) => {
        let a = 0;
        let b = 1;
        for (let i = 0; i < 40; i++) {
          const m = (a + b) / 2;
          if (EP(m) < y) a = m;
          else b = m;
        }
        return (a + b) / 2;
      };
      let ti = 0;
      e.grupos.forEach((g, gi) => {
        const hijos = capas[gi].children;
        let hi2 = 0;
        g.plumas.forEach((pluma) => {
          const punta = hijos[hi2 + pluma.length * 5];
          pluma.forEach((s, j) => {
            const el = trazosL[ti++];
            const vh = hijos[hi2 + j * 5];
            const vc = hijos[hi2 + j * 5 + 1];
            const va0 = hijos[hi2 + j * 5 + 2];
            const va = hijos[hi2 + j * 5 + 3];
            const vn = hijos[hi2 + j * 5 + 4];
            const len = el.getTotalLength();
            el.style.strokeDasharray = len.toFixed(3) + " " + (len + 2).toFixed(3);
            const estela = Math.min(0.7, 0.85 / Math.max(0.05, s.d));   // lo que la pluma recorrió en el último segundo, más o menos
            const v = { p: 0 };
            const pinta = () => {
              const p = Math.max(0, Math.min(1, v.p));
              const activo = p > 0.0005 && p < 0.9995;
              el.style.strokeDashoffset = ((len + 1) * (1 - p)).toFixed(3);
              if (activo) {
                const pt = el.getPointAtLength(len * p);
                punta.setAttribute("cx", pt.x.toFixed(2));
                punta.setAttribute("cy", pt.y.toFixed(2));
              }
              let dA = "";
              let dN = "";
              if (p > 0.0005) {
                s.an.forEach((a) => {
                  if (a[2] <= p) {
                    const q = "M" + n2(a[0]) + " " + n2(a[1]) + "h0.01";
                    dA += q;
                    if (activo && a[2] > p - estela * 0.45) dN += q;
                  }
                });
              }
              va0.setAttribute("d", dA);
              va.setAttribute("d", dA);
              vn.setAttribute("d", dN);
              let dH = "";
              let dC = "";
              if (activo) {
                s.hd.forEach((h) => {
                  if (h[8] <= p && h[9] > p - estela) {
                    dH += "M" + n2(h[0]) + " " + n2(h[1]) + "L" + n2(h[2]) + " " + n2(h[3]) + "M" + n2(h[4]) + " " + n2(h[5]) + "L" + n2(h[6]) + " " + n2(h[7]);
                    dC += "M" + n2(h[2]) + " " + n2(h[3]) + "h0.01M" + n2(h[6]) + " " + n2(h[7]) + "h0.01";
                  }
                });
              }
              vh.setAttribute("d", dH);
              vc.setAttribute("d", dC);
            };
            const o = vigia(v, pinta);
            pinta();
            const D = g.f - g.t;
            if (EP && D > 0.05) {
              const fa = Math.max(0, Math.min(1, (s.t - g.t) / D));
              const fb = Math.max(fa + 1e-4, Math.min(1, fa + s.d / D));
              const ta = fa <= 0.0002 ? 0 : llegaEP(fa);
              const tb = fb >= 0.9998 ? 1 : llegaEP(fb);
              tl.fromTo(o, { p: 0 }, { p: 1, duration: Math.max(0.02, D * (tb - ta)), ease: (x) => Math.max(0, Math.min(1, (EP(ta + x * (tb - ta)) - fa) / (fb - fa))) }, g.t + D * ta);
            } else tl.fromTo(o, { p: 0 }, { p: 1, duration: s.d, ease: "none" }, s.t);
          });
          tl.fromTo(punta, { opacity: 0 }, { opacity: 1, duration: 0.15, ease: "none" }, g.t);
          tl.to(punta, { opacity: 0, duration: 0.2, ease: "none" }, g.f);
          hi2 += pluma.length * 5 + 1;
        });
        // cuando la cámara se va al siguiente paso, los vectores de este se retiran y queda la línea limpia
        tl.to(capas[gi], { opacity: 0, duration: 0.7, ease: "sine.inOut" }, g.f + 0.35);
      });
      // todo se rellena
      $$(R + ".lg-lf").forEach((el, i) => {
        tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.45, ease: "power1.out" }, k.rell + i * k.letraCada);
      });
      tl.to(R + ".lg-ls", { opacity: 0, duration: 0.45, ease: "none" }, k.rell + 0.4);
      // las piezas que no se dibujan (un lema) aparecen ya sólidas, de izquierda a derecha
      $$(R + ".lg-la").forEach((el, i) => {
        const at = k.apar + i * k.aparCada;
        // solo opacidad y un saltito: escalar cada letra la descoloca (el origen de las piezas angostas se calcula mal)
        const sube = (e.modulo || 10) * 0.45;
        if (PIEL.relleno === "pop") {
          tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.2, ease: "none" }, at);
          tl.fromTo(el, { y: sube }, { y: 0, duration: 0.45, ease: "back.out(3)" }, at);
        } else tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.45, ease: "power1.out" }, at);
      });
      tl.to(R + ".lg-gr, " + R + ".lg-gm", { opacity: 0, duration: 0.6, ease: "sine.inOut" }, k.rev - 0.5);
      revelado();
      return;
    }

    // 01 trazo: se dibujan las cajas y aparecen las anclas
    strokeEls.forEach((el) => trazar(el, k.trazo, k.dTrazo, "power1.inOut"));
    tl.set(strokeEls, { strokeDasharray: "none" }, k.trazo + k.dTrazo + 0.05);
    // cada ancla aparece cuando el trazo llega a ella (inversa de la curva power1.inOut)
    const llega = (f) => (f < 0.5 ? Math.sqrt(f / 2) : 1 - Math.sqrt((1 - f) / 2));
    POP.forEach((o, i) => {
      tl.fromTo(o, { v: 0 }, { v: 1, duration: PIEL.easePop ? 0.8 : 0.45, ease: PIEL.easePop || "back.out(2)" }, k.trazo + k.dTrazo * llega(e.pf[i] || 0) * 0.98);
    });

    // 02 vértices: las anclas viajan de la caja a su sitio
    P1.forEach((o, b) => tl.fromTo(o, { v: 0 }, { v: 1, duration: k.dVert, ease: PIEL.easeVert || SLOW }, k.vert + b * k.escalon));
    tl.fromTo(R + ".lg-guide.h", { scaleX: 0 }, { scaleX: 1, duration: 1.3, ease: SOFT, stagger: 0.06 }, k.guias);
    tl.fromTo(R + ".lg-guide.v", { scaleY: 0 }, { scaleY: 1, duration: 1.3, ease: SOFT, stagger: 0.08 }, k.guias + 0.2);
    if (k.ang != null) {
      tl.fromTo(R + ".lg-ref", { opacity: 0 }, { opacity: 0.8, duration: 0.5 }, k.ang - 0.5);
      trazar($(R + ".lg-arc"), k.ang, 0.7);
      tl.fromTo(R + ".lg-dim-a", { opacity: 0 }, { opacity: 1, duration: 0.4 }, k.ang + 0.2);
      tl.to(R + ".lg-ref, " + R + ".lg-arc, " + R + ".lg-dim-a", { opacity: 0, duration: 0.5 }, k.ang + 1.7);
    }

    // 03 curvas: salen los manejadores y abren las curvas
    if (e.curvas) {
      tl.fromTo(cam, { hk: 0 }, { hk: 1, duration: 0.5 }, k.curv - 0.25);
      P2.forEach((o, b) => tl.fromTo(o, { v: 0 }, { v: 1, duration: k.dCurv, ease: PIEL.easeCurv || SLOW }, k.curv + b * k.escalon));
      tl.fromTo(cam, { hk: 1 }, { hk: 0, duration: 0.5 }, k.abre);
    }

    // 04 logotipo: la cámara se aleja, el isotipo se rellena y entran las letras
    tl.to(R + ".lg-guide.in", { opacity: 0, duration: 0.8, ease: "sine.inOut" }, k.abre + 0.1);
    if (PIEL.relleno === "pop") {
      // el isotipo se llena de golpe y rebota
      barrer($("#" + e.id + "-cpr"), e.barreOrg, k.rell, 0.4);
      tl.to(R + ".lg-anchors, " + R + ".lg-bs", { opacity: 0, duration: 0.25 }, k.rell);
      tl.fromTo(R + ".lg-isofill", { scale: 0.78 }, { scale: 1, duration: 1.1, ease: "elastic.out(1, 0.42)", transformOrigin: "50% 50%" }, k.rell + 0.05);
    } else {
      barrer($("#" + e.id + "-cpr"), e.barreOrg, k.rell, 1.2);
      tl.to(R + ".lg-anchors", { opacity: 0, duration: 0.6, ease: "sine.inOut" }, k.rell + 0.4);
      tl.to(R + ".lg-bs", { opacity: 0, duration: 0.5 }, k.rell + 0.8);
    }
    $$(R + ".lg-lt").forEach((el) => {
      const off = parseFloat(el.getAttribute("data-off"));
      const i = parseInt(el.getAttribute("data-i"), 10);
      const eje = el.getAttribute("data-eje");
      if (eje === "pop") {
        // cada pieza salta a su sitio con un giro
        tl.fromTo(el, { scale: 0, rotation: i % 2 ? 16 : -16 }, { scale: 1, rotation: 0, duration: 0.62, ease: "back.out(2.3)", transformOrigin: "50% 50%" }, k.letras + i * k.letraCada);
        return;
      }
      const enY = eje === "y";
      tl.fromTo(el, enY ? { y: off } : { x: off }, Object.assign({ duration: 1.3, ease: "expo.out" }, enY ? { y: 0 } : { x: 0 }), k.letras + i * k.letraCada);
    });

    // 05 espacios: retícula de respeto y luces que se encienden
    const fin = k.esp != null ? k.esp : k.rev;
    tl.to(R + ".lg-guide.out", { opacity: 0, duration: 0.6, ease: "sine.inOut" }, fin - 0.1);
    if (k.esp != null) {
      tl.fromTo(R + ".lg-sg.v", { scaleY: 0 }, { scaleY: 1, duration: 1.1, ease: SOFT, stagger: 0.05 }, k.esp);
      tl.fromTo(R + ".lg-sg.h", { scaleX: 0 }, { scaleX: 1, duration: 1.1, ease: SOFT, stagger: 0.07 }, k.esp + 0.2);
      tl.to(R + ".lg-fill", { fill: e.gris, duration: 0.9, ease: "sine.inOut" }, k.esp + 0.2);
      $$(R + ".lg-light").forEach((el, i) => {
        tl.to(el, { keyframes: { opacity: [0, 1, 0.2, 0.9, 0.45, 1] }, duration: 0.6, ease: "none" }, k.luces + i * 0.24);
      });
      tl.fromTo(R + ".lg-xlab", { opacity: 0 }, { opacity: 1, duration: 0.5 }, k.luces + 1.3);
      tl.to(R + ".lg-light", { opacity: 0, duration: 0.6, ease: "sine.inOut", stagger: 0.06 }, k.rev - 0.1);
      tl.to(R + ".lg-sg, " + R + ".lg-xlab", { opacity: 0, duration: 0.7, ease: "sine.inOut" }, k.rev);
      tl.to(R + ".lg-fill", { fill: e.claro, duration: 0.8, ease: "sine.inOut" }, k.rev);
    }
    revelado();

    // revelado: se limpia la mesa de trabajo y queda el logotipo
    function revelado() {
      tl.to(R + ".hud-fix, " + R + ".gridbg", { opacity: 0, duration: 0.7 }, k.rev - 0.1);
      if (!PIEL.sinBrillo) tl.fromTo(R + ".glow", { opacity: 0 }, { opacity: 1, duration: 1.6, ease: "sine.inOut" }, k.rev);
      tl.fromTo(R + ".lg-ext", { opacity: 0 }, { opacity: 1, duration: 0.5 }, k.rev + 0.6);
      if (e.bg2) {
        // el fondo cambia de color en el revelado y el logo toma la tinta que contrasta
        if ($(R + ".lg-bg2 .tb")) fichas(R + ".lg-bg2 .tb", k.rev - 0.2, false);
        else revelar($(R + ".lg-bg2"), e.geo, k.rev - 0.1, 1.0);
        tl.to(R + ".lg-fill", { fill: e.bg2.tinta, duration: 0.45, ease: "sine.inOut" }, k.rev + 0.05);
      }
    }
  };

  /* =====================================================================
     VERSIONES DEL LOGO: los marcos suben uno tras otro y cada logo aparece por partes
     ===================================================================== */
  ESC.versiones = function (e) {
    const R = "#" + e.id + " ";
    $$(R + ".vs-celda").forEach((el, i) => {
      const t = e.k.entra + i * 0.2;
      tl.fromTo(el, { opacity: 0, y: 44 }, { opacity: 1, y: 0, duration: 0.8, ease: "power3.out" }, t);
      tl.fromTo(el.querySelectorAll(".vs-p"), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.6, ease: "power2.out", stagger: 0.045 }, t + 0.25);
      tl.fromTo(el.querySelector(".vs-nom"), { opacity: 0 }, { opacity: 0.75, duration: 0.5 }, t + 0.5);
    });
  };

  /* =====================================================================
     PALETA: franjas que suben (y bajan para dejar ver lo siguiente)
     ===================================================================== */
  ESC.paleta = function (e) {
    const R = "#" + e.id + " ";
    tl.fromTo(R + ".pal", { y: 1090 }, { y: 0, duration: 1.15, ease: "power3.out", stagger: 0.13 }, e.k.sube);
    tl.fromTo(R + ".pal-role, " + R + ".pal-name, " + R + ".pal-code", { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 0.7, ease: "power2.out", stagger: 0.045 }, e.k.sube + 1.0);
    if (e.k.baja != null) tl.to(R + ".pal", { y: 1090, duration: 1.1, ease: SOFT, stagger: 0.09 }, e.k.baja);
  };

  /* =====================================================================
     DEGRADADO: los colores se funden y fluyen
     ===================================================================== */
  ESC.degradado = function (e) {
    const R = "#" + e.id + " ";
    const t = e.k.entra;
    tl.fromTo(R + ".gr-b1", { x: 520, y: 340, scale: 0.72 }, { x: 0, y: 0, scale: 1, duration: 2.5, ease: "power2.out" }, t);
    tl.fromTo(R + ".gr-b2", { x: 400, y: -220, scale: 0.68 }, { x: 0, y: 0, scale: 1, duration: 2.5, ease: "power2.out" }, t);
    tl.fromTo(R + ".gr-b3", { x: -280, y: -440, scale: 0.6 }, { x: 0, y: 0, scale: 1, duration: 2.3, ease: "power2.out" }, t + 0.15);
    const flota = Math.max(1.2, e.t1 - t - 2.4 + 0.8);
    tl.to(R + ".gr-b1", { x: -100, y: -45, duration: flota, ease: "sine.inOut" }, t + 2.4);
    tl.to(R + ".gr-b2", { x: -140, y: 55, rotation: 9, duration: flota, ease: "sine.inOut" }, t + 2.4);
    tl.to(R + ".gr-b3", { x: 120, y: 34, duration: flota, ease: "sine.inOut" }, t + 2.4);
    tl.fromTo(R + ".gr-ring", { scale: 0 }, { scale: 1, duration: 0.5, ease: "back.out(2)", stagger: 0.36 }, e.k.marcas);
    tl.fromTo(R + ".gr-lab", { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: 0.6, ease: "power2.out", stagger: 0.36 }, e.k.marcas + 0.1);
    tl.fromTo(R + ".gr-cap", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.7, ease: "power2.out" }, e.k.marcas + 1.0);
    if (e.k.llena != null) {
      tl.to(R + ".gr-mk, " + R + ".gr-cap", { opacity: 0, duration: 0.4 }, e.k.llena - 0.1);
      tl.fromTo(R + ".gr-fill", { scale: 0 }, { scale: 1, duration: 1.15, ease: SOFT }, e.k.llena);
    }
  };

  /* =====================================================================
     TIPOGRAFÍA
     ===================================================================== */
  ESC.tipografia = function (e) {
    const R = "#" + e.id + " ";
    const t = e.k.entra;
    tl.fromTo(R + ".ty-aa", { yPercent: 105 }, { yPercent: 0, duration: 1.2, ease: "power4.out" }, t + 0.1);
    tl.fromTo(R + ".ty-label, " + R + ".ty-count", { opacity: 0 }, { opacity: 1, duration: 0.6 }, t + 0.3);
    tl.fromTo(R + ".ty-name", { yPercent: 105 }, { yPercent: 0, duration: 0.9, ease: "power4.out" }, t + 0.5);
    tl.fromTo(R + ".ty-w", { yPercent: 105 }, { yPercent: 0, duration: 0.75, ease: "power3.out", stagger: 0.11 }, t + 0.9);
    tl.fromTo(R + ".ty-rule", { scaleX: 0 }, { scaleX: 1, transformOrigin: "0% 50%", duration: 0.9, ease: SOFT, stagger: 0.11 }, t + 0.95);
    tl.fromTo(R + ".ty-par", { opacity: 0, y: 18 }, { opacity: 0.92, y: 0, duration: 0.7, ease: "power2.out" }, t + 1.7);
    tl.fromTo(R + ".ty-aa-m", { x: 0 }, { x: -22, duration: Math.max(1.5, e.t1 - t), ease: "sine.inOut" }, t + 0.6);
  };

  /* =====================================================================
     VENTANAS: cada pieza del isotipo es una ventana a una foto
     ===================================================================== */
  ESC.ventanas = function (e) {
    const R = "#" + e.id + " ";
    const t = e.k.entra;
    piezas(R + ".ve-bar", e.ent, t);
    tl.fromTo(R + ".ve-ph", { x: e.deriva }, { x: -e.deriva, duration: Math.max(2, e.t1 - t + 0.6), ease: "sine.inOut" }, t);
    tl.fromTo(R + ".ve-line", { yPercent: 105 }, { yPercent: 0, duration: 0.85, ease: "power4.out", stagger: 0.1 }, t + 0.6);
    tl.fromTo(R + ".ve-cap", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.7, ease: "power2.out" }, t + 1.25);
    tl.fromTo(R + ".glow", { opacity: 0 }, { opacity: 0.75, duration: 1.4, ease: "sine.inOut" }, t + 0.15);
  };

  /* =====================================================================
     APLICACIONES: tomas de mockups
     ===================================================================== */
  function titulares(e) {
    if (e.nTit) tl.fromTo("#" + e.id + "-tit .to-t", { yPercent: 105 }, { yPercent: 0, duration: 0.8, ease: "power4.out", stagger: 0.12 }, e.t0 + 0.15);
  }
  ESC.toma_imagen = function (e) {
    tl.fromTo("#" + e.id + " .shot-img", { scale: 1.1 }, { scale: 1, duration: Math.max(1.2, e.t1 - e.t0), ease: "power2.out", transformOrigin: "50% 50%" }, e.t0);
    titulares(e);
  };
  ESC.toma_video = function (e) { titulares(e); };
  ESC.toma_partida = function (e) {
    const R = "#" + e.id + " ";
    tl.fromTo(R + ".sx-l", { x: -880 }, { x: 0, duration: 0.95, ease: "expo.out" }, e.t0);
    tl.fromTo(R + ".sx-r", { x: 880 }, { x: 0, duration: 0.95, ease: "expo.out" }, e.t0 + 0.08);
    tl.fromTo(R + ".sx-iso svg", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.6, ease: "power3.out" }, e.t0 + 0.45);
    tl.fromTo(R + ".sx-l img, " + R + ".sx-r img", { scale: 1.08 }, { scale: 1, duration: Math.max(1.4, e.t1 - e.t0), ease: "power2.out" }, e.t0);
  };
  ESC.toma_tarjetas = function (e) {
    const R = "#" + e.id + " ";
    tl.fromTo(R + ".card", { y: 420, opacity: 0 }, { y: 0, opacity: 1, duration: 1.0, ease: "power3.out", stagger: 0.1 }, e.t0 + 0.05);
    tl.fromTo(R + ".so-row", { y: 0 }, { y: -26, duration: Math.max(1.5, e.t1 - e.t0 - 0.3), ease: "sine.inOut" }, e.t0 + 0.4);
    tl.fromTo(R + ".glow", { opacity: 0 }, { opacity: 0.8, duration: 1.0 }, e.t0);
    tl.to(R + ".card", { y: -60, opacity: 0, duration: 0.4, ease: "power2.in", stagger: 0.03 }, e.t1 - 0.42);
  };

  /* =====================================================================
     FRASE
     ===================================================================== */
  ESC.frase = function (e) {
    const R = "#" + e.id + " ";
    const t = e.k.entra;
    tl.fromTo(R + ".glow", { opacity: 0 }, { opacity: 0.9, duration: 1.0 }, t);
    tl.fromTo(R + ".stripes", { opacity: 0 }, { opacity: 0.5, duration: 1.6, ease: "sine.inOut" }, t + 0.1);
    tl.fromTo(R + ".fr-main .w", { opacity: 0, y: 34, filter: "blur(14px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.7, ease: "power3.out", stagger: 0.16 }, t + 0.1);
    tl.fromTo(R + ".fr-sub", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }, t + 0.8);
    // sale justo antes del cierre: queda un respiro muy breve y entra el golpe
    tl.to(R + ".fr-main, " + R + ".fr-sub", { opacity: 0, y: -16, duration: 0.4, ease: "power2.in" }, e.t1 - 0.42);
  };

  /* =====================================================================
     CIERRE: el isotipo vuelve a entrar con el movimiento firma
     ===================================================================== */
  ESC.cierre = function (e) {
    const R = "#" + e.id + " ";
    const t = e.k.entra;
    tl.fromTo(R + ".glow", { opacity: e.franjas0 ? 0.9 : 0 }, { opacity: 0.9, duration: 1.2 }, t);
    tl.fromTo(R + ".stripes", { opacity: e.franjas0 }, { opacity: 0.85, duration: 2.4, ease: "sine.inOut" }, t);
    piezas(R + ".ci-bar", e.ent, e.k.golpe);
    barrer($("#" + e.id + "-cpr"), e.barreOrg, e.k.golpe + 0.7, 1.3);
    tl.fromTo(R + ".ci-ext", { opacity: 0 }, { opacity: 1, duration: 0.5 }, e.k.golpe + 1.8);
    tl.fromTo(R + ".ci-txt", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.7, ease: "power2.out" }, e.k.golpe + 1.6);
    tl.fromTo(R + ".ci-lock", { scale: 1 }, { scale: 1.035, duration: Math.max(2, e.t1 - t - 0.3), ease: "sine.inOut", svgOrigin: CX + " " + CY }, t + 0.2);
    if (e.k.fade != null) tl.fromTo(R + ".ci-fade", { opacity: 0 }, { opacity: 1, duration: 0.7, ease: "sine.inOut" }, e.k.fade);
  };

  // fondos de puntos: derivan despacio durante todo el video
  tl.fromTo(".dots", { backgroundPosition: "0px 0px" }, { backgroundPosition: "288px 144px", duration: DATA.dur, ease: "none" }, 0);

  /* =====================================================================
     LÁMINA: un mosaico de marca que se despliega pieza por pieza, como un tablero que se abre
     ===================================================================== */
  ESC.lamina = function (e) {
    const R = "#" + e.id + " ";
    const k = e.k;
    const reb = !!e.rebote;
    // cada celda gira sobre el borde que comparte con la vecina que llegó antes
    const DE = {
      izquierda: { rotationY: -100, rotationX: 0, transformOrigin: "0% 50%" },
      derecha: { rotationY: 100, rotationX: 0, transformOrigin: "100% 50%" },
      arriba: { rotationX: 100, rotationY: 0, transformOrigin: "50% 0%" },
      abajo: { rotationX: -100, rotationY: 0, transformOrigin: "50% 100%" },
    };
    $$(R + ".lm").forEach((el, i) => {
      const t = k.entra + i * k.cada;
      const cara = el.querySelector(".lm-cara");
      const de = DE[el.getAttribute("data-desde")];
      if (de) {
        tl.fromTo(cara, de, { rotationX: 0, rotationY: 0, transformOrigin: de.transformOrigin, duration: reb ? 0.78 : 0.85, ease: reb ? "back.out(1.5)" : "power3.out" }, t);
      } else {
        tl.fromTo(cara, { scale: 0, rotation: reb ? -8 : 0 }, { scale: 1, rotation: 0, duration: 0.7, ease: reb ? "back.out(1.6)" : "power3.out" }, t);
      }
      const ic = el.querySelector(".lm-ic");
      if (ic && reb) {
        tl.fromTo(ic, { scale: 0, rotation: -90 }, { scale: 1, rotation: 0, duration: 0.6, ease: "back.out(2.2)", transformOrigin: "50% 50%" }, t + 0.36);
        tl.fromTo(ic, { y: 0 }, { keyframes: { y: [0, -28, 0] }, duration: 0.5, ease: "sine.inOut", immediateRender: false }, k.listo + 0.2 + i * 0.12);
      } else if (ic) {
        tl.fromTo(ic, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }, t + 0.36);
      }
      el.querySelectorAll(".lm-p").forEach((p, j) => {
        if (reb) tl.fromTo(p, { scale: 0, rotation: j % 2 ? 14 : -14 }, { scale: 1, rotation: 0, duration: 0.55, ease: "back.out(2.2)", transformOrigin: "50% 50%" }, t + 0.32 + j * 0.08);
        else tl.fromTo(p, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }, t + 0.32 + j * 0.06);
      });
      const im = el.querySelector(".lm-img");
      if (im) tl.fromTo(im, { scale: 1.2 }, { scale: 1, duration: 1.8, ease: "power2.out" }, t);
    });
    tl.fromTo(R + ".lm-mesa", { scale: 1 }, { scale: 1.035, duration: Math.max(0.6, e.t1 + 0.5 - k.listo), ease: "sine.inOut" }, k.listo);
  };

  /* Personalidades: cada archivo de assets/motor/estilos/ añade una función a window.BM_ESTILOS
     que puede sustituir la animación de cualquier tipo de escena. */
  const API = { tl: tl, $: $, $$: $$, vigia: vigia, trazar: trazar, revelar: revelar, barrer: barrer, piezas: piezas, fichas: fichas,
    SLOW: SLOW, SOFT: SOFT, CX: CX, CY: CY, DATA: DATA };
  (window.BM_ESTILOS || []).forEach((fn) => fn(ESC, API));

  DATA.esc.forEach((e) => {
    entrada(e);
    if (ESC[e.tipo]) ESC[e.tipo](e);
  });

  /* Gancho opcional: el proyecto puede traer extra.js con
     window.BM_EXTRA = function (tl, DATA, util) { ... } para pasos hechos a mano. */
  if (typeof window.BM_EXTRA === "function") {
    window.BM_EXTRA(tl, DATA, { $: $, $$: $$, vigia: vigia, trazar: trazar, revelar: revelar, barrer: barrer, SLOW: SLOW, SOFT: SOFT });
  }

  window.__timelines["main"] = tl;
  tl.seek(0);
})();
