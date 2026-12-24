"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import {
  CalendarIcon,
  CallIcon,
  GalleryIcon,
  HomeIcon,
  ScissorIcon,
} from "@/components/icons/iconsax";
import { cx } from "@/lib/cx";

import { isCurrent } from "./header-bar";

const icons = {
  home: HomeIcon,
  services: ScissorIcon,
  booking: CalendarIcon,
  gallery: GalleryIcon,
  contact: CallIcon,
};

export type TabIcon = keyof typeof icons;

export function TabBar({
  tabs,
  label,
}: {
  tabs: { icon: TabIcon; label: string; href: string }[];
  label: string;
}) {
  const pathname = usePathname();
  return (
    <nav
      aria-label={label}
      data-tab-bar=""
      className="tab-bar bg-cream fixed inset-x-0 bottom-0 z-40 border-t border-line xl:hidden print:hidden"
    >
      <ul className="h-tabbar mx-auto grid max-w-xl grid-cols-5">
        {tabs.map((tab) => {
          const current = isCurrent(pathname, tab.href);
          const Icon = icons[tab.icon];
          return (
            <li key={tab.icon}>
              <Link
                href={tab.href}
                aria-current={current ? "page" : undefined}
                className={cx(
                  "text-micro flex h-full flex-col items-center justify-center gap-1",
                  current ? "text-ink" : "text-ink-muted",
                )}
              >
                <span
                  className={cx(
                    "rounded-pill inline-flex h-7 w-12 items-center justify-center",
                    tab.icon === "booking" ? "bg-ink text-white" : current ? "bg-blush" : null,
                  )}
                >
                  <Icon size={20} />
                </span>
                {tab.label}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
