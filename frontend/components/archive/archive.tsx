"use client";

import { type RefObject, useEffect, useImperativeHandle, useRef } from "react";
import {
  between, type Camera, cut, cutAt, drawer, type Finds, foundRow, type Layout, map, PAGES, type Pose, proof,
  questionOnMap, ranked, type Region, rowOf, STRIPS, TALL, tiles, TILES,
} from "@/lib/archive/layout";
import { type Box, pageAsset } from "@/lib/archive/marks";
import { shortName } from "@/lib/evidence";

export type Verdict = "right" | "wrong" | "open";
export type ArchiveProps = {
  /** Scene number, may be between two scenes: 0 drawer, 1 cut, 2 map, 3 found, 4 proof, 5 tiles */
  scene: RefObject<number>;
  region: (width: number, height: number) => Region;
  /** What the drawer shows now, and what the later scenes show */
  live: Finds;
  full?: Finds & { scores: number[]; questionId?: string };
  marks?: Record<string, Box[]>; // by page number in PAGES
  verdicts?: Verdict[];
  /** 0 by day, 1 by night: the ground behind the pages at a scene */
  night?: (scene: number) => number;
  hidden?: boolean; // pieces fade out, because the page takes over
  handle?: RefObject<ArchiveHandle | null>;
  className?: string;
};
export type ArchiveHandle = { place: (stripId: string) => DOMRect | null };

const PICTURE = { w: 200, h: 283, columns: 10 }; // the same as in scripts/pages.py
const NOTHING: Finds = { found: [], used: [] };
const KEYS = ["x", "y", "z", "tilt", "roll", "width", "crop", "alpha", "mark", "square"] as const;

let sheet: HTMLImageElement | undefined;
const large = new Map<number, HTMLImageElement>();
function picture(src: string, ready: () => void): HTMLImageElement {
  const image = new Image();
  image.decoding = "async";
  image.src = src;
  void image.decode().then(ready, () => {});
  return image;
}

type Corner = { ox: number; oy: number; ux: number; uy: number; vx: number; vy: number };
/** An A4 page seen from far away is always a parallelogram, so a canvas can draw it exactly. */
function flatten(p: Pose, camera: Camera, w: number, h: number): Corner {
  const [cy, sy, cp, sp] = [Math.cos(camera.yaw), Math.sin(camera.yaw), Math.cos(camera.pitch), Math.sin(camera.pitch)];
  const see = (x: number, y: number, z: number): [number, number] => [x * cy + z * sy, y * cp - (z * cy - x * sy) * sp];
  const [cr, sr, ct, st] = [Math.cos(p.roll), Math.sin(p.roll), Math.cos(p.tilt), Math.sin(p.tilt)];
  const [ux, uy] = see(cr * w, sr * ct * w, sr * st * w);
  const [vx, vy] = see(-sr * h, cr * ct * h, cr * st * h);
  return { ux, uy, vx, vy, ox: -(ux + vx) / 2, oy: -(uy + vy) / 2 };
}

