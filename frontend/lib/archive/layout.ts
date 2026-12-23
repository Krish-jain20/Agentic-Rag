/**
 * Where every passage lies in each scene. Pure geometry, no drawing.
 * A page is its passages lying edge to edge, so one set of 112 pieces makes every scene.
 */
import data from "./data.json" with { type: "json" };

export const PAGES = data.pages;
export const PLACES = data.questions as unknown as Record<string, [number, number]>;
export const TALL = Math.SQRT2; // height of an A4 page with width 1

export type Strip = { id: string; page: number; top: number; bottom: number; nth: number; of: number; at: [number, number] };
export const STRIPS: Strip[] = data.strips.map((strip, i, all) => {
  const next = all[i + 1];
  const mates = all.filter((s) => s.page === strip.page);
  return {
    id: strip.id,
    page: strip.page,
    top: strip.top,
    bottom: next?.page === strip.page ? next.top : 1,
    nth: mates.indexOf(strip),
    of: mates.length,
    at: strip.at as [number, number],
  };
});
export const FILES = [...new Set(PAGES.map((p) => p.file))];
export const pageIndex = (file: string, page: number) => PAGES.findIndex((p) => p.file === file && p.page === page);

/** One piece. `width` is the width of its whole page, `crop` the share of its height that shows. */
export type Pose = {
  x: number; y: number; z: number; tilt: number; roll: number;
  width: number; crop: number; alpha: number; mark: number; square: number;
};
export type Camera = { yaw: number; pitch: number };
export type Region = { x: number; y: number; w: number; h: number }; // x and y are the centre
export type Layout = { poses: Pose[]; camera: Camera };
/** What a run found and used. The pieces only ever move because of these lists. */
export type Finds = { found: string[]; used: string[] };

const pose = (change: Partial<Pose>): Pose => ({
  x: 0, y: 0, z: 0, tilt: 0, roll: 0, width: 100, crop: 1, alpha: 1, mark: 0, square: 0, ...change,
});
/** Distance of a passage's middle from the middle of its page. */
const offset = (s: Strip, width: number, gap = 0) =>
  ((s.top + s.bottom) / 2 - 0.5) * width * TALL + gap * (s.nth - (s.of - 1) / 2);

// The drawer has three rows. A file is never split between two rows
const ROW_OF = FILES.map((_, i) => Math.floor((i * 3) / FILES.length));
const SLOTS = (() => {
  const depth = [0, 0, 0];
  let before = "";
  const slots = PAGES.map(({ file }) => {
    const row = ROW_OF[FILES.indexOf(file)]!;
    depth[row]! += file === before ? 1 : 1.9;
    before = file;
    return { row, z: depth[row]! };
  });
  return slots.map((s) => ({ ...s, z: s.z - depth[s.row]! / 2 }));
})();
export const rowOf = (page: number) => SLOTS[page]!.row;

export function drawer(r: Region, { found, used }: Finds): Layout {
  const width = Math.min(r.w / 4.7, r.h / 3.5);
  return {
    camera: { yaw: 0.66, pitch: 0.46 },
    poses: STRIPS.map((s) => {
      const slot = SLOTS[s.page]!;
      const mates = STRIPS.filter((m) => m.page === s.page);
      const isUsed = mates.some((m) => used.includes(m.id));
      const isFound = mates.some((m) => found.includes(m.id));
      const lift = isUsed ? 1.12 : isFound ? 0.72 : 0;
      const quiet = used.length > 0 && !isUsed;
      return pose({
        x: r.x + (slot.row - 1) * width * 1.1,
        y: r.y + width * 0.24 + offset(s, width) - lift * width,
        z: slot.z * width * 0.115,
        width,
        mark: isUsed ? 1 : 0,
        alpha: quiet && isFound ? 0.9 : 1,
      });
    }),
  };
}

/** The pages side by side. `whole` shows them before the cut. */
export function cut(r: Region, whole = false): Layout {
  const columns = r.w > r.h * 1.1 ? 14 : 11;
  const rows = Math.ceil(PAGES.length / columns);
  const step = Math.min(r.w / columns, r.h / rows / 1.52);
  return {
    camera: { yaw: 0, pitch: 0 },
    poses: STRIPS.map((s) => {
      const [column, row] = [s.page % columns, Math.floor(s.page / columns)];
      const width = step * 0.8;
      return pose({
        x: r.x + (column - (columns - 1) / 2) * step,
        y: r.y + (row - (rows - 1) / 2) * step * 1.52 + offset(s, width, whole ? 0 : step * 0.17),
        roll: s.of > 1 && !whole ? (s.nth ? 0.05 : -0.05) : 0,
        width,
      });
    }),
  };
}

