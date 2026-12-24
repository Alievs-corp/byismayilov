"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from "react";

import { ArrowRightIcon } from "@/components/icons/iconsax";
import { cx } from "@/lib/cx";
import type { Locale } from "@/lib/i18n/config";
import { documentTop, measure, onScroll, readScroll } from "@/lib/motion/loop";
import { scrollToTop } from "@/lib/motion/smooth-scroll";

import { button, buttonArrow } from "./button";
import { LanguageMenu } from "./language-switch";
import { brandMarkPath } from "./wordmark";

export type HeaderLink = { id: string; label: string; href: string };

type HeaderState = "clear" | "solid";

type Labels = {
  navigation: string;
  language: string;
  home: string;
};

const clearUntil = 24;

export function isCurrent(pathname: string, href: string) {
  if (href === "/" || /^\/(ru|en)$/.test(href)) return pathname === href;
  return pathname === href || pathname.startsWith(`${href}/`);
}

function filmEnd(header: HTMLElement): number | null {
  const film = document.querySelector<HTMLElement>("[data-hero-film]");
  const stage = film?.querySelector<HTMLElement>(".hero-stage");
  if (!film || !stage || !film.offsetHeight) return null;
  if (getComputedStyle(stage).position !== "sticky") return 1;
  const unpinned = documentTop(film) + film.offsetHeight - window.innerHeight;
  const panel = film.querySelector<HTMLElement>(".panel-push");
  const covered = panel ? documentTop(panel) - header.offsetHeight : unpinned;
  return Math.min(unpinned, covered);
}

function useHeaderState(headerRef: React.RefObject<HTMLElement | null>, pathname: string) {
  const [state, setState] = useState<HeaderState>("clear");

  useEffect(() => {
    const header = headerRef.current;
    if (!header) return;
    let limit = filmEnd(header) ?? clearUntil;
    const update = (y: number) => setState(y < limit ? "clear" : "solid");
    const current = () => Math.max(readScroll().y, window.scrollY);
    const remeasure = () => {
      limit = filmEnd(header) ?? clearUntil;
      update(current());
    };
    const onNative = () => update(current());
    const stopMeasure = measure(document.body, remeasure);
    addEventListener("resize", remeasure, { passive: true });
    addEventListener("scroll", onNative, { passive: true });
    remeasure();
    const stopScroll = onScroll(update);
    return () => {
      stopMeasure();
      removeEventListener("resize", remeasure);
      removeEventListener("scroll", onNative);
      stopScroll();
    };
  }, [headerRef, pathname]);

  return state;
}

export function HeaderBar({
  locale,
  home,
  items,
  brand,
  siteName,
  booking,
  names,
  labels,
}: {
  locale: Locale;
  home: string;
  items: HeaderLink[];
  brand: ReactNode;
  siteName: string;
  booking: { href: string; label: string };
  names: Record<Locale, string>;
  labels: Labels;
}) {
  const pathname = usePathname();
  const headerRef = useRef<HTMLElement>(null);
  const state = useHeaderState(headerRef, pathname);

  return (
    <header
      ref={headerRef}
      data-site-header=""
      data-state={state}
      data-home={pathname === home ? "" : undefined}
      style={{ viewTransitionName: "site-header" } as CSSProperties}
      className="site-header h-header fixed inset-x-0 top-0 z-50"
    >
      <div aria-hidden="true" className="site-header-scrim" />
      <div aria-hidden="true" className="site-header-bg" />
      <div
        data-header-row=""
        className="relative z-10 container-page grid h-full grid-cols-[1fr_auto] items-center gap-4 xl:grid-cols-[1fr_auto_1fr]"
      >
        <Link
          href={home}
          onClick={(event) => {
            const plain =
              event.button === 0 &&
              !event.metaKey &&
              !event.ctrlKey &&
              !event.shiftKey &&
              !event.altKey;
            if (plain && pathname === home) {
              event.preventDefault();
              scrollToTop();
            }
          }}
          aria-label={`${siteName}: ${labels.home}`}
          className="inline-flex min-h-11 items-center justify-self-start"
        >
          {brand}
        </Link>
        <nav aria-label={labels.navigation} className="hidden xl:block">
          <ul className="flex items-center gap-1">
            {items.map((item) => {
              const current = isCurrent(pathname, item.href);
              return (
                <li key={item.id}>
                  <Link
                    href={item.href}
                    aria-current={current ? "page" : undefined}
                    className="header-link text-label inline-flex min-h-11 items-center px-3.5 uppercase"
                  >
                    <HeaderLinkLabel label={item.label} />
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>
        <div className="flex items-center gap-1.5 justify-self-end sm:gap-2">
          <LanguageMenu locale={locale} label={labels.language} names={names} />
          <Link
            href={booking.href}
            className={cx(button({ variant: "filled", size: "sm" }), "header-cta max-lg:hidden")}
          >
            {booking.label}
            <ArrowRightIcon size={16} className={buttonArrow} />
          </Link>
        </div>
      </div>
    </header>
  );
}

const graphemes = new Intl.Segmenter(undefined, { granularity: "grapheme" });

function HeaderLinkLabel({ label }: { label: string }) {
  const glyphs = Array.from(graphemes.segment(label), (part) => part.segment);
  const row = (className: string) => (
    <span className={className}>
      {glyphs.map((glyph, index) => (
        <span key={index} style={{ "--i": index } as CSSProperties}>
          {glyph}
        </span>
      ))}
    </span>
  );
  return (
    <>
      <svg
        viewBox="0 0 24 24"
        aria-hidden="true"
        focusable="false"
        fill="currentColor"
        className="header-link-spark"
      >
        <path d={brandMarkPath} />
      </svg>
      <span className="sr-only normal-case">{label}</span>
      <span aria-hidden="true" className="header-link-word">
        {row("header-link-sans")}
        {row("header-link-serif")}
      </span>
    </>
  );
}