export function Archive(props: ArchiveProps) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const latest = useRef(props);
  const wake = useRef(() => {});
  const locate = useRef<(id: string) => DOMRect | null>(() => null);
  useImperativeHandle(props.handle, () => ({ place: (id) => locate.current(id) }), []);
  useEffect(() => {
    latest.current = props;
    wake.current();
  });

  useEffect(() => {
    const element = canvas.current;
    const g = element?.getContext("2d");
    if (!element || !g) return;
    const still = matchMedia("(prefers-reduced-motion: reduce)");
    const mouse = matchMedia("(hover: hover)").matches;
    // A canvas cannot use CSS variables itself, so it reads the tokens once
    const token = (name: string) => getComputedStyle(element).getPropertyValue(`--color-${name}`).trim();
    const [INK, MARK, PAPER, OK, BAD, OPEN] = ["ink", "mark", "paper", "ok", "bad", "desk-deep"].map(token) as [string, string, string, string, string, string];
    const now: Pose[] = [];
    const camera: Camera = { yaw: 0, pitch: 0 };
    const pointer = { x: 0, y: 0, inside: false, dx: 0, dy: 0 };
    let [width, height, frame, last, scene, visible, touched] = [0, 0, 0, 0, latest.current.scene.current, true, -1];
    let hovered = -1;
    let blade = 0; // 0 before the cut, 1 when every page is cut. Moves with time, not with the scroll
    const bladeAt = (r: Region) => r.y - r.h / 2 + r.h * (blade * 1.12 - 0.08);
    let layouts: { key: string; list: (() => Layout)[]; made: (Layout | undefined)[] } = { key: "", list: [], made: [] };
    const born = performance.now();

    /** The scenes change only with the size and the run, so they are kept until then. */
    const layoutAt = (index: number): Layout => {
      const { live, full = { ...NOTHING, scores: [] }, region } = latest.current;
      const key = JSON.stringify([width, height, live, full]);
      if (layouts.key !== key) {
        const r = region(width, height);
        layouts = {
          key,
          list: [() => drawer(r, live), () => cut(r), () => map(r, full), () => ranked(r, full), () => proof(r, full), () => tiles(r), () => cut(r, true)],
          made: [],
        };
      }
      return (layouts.made[index] ??= layouts.list[index]!());
    };

    const request = () => {
      if (!frame && visible) frame = requestAnimationFrame(draw);
    };
    wake.current = request;

    const drawPiece = (i: number, p: Pose, r: Region) => {
      const s = STRIPS[i]!;
      const { marks, verdicts } = latest.current;
      const part = (s.bottom - s.top) * p.crop;
      const h = part * p.width * TALL * (1 - p.square) + p.width * p.square;
      const c = flatten(p, camera, p.width, h);
      const [cy, sy, cp, sp] = [Math.cos(camera.yaw), Math.sin(camera.yaw), Math.cos(camera.pitch), Math.sin(camera.pitch)];
      // The scene turns around its own middle
      const [wx, wz] = [p.x - r.x, p.z];
      const x = r.x + wx * cy + wz * sy;
      const y = r.y + (p.y - r.y) * cp - (wz * cy - wx * sy) * sp;
      g.setTransform(c.ux * ratio, c.uy * ratio, c.vx * ratio, c.vy * ratio, (x + c.ox) * ratio, (y + c.oy) * ratio);
      g.globalAlpha = p.alpha;

      const big = p.width > 210 ? large.get(s.page) : undefined;
      if (p.square > 0.98) {
        g.fillStyle = PAPER;
        g.fillRect(0, 0, 1, 1);
      } else if (big?.complete && big.naturalWidth) {
        g.drawImage(big, 0, s.top * big.naturalHeight, big.naturalWidth, part * big.naturalHeight, 0, 0, 1, 1);
      } else if (sheet?.complete && sheet.naturalWidth) {
        const [sx, sy0] = [(s.page % PICTURE.columns) * PICTURE.w, Math.floor(s.page / PICTURE.columns) * PICTURE.h];
        g.drawImage(sheet, sx, sy0 + s.top * PICTURE.h, PICTURE.w, part * PICTURE.h, 0, 0, 1, 1);
      } else {
        g.fillStyle = PAPER;
        g.fillRect(0, 0, 1, 1);
      }
      if (p.square > 0) {
        const verdict = verdicts?.[i] ?? "open";
        g.globalAlpha = p.alpha * p.square;
        g.fillStyle = { right: PAPER, wrong: BAD, open: OPEN }[verdict];
        g.fillRect(0, 0, 1, 1);
        g.globalAlpha = p.alpha;
      }
      // The marker is pulled over the real lines of text
      const boxes = p.mark > 0.02 && p.square < 0.5 && p.width > 210 ? marks?.[s.page] : undefined;
      if (boxes) {
        g.globalCompositeOperation = "multiply";
        g.fillStyle = MARK;
        g.beginPath(); // one shape, so two marks that touch do not get darker
        boxes.forEach((b, n) => {
          const [top, bottom] = [(b.y - s.top) / part, (b.y + b.h - s.top) / part];
          if (bottom < 0 || top > 1) return;
          const pulled = Math.min(1, Math.max(0, p.mark * (1 + boxes.length * 0.5) - n * 0.5));
          g.rect(b.x - 0.008, top - 0.003 / part, (b.w + 0.016) * pulled, bottom - top + 0.006 / part);
        });
        g.fill();
        g.globalCompositeOperation = "source-over";
      } else if (p.mark > 0.02 && p.square < 0.5) {
        g.globalCompositeOperation = "multiply";
        g.globalAlpha = p.alpha * p.mark * 0.7;
        g.fillStyle = MARK;
        g.fillRect(0, 0, 1, 1);
        g.globalCompositeOperation = "source-over";
      }

      // Edges, in pixels and not stretched with the page
      g.setTransform(ratio, 0, 0, ratio, (x + c.ox) * ratio, (y + c.oy) * ratio);
      g.globalAlpha = p.alpha * 0.34;
      g.strokeStyle = INK;
      g.lineWidth = 0.8;
      g.beginPath();
      if (s.nth === 0 || p.crop < 1 || p.roll !== 0) { g.moveTo(0, 0); g.lineTo(c.ux, c.uy); }
      g.moveTo(c.ux, c.uy);
      g.lineTo(c.ux + c.vx, c.uy + c.vy);
      if (s.nth === s.of - 1 || p.crop < 1 || p.roll !== 0) g.lineTo(c.vx, c.vy);
      else g.moveTo(c.vx, c.vy);
      g.lineTo(0, 0);
      g.stroke();
      if (p.square > 0.9 && i < TILES && verdicts?.[i] === "right") {
        g.globalAlpha = p.alpha;
        g.strokeStyle = OK;
        g.lineWidth = Math.max(2, p.width * 0.055);
        g.lineCap = g.lineJoin = "round";
        g.beginPath();
        g.moveTo(p.width * 0.32, p.width * 0.52);
        g.lineTo(p.width * 0.45, p.width * 0.65);
        g.lineTo(p.width * 0.69, p.width * 0.37);
        g.stroke();
      }
      return { x: x + c.ox, y: y + c.oy, c };
    };

    let ratio = 1;
    let shade = 0; // how dark the page is, in percent
    let late = 0; // frames in a row that took too long
    let coarse = !mouse; // a slow device draws fewer pixels while things move, and a sharp picture at rest
    const resize = () => {
      ratio = coarse ? 1 : Math.min(2, devicePixelRatio || 1);
      element.width = Math.round(width * ratio);
      element.height = Math.round(height * ratio);
    };
    let drawn: { i: number; x: number; y: number; c: Corner }[] = [];
    const inside = (d: (typeof drawn)[number], x: number, y: number) => {
      const [px, py] = [x - d.x, y - d.y];
      const area = d.c.ux * d.c.vy - d.c.uy * d.c.vx;
      const a = (px * d.c.vy - py * d.c.vx) / area;
      const b = (d.c.ux * py - d.c.uy * px) / area;
      return a >= 0 && a <= 1 && b >= 0 && b <= 1;
    };

    function draw(time: number) {
      frame = 0;
      if (!g || !width) return;
      const calm = still.matches;
      const gap = time - (last || time);
      const step = Math.min(0.05, gap / 1000);
      late = gap > 30 && gap < 500 ? late + 1 : 0;
      if (late === 4 && !coarse) {
        coarse = true;
        resize();
      }
      last = time;
      const { full, hidden } = latest.current;
      const wanted = latest.current.scene.current;
      scene = calm ? Math.round(wanted) : scene + (wanted - scene) * (1 - Math.exp(-step * 9));
      if (Math.abs(wanted - scene) < 0.0005) scene = wanted;
      const from = Math.min(4, Math.max(0, Math.floor(scene)));
      const r = latest.current.region(width, height);
      if (calm || scene > 1.25) blade = 1;
      else if (scene < 0.6) blade = 0;
      else if (scene > 0.97) blade = Math.min(1, blade + step / 1.7);
      const cutting = blade > 0 && blade < 1;
      const at = (index: number) => (index === 1 && blade < 1 ? cutAt(layoutAt(6), layoutAt(1), bladeAt(r)) : layoutAt(index));
      const target = between(at(from), at(from + 1), scene - from);
      const { night } = latest.current;
      const dark = night ? Math.round(night(scene) * 100) : shade;
      if (dark !== shade) document.documentElement.style.setProperty("--night", `${(shade = dark)}%`);
      const inDrawer = Math.max(0, 1 - scene * 3);

      pointer.dx += ((pointer.inside && !calm ? pointer.x / width - 0.5 : 0) - pointer.dx) * (1 - Math.exp(-step * 5));
      pointer.dy += ((pointer.inside && !calm ? pointer.y / height - 0.5 : 0) - pointer.dy) * (1 - Math.exp(-step * 5));
      const aim = { yaw: target.camera.yaw + pointer.dx * 0.16, pitch: target.camera.pitch - pointer.dy * 0.1 };
      const follow = calm || !now.length ? 1 : 1 - Math.exp(-step * 10);
      camera.yaw += (aim.yaw - camera.yaw) * follow;
      camera.pitch += (aim.pitch - camera.pitch) * follow;

      let moving = Math.abs(aim.yaw - camera.yaw) + Math.abs(aim.pitch - camera.pitch) > 0.0004 || scene !== wanted || cutting;
      const entering = !calm && time - born < 1900;
      target.poses.forEach((goal, i) => {
        const s = STRIPS[i]!;
        let y = goal.y;
        let tilt = goal.tilt;
        if (hovered >= 0 && inDrawer > 0 && rowOf(s.page) === rowOf(hovered)) {
          // Pages near the finger rise, like cards in a drawer
          const near = Math.exp(-(((s.page - hovered) / 1.6) ** 2)) * inDrawer;
          y -= near * goal.width * 0.42;
          tilt += Math.sign(s.page - hovered) * near * 0.12;
        }
        let alpha = goal.alpha * (hidden ? 0 : 1);
        if (entering) {
          // The drawer fills from front to back
          const t = Math.min(1, Math.max(0, (time - born - s.page * 11) / 700));
          const settle = (1 - t) ** 3;
          y -= settle * height * 0.5;
          alpha *= Math.min(1, t * 3);
        }
        const current = (now[i] ??= { ...goal, y, alpha });
        const speed = calm || entering ? 1 : 1 - Math.exp(-step * (8 + ((i * 13) % 7)));
        for (const key of KEYS) {
          const end = key === "y" ? y : key === "tilt" ? tilt : key === "alpha" ? alpha : goal[key];
          const slow = key === "mark" ? speed * 0.45 : speed;
          const rest = end - current[key];
          const tiny = key === "x" || key === "y" || key === "z" || key === "width" ? 0.08 : 0.002;
          current[key] = Math.abs(rest) < tiny ? end : current[key] + rest * (calm ? 1 : slow);
          if (current[key] !== end) moving = true;
        }
      });

      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, element!.width, element!.height);
      const cosine = Math.cos(camera.yaw);
      const sine = Math.sin(camera.yaw);
      const order = now
        .map((p, i) => ({ i, p, depth: p.z * cosine - (p.x - r.x) * sine }))
        .filter(({ p }) => p.alpha > 0.01)
        .sort((a, b) => b.depth - a.depth || a.i - b.i);
      drawn = order.map(({ i, p }) => ({ i, ...drawPiece(i, p, r) }));

      if (pointer.inside && mouse && time - touched > 40) {
        touched = time;
        const top = inDrawer > 0.3 && !hidden ? drawn.findLast((d) => inside(d, pointer.x, pointer.y)) : undefined;
        // A page that rises may leave the finger, so the last one stays until another is touched
        const next = top ? STRIPS[top.i]!.page : pointer.y < height ? -1 : hovered;
        if (next !== hovered) {
          hovered = next;
          moving = true;
        }
      }
      if (!pointer.inside && hovered >= 0) {
        hovered = -1;
        moving = true;
      }
      g.setTransform(ratio, 0, 0, ratio, 0, 0);
      labels(r, inDrawer, full);
      if (moving || entering) request();
      else {
        last = late = 0;
        if (coarse) {
          coarse = false;
          resize();
          request();
        }
      }
    }

    function labels(r: Region, inDrawer: number, full: ArchiveProps["full"]) {
      if (!g) return;
      const font = getComputedStyle(element!).fontFamily;
      g.textBaseline = "middle";
      if (hovered >= 0 && inDrawer > 0.3) {
        const file = PAGES[hovered]!;
        const top = drawn.find((d) => STRIPS[d.i]!.page === hovered);
        if (top) {
          const text = `${shortName(file.file)}, page ${file.page}`;
          g.font = `600 14px ${font}`;
          const w = g.measureText(text).width + 24;
          const x = Math.min(width - w - 8, Math.max(8, top.x + top.c.ux / 2 - w / 2));
          const y = Math.max(8, top.y - 46);
          g.globalAlpha = inDrawer;
          g.fillStyle = INK;
          g.beginPath();
          g.roundRect(x, y, w, 32, 10);
          g.fill();
          g.fillStyle = PAPER;
          g.fillText(text, x + 12, y + 17);
        }
      }
      if (blade > 0 && blade < 1) {
        const y = bladeAt(r);
        const [left, right] = [r.x - r.w / 2 - 14, r.x + r.w / 2 + 14];
        g.globalAlpha = 1;
        g.lineCap = "round";
        for (const [color, thick] of [[INK, 5.5], [MARK, 3]] as const) {
          g.strokeStyle = color;
          g.lineWidth = thick;
          g.beginPath();
          g.moveTo(left, y);
          g.lineTo(right, y);
          g.stroke();
        }
        g.lineWidth = 2;
        g.strokeStyle = INK;
        g.fillStyle = MARK;
        for (const x of [left, right]) {
          g.beginPath();
          g.arc(x, y, 6, 0, 7);
          g.fill();
          g.stroke();
        }
      }
      // The question lands on the map, and its rings reach the five passages
      const at = full?.questionId ? questionOnMap(r, full.questionId) : null;
      const onMap = Math.max(0, 1 - Math.abs(scene - 2.05) * 2.4);
      if (at && onMap > 0) {
        g.globalAlpha = onMap;
        g.strokeStyle = MARK;
        g.lineWidth = 2.5;
        for (const id of full!.found) {
          const i = STRIPS.findIndex((s) => s.id === id);
          const p = now[i];
          if (!p) continue;
          g.beginPath();
          g.moveTo(at.x, at.y);
          const reach = Math.min(1, onMap * 1.6);
          g.lineTo(at.x + (p.x - at.x) * reach, at.y + (p.y - at.y) * reach);
          g.stroke();
        }
        g.fillStyle = MARK;
        g.strokeStyle = INK;
        g.beginPath();
        g.arc(at.x, at.y, 11 * onMap, 0, 7);
        g.fill();
        g.stroke();
      }
      const inList = Math.max(0, 1 - Math.abs(scene - 3) * 3);
      if (full && inList > 0) {
        g.globalAlpha = inList;
        g.fillStyle = (latest.current.night?.(scene) ?? 0) > 0.5 ? PAPER : INK;
        full.scores.forEach((score, rank) => {
          const { x, y } = foundRow(r, rank);
          const left = x - Math.min(r.w * 0.68, 440) / 2 - 16;
          g.textAlign = "right";
          g.font = `650 26px ${font}`;
          g.fillText(String(rank + 1), left, y - 10);
          g.font = `500 13px ${font}`;
          g.fillText(score.toFixed(2), left, y + 13);
          g.textAlign = "left";
        });
      }
      g.globalAlpha = 1;
    }

    locate.current = (id) => {
      const d = drawn.find((piece) => STRIPS[piece.i]!.id === id);
      if (!d) return null;
      const box = element.getBoundingClientRect();
      return new DOMRect(box.left + d.x, box.top + Math.min(d.y, d.y + d.c.uy), d.c.ux + d.c.vx, now[d.i]!.width * TALL);
    };

    const size = new ResizeObserver(([entry]) => {
      ({ width, height } = entry!.contentRect);
      resize();
      request();
    });
    size.observe(element);
    const seen = new IntersectionObserver(([entry]) => {
      visible = entry!.isIntersecting;
      last = 0;
      request();
    });
    seen.observe(element);
    sheet ??= picture("/pages/all.webp", () => wake.current());
    if (!sheet.complete) void sheet.decode().then(request, () => {});

    // The canvas lies behind the text, so the pointer is followed on the whole window
    const move = (event: PointerEvent) => {
      if (event.pointerType === "touch") return;
      const box = element.getBoundingClientRect();
      [pointer.x, pointer.y] = [event.clientX - box.left, event.clientY - box.top];
      const free = !(event.target as Element).closest?.("a, button, textarea, .card");
      pointer.inside = free && pointer.x >= 0 && pointer.y >= 0 && pointer.x <= width && pointer.y <= height;
      request();
    };
    window.addEventListener("pointermove", move, { passive: true });
    window.addEventListener("scroll", request, { passive: true });
    return () => {
      cancelAnimationFrame(frame);
      frame = 0;
      wake.current = () => {};
      size.disconnect();
      seen.disconnect();
      window.removeEventListener("pointermove", move);
      window.removeEventListener("scroll", request);
      document.documentElement.style.removeProperty("--night");
    };
  }, []);

  // Pages that will be read large get a sharper picture
  const wanted = (props.full?.found ?? props.live.used).join();
  useEffect(() => {
    for (const id of wanted.split(",")) {
      const strip = STRIPS.find((s) => s.id === id);
      if (!strip || large.has(strip.page)) continue;
      const { file, page } = PAGES[strip.page]!;
      large.set(strip.page, picture(pageAsset(file, page, "webp"), () => wake.current()));
    }
  }, [wanted]);

  return <canvas ref={canvas} aria-hidden="true" className={props.className} />;
}
