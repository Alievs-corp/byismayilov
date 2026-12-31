import { clamp } from "./loop";

const headlineFade = 0.18;
const ctaFade = 0.12;

export function heroCopy(section: HTMLElement) {
  const groupA = section.querySelector<HTMLElement>("[data-hero-a]");
  const groupB = section.querySelector<HTMLElement>("[data-hero-b]");
  const cta = section.querySelector<HTMLElement>("[data-hero-cta]");
  const scrimTop = section.querySelector<HTMLElement>(".hero-scrim-top");
  const scrimBottom = section.querySelector<HTMLElement>(".hero-scrim-bottom");
  const chapters = [...section.querySelectorAll<HTMLElement>("[data-chapter]")].map((element) => ({
    element,
    from: Number(element.dataset.from),
    to: Number(element.dataset.to),
    top: element.classList.contains("is-top"),
    active: null as boolean | null,
  }));
  const written = { a: Number.NaN, cta: Number.NaN, top: Number.NaN, bottom: Number.NaN };
  let shift = 0;

  function writeOpacity(element: HTMLElement | null, key: "top" | "bottom", value: number) {
    if (!element || value === written[key]) return;
    written[key] = value;
    element.style.opacity = String(value);
  }

  function update(film: number) {
    const fade = Math.round(clamp(film / headlineFade) * 1000) / 1000;
    if (fade !== written.a) {
      written.a = fade;
      if (groupA) {
        groupA.style.transform = `translate3d(${-shift * fade}px, 0, 0)`;
        groupA.style.opacity = String(1 - fade);
      }
      if (groupB) {
        groupB.style.transform = `translate3d(${shift * fade}px, 0, 0)`;
        groupB.style.opacity = String(1 - fade);
      }
    }
    const ctaOpacity = Math.round((1 - clamp(film / ctaFade)) * 1000) / 1000;
    if (ctaOpacity !== written.cta && cta) {
      written.cta = ctaOpacity;
      cta.style.opacity = String(ctaOpacity);
      cta.style.visibility = ctaOpacity < 0.02 ? "hidden" : "";
    }
    let topText = false;
    let bottomText = false;
    for (const chapter of chapters) {
      const active = film >= chapter.from && film < chapter.to;
      if (active) {
        if (chapter.top) topText = true;
        else bottomText = true;
      }
      if (active === chapter.active) continue;
      chapter.active = active;
      chapter.element.toggleAttribute("data-active", active);
    }
    writeOpacity(scrimTop, "top", topText ? 1 : 1 - fade);
    writeOpacity(scrimBottom, "bottom", bottomText ? 1 : 1 - fade);
  }

  function clear() {
    scrimTop?.style.removeProperty("opacity");
    scrimBottom?.style.removeProperty("opacity");
    for (const chapter of chapters) chapter.element.removeAttribute("data-active");
    for (const group of [groupA, groupB]) {
      group?.style.removeProperty("transform");
      group?.style.removeProperty("opacity");
    }
    cta?.style.removeProperty("opacity");
    cta?.style.removeProperty("visibility");
  }

  return {
    update,
    clear,
    measure: () => {
      shift = window.innerWidth * 0.08;
    },
  };
}
