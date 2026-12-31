import { mkdir } from "node:fs/promises";
import path from "node:path";

import { chromium, type Browser, type Page } from "@playwright/test";
import sharp from "sharp";

type Sample = { at: number; film: number; shown: number; cpu: number };

type SalonWindow = Window & {
  __salon?: {
    ready: () => boolean;
    state: () => { current: number; drawn: number; ratio: number; width: number; height: number };
    show: (at: number) => void;
    trace: (on: boolean) => Sample[] | null;
  };
};

const args = process.argv.slice(2);
const option = (name: string, fallback: string) => {
  const index = args.indexOf(`--${name}`);
  return index >= 0 ? (args[index + 1] ?? fallback) : fallback;
};
const url = option("url", "http://localhost:3031/");
const shots = option("shots", "");
const posters = option("posters", "");
const only = option("only", "");
const seconds = Number(option("seconds", "6"));
const stops = [0, 0.18, 0.34, 0.5, 0.65, 0.77, 0.875, 1];

const cases = [
  { name: "desktop", width: 1440, height: 900, ratio: 1, cpu: 1, touch: false },
  { name: "desktop-slow", width: 1440, height: 900, ratio: 1, cpu: 4, touch: false },
  { name: "phone", width: 390, height: 844, ratio: 3, cpu: 1, touch: true },
  { name: "phone-slow", width: 390, height: 844, ratio: 3, cpu: 4, touch: true },
];

async function open(browser: Browser, setup: Omit<(typeof cases)[number], "name">) {
  const context = await browser.newContext({
    viewport: { width: setup.width, height: setup.height },
    deviceScaleFactor: setup.ratio,
    isMobile: setup.touch,
    hasTouch: setup.touch,
  });
  await context.addInitScript({ content: "globalThis.__name = (value) => value" });
  const page = await context.newPage();
  const problems: string[] = [];
  page.on("console", (message) => {
    if (["error", "warning"].includes(message.type())) problems.push(message.text());
  });
  page.on("pageerror", (error) => problems.push(String(error)));
  const client = await context.newCDPSession(page);
  await client.send("Emulation.setCPUThrottlingRate", { rate: setup.cpu });
  const started = Date.now();
  await page.goto(url, { waitUntil: "load" });
  await page.waitForFunction(() => (window as SalonWindow).__salon?.ready(), null, {
    timeout: 60_000,
  });
  return { page, context, problems, readyMs: Date.now() - started };
}

async function glide(page: Page, duration: number) {
  return page.evaluate(async (time) => {
    const salon = (window as SalonWindow).__salon;
    const section = document.querySelector<HTMLElement>("[data-hero-film]");
    if (!salon || !section) throw new Error("The salon is not on the page");
    const distance = section.offsetHeight - window.innerHeight;
    salon.trace(true);
    const gaps: number[] = [];
    const started = performance.now();
    let last = started;
    await new Promise<void>((resolve) => {
      const step = (now: number) => {
        gaps.push(now - last);
        last = now;
        const part = Math.min(1, (now - started) / time);
        window.scrollTo({ top: distance * part, behavior: "instant" });
        if (part < 1) requestAnimationFrame(step);
        else setTimeout(resolve, 700);
      };
      requestAnimationFrame(step);
    });
    return { gaps: gaps.slice(2), samples: salon.trace(false) ?? [], state: salon.state() };
  }, duration);
}

const at = (values: number[], part: number) =>
  [...values].sort((a, b) => a - b)[
    Math.min(values.length - 1, Math.floor(values.length * part))
  ] ?? 0;
const round = (value: number, digits = 1) => Number(value.toFixed(digits));

async function capturePosters(browser: Browser, folder: string) {
  const sizes = [
    { name: "poster-desktop", width: 1920, height: 1080, touch: false },
    { name: "poster-mobile", width: 780, height: 1760, touch: true },
  ];
  for (const { name, width, height, touch } of sizes) {
    const { page, context } = await open(browser, { width, height, touch, ratio: 2, cpu: 1 });
    await page.addStyleTag({
      content:
        "body > *:not(:has([data-hero-film])), [data-hero-film] ~ *, .hero-copy, .hero-scrim-top, .hero-scrim-bottom, header, nav { visibility: hidden !important } .hero-stage, .hero-frame, .hero-canvas { height: 100vh !important; border-radius: 0 !important }",
    });
    await page.waitForTimeout(600);
    const image = await page.evaluate(() => {
      const canvas = document.querySelector<HTMLCanvasElement>("[data-hero-canvas] canvas");
      (window as SalonWindow).__salon?.show(0);
      return canvas?.toDataURL("image/png") ?? "";
    });
    const bytes = Buffer.from(image.split(",")[1] ?? "", "base64");
    const info = await sharp(bytes)
      .resize(width, height, { fit: "cover" })
      .jpeg({ quality: 88, mozjpeg: true, chromaSubsampling: "4:4:4" })
      .toFile(path.join(folder, `${name}.jpg`));
    const source = await sharp(bytes).metadata();
    console.log(name, `${source.width}x${source.height}`, "->", `${width}x${height}`, info.size);
    await context.close();
  }
}

async function main() {
  const browser = await chromium.launch({
    channel: "chromium",
    args: ["--use-angle=default", "--enable-gpu", "--ignore-gpu-blocklist"],
  });
  try {
    if (posters) return await capturePosters(browser, posters);
    if (shots) await mkdir(shots, { recursive: true });
    for (const setup of cases.filter(({ name }) => !only || name === only)) {
      const { page, context, problems, readyMs } = await open(browser, setup);
      const { gaps, samples, state } = await glide(page, seconds * 1000);
      const speeds = samples
        .slice(1)
        .map(
          (sample, index) =>
            (sample.shown - samples[index]!.shown) / (sample.at - samples[index]!.at),
        );
      console.log(
        JSON.stringify({
          case: setup.name,
          readyMs,
          pictures: samples.length,
          perSecond: round(samples.length / (seconds + 0.2)),
          gapMs: {
            median: round(at(gaps, 0.5)),
            p99: round(at(gaps, 0.99)),
            max: round(at(gaps, 1)),
          },
          over34ms: gaps.filter((gap) => gap > 34).length,
          drawCpuMs: {
            median: round(
              at(
                samples.map(({ cpu }) => cpu),
                0.5,
              ),
              2,
            ),
            p99: round(
              at(
                samples.map(({ cpu }) => cpu),
                0.99,
              ),
              2,
            ),
          },
          backwards: speeds.filter((speed) => speed < 0).length,
          ratio: state.ratio,
          problems,
        }),
      );
      if (shots && setup.cpu === 1) {
        for (const [index, stop] of stops.entries()) {
          await page.evaluate((part) => {
            const section = document.querySelector<HTMLElement>("[data-hero-film]");
            const distance = (section?.offsetHeight ?? 0) - window.innerHeight;
            window.scrollTo({ top: distance * part, behavior: "instant" });
          }, stop);
          await page.waitForTimeout(900);
          await page.screenshot({ path: path.join(shots, `${setup.name}-${index}.png`) });
        }
      }
      await context.close();
    }
  } finally {
    await browser.close();
  }
}

await main();
