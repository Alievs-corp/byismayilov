"use client";

import { useEffect } from "react";

import { filmProgress } from "@/lib/motion/film-steps";
import { heroCopy } from "@/lib/motion/hero-copy";
import {
  clamp,
  documentTop,
  measure,
  readScroll,
  reducedMotion,
  subscribe,
  whenNear,
} from "@/lib/motion/loop";
import { qualityGovernor } from "@/lib/motion/quality";
import { smoothScroller } from "@/lib/motion/smooth-scroll";

import type { SalonScene } from "./salon-scene";

type NetworkInformation = { saveData?: boolean; effectiveType?: string };

const underPanel = 0.35;
const still = 2e-5;
const smoothedTau = 50;
const nativeTau = 90;

function constrained() {
  const nav = navigator as Navigator & { connection?: NetworkInformation; deviceMemory?: number };
  if (nav.connection?.saveData) return true;
  if (["slow-2g", "2g"].includes(nav.connection?.effectiveType ?? "")) return true;
  if (nav.deviceMemory !== undefined && nav.deviceMemory <= 2) return true;
  return (
    typeof DecompressionStream === "undefined" || typeof WebGL2RenderingContext === "undefined"
  );
}

function afterLoad(start: () => void) {
  let idle = 0;
  let timer = 0;
  const run = () => {
    if (typeof window.requestIdleCallback === "function") {
      idle = window.requestIdleCallback(start, { timeout: 2000 });
    } else {
      timer = window.setTimeout(start, 200);
    }
  };
  if (document.readyState === "complete") run();
  else addEventListener("load", run, { once: true });
  return () => {
    removeEventListener("load", run);
    if (idle) window.cancelIdleCallback(idle);
    window.clearTimeout(timer);
  };
}

function runSalon(section: HTMLElement, base: string) {
  const stage = section.querySelector<HTMLElement>(".hero-stage");
  const spacer = section.querySelector<HTMLElement>(".hero-spacer");
  const slot = section.querySelector<HTMLElement>("[data-hero-canvas]");
  const poster = section.querySelector<HTMLElement>("[data-hero-poster]");
  if (!stage || !spacer || !slot) return () => undefined;

  const copy = heroCopy(section);
  const abort = new AbortController();
  const coarse = matchMedia("(pointer: coarse)").matches || window.innerWidth < 1024;
  const quality = qualityGovernor({
    highest: Math.min(window.devicePixelRatio || 1, 2),
    lowest: Math.min(window.devicePixelRatio || 1, coarse ? 1.25 : 1),
  });
  const box = { top: 0, height: 0, stage: 1, filmEnd: 1 };
  let canvas: HTMLCanvasElement | null = null;
  let salon: SalonScene | null = null;
  let size = { width: 0, height: 0 };
  let current = Number.NaN;
  let drawn = Number.NaN;
  let dirty = true;
  let pinActive = false;
  let trace: { at: number; film: number; shown: number; cpu: number }[] | null = null;

  function measureBox() {
    box.top = documentTop(section);
    box.height = section.offsetHeight;
    box.stage = stage?.offsetHeight ?? window.innerHeight;
    const range = Math.max(box.height - box.stage, 1);
    box.filmEnd = clamp(((spacer?.offsetHeight ?? 0) + underPanel * box.stage) / range, 0.05, 1);
    copy.measure();
    fit();
  }

  function fit() {
    if (!salon || !slot) return;
    const width = slot.clientWidth;
    const height = slot.clientHeight;
    if (!width || !height || (width === size.width && height === size.height)) return;
    size = { width, height };
    salon.resize(width, height, quality.ratio);
    dirty = true;
    if (!Number.isNaN(drawn)) salon.render(drawn);
  }

  function draw() {
    if (!salon || (!dirty && Math.abs(current - drawn) < still)) {
      quality.rest();
      return;
    }
    const started = performance.now();
    if (quality.sample(started)) salon.resize(size.width, size.height, quality.ratio);
    salon.render(current);
    drawn = current;
    dirty = false;
    trace?.push({ at: started, film: current, shown: drawn, cpu: performance.now() - started });
    if (poster && !poster.hasAttribute("data-hidden")) poster.setAttribute("data-hidden", "");
  }

  function tick(_time: number, dt: number) {
    const progress = filmProgress(readScroll().y, box);
    const film = clamp(progress / box.filmEnd);
    const pinned = progress > 0 && progress < 1;
    if (pinned !== pinActive) {
      pinActive = pinned;
      document.documentElement.toggleAttribute("data-pin-active", pinned);
    }
    copy.update(film);
    if (Number.isNaN(current)) current = film;
    current +=
      (film - current) * (1 - Math.exp(-dt / (smoothScroller() ? smoothedTau : nativeTau)));
    if (Math.abs(film - current) < still) current = film;
    draw();
  }

  function giveUp() {
    canvas?.removeEventListener("webglcontextlost", giveUp);
    poster?.removeAttribute("data-hidden");
    salon?.dispose();
    salon = null;
    canvas?.remove();
    canvas = null;
    section.setAttribute("data-hero-static", "");
  }

  async function start() {
    const { createSalonScene } = await import("./salon-scene");
    if (abort.signal.aborted) return;
    canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    canvas.addEventListener("webglcontextlost", giveUp, { once: true });
    const created = await createSalonScene({ canvas, base, coarse, signal: abort.signal });
    if (abort.signal.aborted) {
      canvas.removeEventListener("webglcontextlost", giveUp);
      created.dispose();
      return;
    }
    salon = created;
    fit();
    slot?.append(canvas);
    dirty = true;
  }

  const stopMeasure = measure(section, measureBox);
  measureBox();
  let stopTick: (() => void) | null = null;
  const stopNear = whenNear(section, (near) => {
    stopTick?.();
    stopTick = near ? subscribe(tick) : null;
  });
  const stopLoad = afterLoad(() => {
    start().catch(() => {
      if (!abort.signal.aborted) giveUp();
    });
  });
  (window as Window & { __salon?: unknown }).__salon = {
    ready: () => salon !== null && !Number.isNaN(drawn),
    state: () => ({ current, drawn, ratio: quality.ratio, coarse, ...size }),
    show: (at: number) => salon?.render(at),
    trace: (on: boolean) => {
      const recorded = trace;
      trace = on ? [] : null;
      return recorded;
    },
  };

  return () => {
    abort.abort();
    stopMeasure();
    stopNear();
    stopLoad();
    stopTick?.();
    canvas?.removeEventListener("webglcontextlost", giveUp);
    salon?.dispose();
    salon = null;
    canvas?.remove();
    poster?.removeAttribute("data-hidden");
    copy.clear();
    document.documentElement.removeAttribute("data-pin-active");
  };
}

export function SalonPlayer({ base }: { base: string }) {
  useEffect(() => {
    const section = document.querySelector<HTMLElement>("[data-hero-film]");
    if (!section || reducedMotion()) return;
    if (constrained() || window.innerHeight < 500) {
      section.setAttribute("data-hero-static", "");
      return () => section.removeAttribute("data-hero-static");
    }
    const stop = runSalon(section, base);
    return () => {
      stop();
      section.removeAttribute("data-hero-static");
    };
  }, [base]);

  return null;
}