/** The blade moves down once. A page opens when the blade has passed its last cut. */
export function cutAt(whole: Layout, open: Layout, blade: number): Layout {
  return {
    camera: whole.camera,
    poses: whole.poses.map((p, i) => {
      const s = STRIPS[i]!;
      const last = STRIPS[i + s.of - 1 - s.nth]!;
      const middle = p.y - offset(s, p.width);
      return blade > middle + (last.top - 0.5) * p.width * TALL ? open.poses[i]! : p;
    }),
  };
}

const onMap = (r: Region, [x, y]: readonly [number, number]) => ({ x: r.x + (x - 0.5) * r.w * 0.92, y: r.y + (y - 0.5) * r.h * 0.9 });
export const questionOnMap = (r: Region, id: string) => (PLACES[id] ? onMap(r, PLACES[id]) : null);

export function map(r: Region, { found }: Finds): Layout {
  const width = Math.max(26, r.w * 0.052);
  return {
    camera: { yaw: 0, pitch: 0 },
    poses: STRIPS.map((s, i) =>
      pose({
        ...onMap(r, s.at),
        z: ((i * 37) % 17) - 8,
        width,
        crop: Math.min(1, 0.42 / (s.bottom - s.top)),
        mark: found.includes(s.id) ? 0.5 : 0,
      }),
    ),
  };
}

export function foundRow(r: Region, rank: number) {
  const step = r.h / 5.3;
  return { x: r.x + r.w * 0.09, y: r.y + (rank - 2) * step, step };
}

export function ranked(r: Region, finds: Finds, quiet = false): Layout {
  const base = map(r, finds);
  const width = Math.min(r.w * 0.68, 440);
  base.poses = base.poses.map((p, i) => {
    const s = STRIPS[i]!;
    const rank = finds.found.indexOf(s.id);
    if (rank < 0) return { ...p, alpha: 0, x: r.x + (p.x - r.x) * 1.25, y: r.y + (p.y - r.y) * 1.25, mark: 0 };
    const { x, y, step } = foundRow(r, rank);
    return pose({ x, y, z: -40, width, crop: Math.min(1, (step * 0.84) / ((s.bottom - s.top) * width * TALL)), alpha: quiet ? 0.55 : 1 });
  });
  return base;
}

export function proof(r: Region, finds: Finds): Layout {
  if (!finds.used.length) return ranked(r, finds, true);
  const pages = [...new Set(finds.used.map((id) => STRIPS.find((s) => s.id === id)!.page))];
  const n = pages.length;
  // Large enough to read. The empty end of a page may leave the screen
  const width = Math.min(r.w * [0.84, 0.6, 0.52, 0.46][Math.min(n, 4) - 1]!, r.h * 0.92);
  const away = ranked(r, { found: [], used: [] });
  away.poses = away.poses.map((p, i) => {
    const s = STRIPS[i]!;
    const nth = pages.indexOf(s.page);
    if (nth < 0) return p;
    const from = n > 1 ? nth / (n - 1) - 0.5 : 0;
    return pose({
      x: r.x + from * (r.w - width) * 0.94,
      y: r.y - r.h / 2 + (width * TALL) / 2 + (n > 1 ? nth * r.h * 0.2 : 0) + offset(s, width),
      z: -nth * 10,
      roll: n > 1 ? from * 0.03 : 0,
      width,
      mark: 1,
    });
  });
  return away;
}

export const TILES = 40;
export function tiles(r: Region): Layout {
  const columns = 8;
  const step = Math.min(r.w / columns, r.h / 5);
  return {
    camera: { yaw: 0, pitch: 0 },
    poses: STRIPS.map((_, i) => {
      const n = Math.min(i, TILES - 1);
      return pose({
        x: r.x + ((n % columns) - (columns - 1) / 2) * step,
        y: r.y + (Math.floor(n / columns) - 2) * step,
        z: i,
        width: step * 0.86,
        square: 1,
        alpha: i < TILES ? 1 : 0,
      });
    }),
  };
}

const glide = (t: number) => (t < 0.5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2);
const SPREAD = 0.45; // how much later the last piece leaves than the first

/** A moment between two scenes. The pieces leave one after the other. */
export function between(a: Layout, b: Layout, t: number): Layout {
  if (t <= 0) return a;
  if (t >= 1) return b;
  const turn = glide(t);
  return {
    camera: {
      yaw: a.camera.yaw + (b.camera.yaw - a.camera.yaw) * turn,
      pitch: a.camera.pitch + (b.camera.pitch - a.camera.pitch) * turn,
    },
    poses: a.poses.map((from, i) => {
      const to = b.poses[i]!;
      const late = (((i * 29) % 112) / 112) * SPREAD;
      const k = glide(Math.min(1, Math.max(0, t * (1 + SPREAD) - late)));
      const out = {} as Pose;
      for (const key in from) {
        const name = key as keyof Pose;
        out[name] = from[name] + (to[name] - from[name]) * k;
      }
      return out;
    }),
  };
}
