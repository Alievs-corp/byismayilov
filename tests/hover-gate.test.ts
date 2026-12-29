import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

const publicSources = [
  "app/[locale]",
  "components/site",
  "components/home",
  "components/ornament",
  "components/icons",
  "components/seo",
];

function sourceFiles(dir: string): string[] {
  return readdirSync(dir, { recursive: true, encoding: "utf8" })
    .filter((name) => /\.tsx?$/.test(name))
    .map((name) => join(dir, name));
}

describe("hover while the page scrolls", () => {
  it("never uses group-hover on the public site, which restyles the whole page on every scroll", () => {
    const offenders = publicSources
      .flatMap(sourceFiles)
      .filter((file) => /\bgroup-hover\b/.test(readFileSync(file, "utf8")));
    expect(offenders).toEqual([]);
  });
});
