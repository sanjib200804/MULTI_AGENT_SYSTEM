import { useEffect, useRef } from "react";

const DEFAULT_CONFIG = {
  density: 0.00016, // flakes per pixel of screen area
  minSpeed: 0.3, // far flakes
  maxSpeed: 1.1, // near flakes
  wind: 0.5, // wind strength (0 = none)
  crystals: 0.4, // share of near flakes drawn as 6-arm crystals
  accumulate: true, // set false to turn the pile off
  maxPile: 60, // tallest the snow can get (px)
  pileRate: 3, // how fast the pile builds
  colWidth: 4, // pile resolution (px per column)
  slope: 1.2, // how steep the pile may be before it slides flat
};

export default function SnowfallBackground({
  className = "fixed inset-0 w-full h-full pointer-events-none z-[35]",
  density = DEFAULT_CONFIG.density,
  minSpeed = DEFAULT_CONFIG.minSpeed,
  maxSpeed = DEFAULT_CONFIG.maxSpeed,
  windStrength = DEFAULT_CONFIG.wind,
  crystals = DEFAULT_CONFIG.crystals,
  accumulate = DEFAULT_CONFIG.accumulate,
  maxPile = DEFAULT_CONFIG.maxPile,
  surfaceMaxPile = 20,
  surfaceSelector = '[data-snow-surface="input"]',
  pileRate = DEFAULT_CONFIG.pileRate,
  colWidth = DEFAULT_CONFIG.colWidth,
  slope = DEFAULT_CONFIG.slope,
}) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;

    const ctx = canvas.getContext("2d");
    if (!ctx) return undefined;

    const S = {
      density,
      minSpeed,
      maxSpeed,
      wind: windStrength,
      crystals,
      accumulate,
      maxPile,
      surfaceMaxPile,
      surfaceSelector,
      pileRate,
      colWidth,
      slope,
    };

    let w = 0;
    let h = 0;
    let dpr = 1;
    let flakes = [];
    let pile = new Float32Array(0);
    let noise = new Float32Array(0);
    let shelfPile = new Float32Array(0);
    let shelfNoise = new Float32Array(0);
    let shelfRect = null;
    let raf = 0;
    let last = 0;
    let wind = 0;
    let crystal = null;
    const sprites = new Map();

    const rand = (a, b) => Math.random() * (b - a) + a;
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

    // Pre-rendered radial-gradient flake sprites (fast + soft edges)
    function dot(r, soft) {
      const rq = Math.round(r * 2) / 2;
      const key = rq + (soft ? "s" : "h");
      let s = sprites.get(key);
      if (s) return s;

      const R = rq * 1.4;
      const size = Math.ceil(R * 2) + 2;
      const m = size / 2;
      const c = document.createElement("canvas");
      c.width = c.height = Math.ceil(size * dpr);
      const g = c.getContext("2d");
      g.scale(dpr, dpr);

      const gr = g.createRadialGradient(m, m, 0, m, m, R);
      if (soft) {
        gr.addColorStop(0, "rgba(255,255,255,.95)");
        gr.addColorStop(0.45, "rgba(255,255,255,.7)");
        gr.addColorStop(0.75, "rgba(205,220,238,.35)");
        gr.addColorStop(1, "rgba(120,145,180,0)");
      } else {
        gr.addColorStop(0, "rgba(255,255,255,1)");
        gr.addColorStop(0.68, "rgba(255,255,255,1)");
        gr.addColorStop(0.8, "rgba(150,172,205,.7)");
        gr.addColorStop(1, "rgba(120,145,180,0)");
      }

      g.fillStyle = gr;
      g.fillRect(0, 0, size, size);
      s = { c, w: size };
      sprites.set(key, s);
      return s;
    }

    function makeCrystal() {
      const L = 32;
      const size = L * 2;
      const c = document.createElement("canvas");
      c.width = c.height = Math.ceil(size * dpr);
      const g = c.getContext("2d");
      g.scale(dpr, dpr);
      g.translate(L, L);
      g.lineCap = "round";
      g.strokeStyle = "#fff";
      g.shadowColor = "rgba(90,115,155,.85)";
      g.shadowBlur = 3;
      g.lineWidth = 2;

      for (let i = 0; i < 6; i++) {
        g.save();
        g.rotate((i * Math.PI) / 3);
        g.beginPath();
        g.moveTo(0, 0);
        g.lineTo(0, -26);
        g.moveTo(0, -10);
        g.lineTo(-6, -17);
        g.moveTo(0, -10);
        g.lineTo(6, -17);
        g.moveTo(0, -18);
        g.lineTo(-4, -23);
        g.moveTo(0, -18);
        g.lineTo(4, -23);
        g.stroke();
        g.restore();
      }
      return c;
    }

    function newFlake() {
      const z = Math.pow(Math.random(), 1.5);
      const isCrystal = z > 0.8 && Math.random() < S.crystals;
      return {
        x: rand(0, w),
        y: rand(0, h),
        z,
        r: 0.9 + z * 3.4,
        speed: S.minSpeed + z * (S.maxSpeed - S.minSpeed),
        sway: rand(0, 6.283),
        swaySpeed: rand(0.006, 0.02),
        alpha: 0.55 + z * 0.45,
        crystal: isCrystal,
        soft: z > 0.88 && !isCrystal,
        rot: rand(0, 6.283),
        spin: rand(-0.012, 0.012),
      };
    }

    function resize() {
      dpr = window.devicePixelRatio || 1;
      w = window.innerWidth;
      h = window.innerHeight;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      sprites.clear();
      crystal = makeCrystal();

      const count = Math.round(w * h * S.density);
      while (flakes.length < count) flakes.push(newFlake());
      flakes.length = count;
      flakes.sort((a, b) => a.z - b.z);

      const cols = Math.ceil(w / S.colWidth) + 1;
      const next = new Float32Array(cols);
      for (let i = 0; i < cols; i++) {
        next[i] = pile.length
          ? pile[Math.min(pile.length - 1, Math.floor((i * pile.length) / cols))]
          : 0;
      }
      pile = next;

      noise = new Float32Array(cols);
      let v = 0;
      for (let i = 0; i < cols; i++) {
        v = v * 0.85 + rand(-1, 1) * 0.5;
        noise[i] = v;
      }
    }

    function updateWind(t) {
      wind =
        (Math.sin(t * 0.00025) * 0.5 +
          Math.sin(t * 0.0009 + 1.3) * 0.25 +
          Math.sin(t * 0.0031) * 0.08) *
        S.wind;
    }

    function updateSurface() {
      if (!S.accumulate || !S.surfaceSelector) {
        shelfRect = null;
        return;
      }
      const el = document.querySelector(S.surfaceSelector);
      if (!el) {
        shelfRect = null;
        shelfPile = new Float32Array(0);
        shelfNoise = new Float32Array(0);
        return;
      }

      const rect = el.getBoundingClientRect();
      if (rect.width < 20 || rect.height < 10) {
        shelfRect = null;
        return;
      }

      const inset = 14; // tuck inside rounded-[22px] corners
      const left = rect.left + inset;
      const right = rect.right - inset;
      const width = right - left;
      if (width < 20) {
        shelfRect = null;
        return;
      }

      const cols = Math.ceil(width / S.colWidth) + 1;
      if (cols !== shelfPile.length) {
        const next = new Float32Array(cols);
        for (let i = 0; i < cols; i++) {
          next[i] = shelfPile.length
            ? shelfPile[
                Math.min(
                  shelfPile.length - 1,
                  Math.floor((i * shelfPile.length) / cols)
                )
              ]
            : 0;
        }
        shelfPile = next;

        const nextNoise = new Float32Array(cols);
        let v = 0;
        for (let i = 0; i < cols; i++) {
          v = v * 0.85 + rand(-1, 1) * 0.45;
          nextNoise[i] = v;
        }
        shelfNoise = nextNoise;
      }

      shelfRect = { left, right, top: rect.top, width, cols };
    }

    function landOnArray(targetPile, localX, r, cap) {
      const c = Math.round(localX / S.colWidth);
      const spread = Math.ceil(r);
      for (let i = c - spread; i <= c + spread; i++) {
        if (i >= 0 && i < targetPile.length) {
          targetPile[i] += r * S.pileRate * 0.1 * (1 - targetPile[i] / cap);
        }
      }
    }

    function settleArray(targetPile) {
      const s = S.slope;
      for (let i = 1; i < targetPile.length - 1; i++) {
        for (const j of [i - 1, i + 1]) {
          const d = targetPile[i] - targetPile[j];
          if (d > s) {
            const m = (d - s) * 0.5;
            targetPile[i] -= m;
            targetPile[j] += m;
          }
        }
      }
    }

    const shelfEdgeTaper = (i, n) => {
      const edgeCols = 6;
      const dist = Math.min(i, n - 1 - i);
      if (dist >= edgeCols) return 1;
      const t = dist / edgeCols;
      return t * t * (3 - 2 * t);
    };

    const shelfTopY = (i) => {
      const n = shelfPile.length;
      const taper = shelfEdgeTaper(i, n);
      const height =
        (shelfPile[i] + shelfNoise[i] * Math.min(1, shelfPile[i] / 6)) * taper;
      return shelfRect.top + 1 - height;
    };

    function drawShelfPile() {
      if (!shelfRect || shelfPile.length < 3) return;

      const cw = S.colWidth;
      const n = shelfPile.length;
      const startX = shelfRect.left;
      const baseY = shelfRect.top + 1;

      const drawCrest = () => {
        ctx.beginPath();
        ctx.moveTo(startX, shelfTopY(0));
        for (let i = 1; i < n - 1; i++) {
          const x = startX + i * cw;
          const y = shelfTopY(i);
          const nx = startX + (i + 1) * cw;
          const ny = shelfTopY(i + 1);
          ctx.quadraticCurveTo(x, y, (x + nx) / 2, (y + ny) / 2);
        }
        ctx.lineTo(startX + (n - 1) * cw, shelfTopY(n - 1));
      };

      const grad = ctx.createLinearGradient(
        0,
        baseY - S.surfaceMaxPile,
        0,
        baseY
      );
      grad.addColorStop(0, "#ffffff");
      grad.addColorStop(0.45, "#edf3fa");
      grad.addColorStop(1, "#c9d7ea");

      drawCrest();
      ctx.lineTo(shelfRect.right, baseY);
      ctx.lineTo(startX, baseY);
      ctx.closePath();
      ctx.fillStyle = grad;
      ctx.fill();

      ctx.save();
      ctx.translate(0, 1.5);
      drawCrest();
      ctx.strokeStyle = "rgba(150,175,205,.35)";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.restore();

      drawCrest();
      ctx.strokeStyle = "rgba(110,135,170,.65)";
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    function land(x, r) {
      landOnArray(pile, x, r, S.maxPile);
    }

    function settle() {
      settleArray(pile);
    }

    const topY = (i) => h - (pile[i] + noise[i] * Math.min(1, pile[i] / 8));

    function crest() {
      const cw = S.colWidth;
      const n = pile.length;
      ctx.beginPath();
      ctx.moveTo(0, topY(0));
      for (let i = 1; i < n - 1; i++) {
        const x = i * cw;
        const y = topY(i);
        const nx = (i + 1) * cw;
        const ny = topY(i + 1);
        ctx.quadraticCurveTo(x, y, (x + nx) / 2, (y + ny) / 2);
      }
      ctx.lineTo((n - 1) * cw, topY(n - 1));
    }

    function drawPile() {
      const grad = ctx.createLinearGradient(0, h - S.maxPile, 0, h);
      grad.addColorStop(0, "#ffffff");
      grad.addColorStop(0.4, "#e8eff8");
      grad.addColorStop(1, "#c3d3e8");

      crest();
      ctx.lineTo(w + S.colWidth, h);
      ctx.lineTo(0, h);
      ctx.closePath();
      ctx.fillStyle = grad;
      ctx.fill();

      ctx.save();
      ctx.translate(0, 2.5);
      crest();
      ctx.strokeStyle = "rgba(150,175,205,.35)";
      ctx.lineWidth = 3;
      ctx.stroke();
      ctx.restore();

      crest();
      ctx.strokeStyle = "rgba(110,135,170,.7)";
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    function tick(t) {
      const dt = last ? Math.min(3, (t - last) / 16.667) : 1;
      last = t;
      updateWind(t);
      ctx.clearRect(0, 0, w, h);

      if (S.accumulate) {
        updateSurface();
        settle();
        drawPile();
        if (shelfRect) {
          settleArray(shelfPile);
          drawShelfPile();
        }
      }

      for (const f of flakes) {
        const prevY = f.y;
        f.sway += f.swaySpeed * dt;
        f.rot += f.spin * dt;
        f.y += f.speed * dt;
        f.x +=
          (wind * (0.35 + f.z * 0.9) + Math.sin(f.sway) * (0.18 + f.z * 0.25)) *
          dt;

        if (f.x > w + 20) f.x = -20;
        else if (f.x < -20) f.x = w + 20;

        // Check collision with the top of the input field surface
        if (
          S.accumulate &&
          shelfRect &&
          f.x >= shelfRect.left &&
          f.x <= shelfRect.right
        ) {
          const localX = f.x - shelfRect.left;
          const si = Math.max(
            0,
            Math.min(shelfPile.length - 1, Math.round(localX / S.colWidth))
          );
          const surfaceY = shelfTopY(si);
          if (prevY <= surfaceY + 4 && f.y + f.r * 0.5 >= surfaceY) {
            landOnArray(shelfPile, localX, f.r, S.surfaceMaxPile);
            f.x = rand(0, w);
            f.y = -f.r * 4;
            f.sway = rand(0, 6.283);
            continue;
          }
        }

        let ground = h;
        if (S.accumulate) {
          const ci = Math.max(
            0,
            Math.min(pile.length - 1, Math.round(f.x / S.colWidth))
          );
          ground = h - pile[ci];
        }

        if (f.y + f.r * 0.5 >= ground) {
          if (S.accumulate) land(f.x, f.r);
          f.x = rand(0, w);
          f.y = -f.r * 4;
          f.sway = rand(0, 6.283);
          continue;
        }

        ctx.globalAlpha = f.alpha;
        if (f.crystal && crystal) {
          const s = f.r * 5.5;
          ctx.save();
          ctx.translate(f.x, f.y);
          ctx.rotate(f.rot);
          ctx.drawImage(crystal, -s / 2, -s / 2, s, s);
          ctx.restore();
        } else {
          const sp = dot(f.r * (f.soft ? 1.25 : 1), f.soft);
          ctx.drawImage(sp.c, f.x - sp.w / 2, f.y - sp.w / 2, sp.w, sp.w);
        }
      }

      ctx.globalAlpha = 1;
      raf = requestAnimationFrame(tick);
    }

    const handleVisibilityChange = () => {
      cancelAnimationFrame(raf);
      last = 0;
      if (!document.hidden && !reduceMotion.matches) {
        raf = requestAnimationFrame(tick);
      }
    };

    window.addEventListener("resize", resize);
    document.addEventListener("visibilitychange", handleVisibilityChange);
    resize();
    if (!reduceMotion.matches) raf = requestAnimationFrame(tick);

    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", resize);
      document.removeEventListener("visibilitychange", handleVisibilityChange);
      sprites.clear();
    };
  }, [
    density,
    minSpeed,
    maxSpeed,
    windStrength,
    crystals,
    accumulate,
    maxPile,
    surfaceMaxPile,
    surfaceSelector,
    pileRate,
    colWidth,
    slope,
  ]);

  return <canvas ref={canvasRef} className={className} aria-hidden="true" />;
}
