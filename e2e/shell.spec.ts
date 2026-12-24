import { expect, test, type Locator } from "@playwright/test";

test("the bottom tabs show only while the header links are collapsed", async ({ page }) => {
  const tabs = page.locator("[data-tab-bar]");
  const links = page.locator("header nav").first();

  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/ustalar");
  await expect(links).toBeVisible();
  await expect(tabs).toBeHidden();

  await page.setViewportSize({ width: 390, height: 844 });
  await expect(links).toBeHidden();
  await expect(tabs).toBeVisible();
  await tabs.getByRole("link", { name: "Rezervasiya" }).click();
  await page.waitForURL("**/qeydiyyat");
  await expect(tabs.locator("[aria-current='page']")).toHaveText("Rezervasiya");
});

test("a page opened from the home page starts below the header", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.locator("[data-tab-bar]").getByRole("link", { name: "Xidmətlər" }).click();
  await page.waitForURL("**/xidmetler");
  const heading = page.locator("main h1:visible");
  await expect(heading).toBeVisible();
  const header = await page.locator("header[data-site-header]").boundingBox();
  await expect.poll(async () => (await heading.boundingBox())!.y).toBeGreaterThan(header!.height);
});

test("public pages carry breadcrumbs as structured data only", async ({ page }) => {
  await page.goto("/ustalar");
  await expect(page.locator("main nav[aria-label='Naviqasiya yolu']")).toHaveCount(0);
  const scripts = await page.locator('script[type="application/ld+json"]').allTextContents();
  expect(scripts.some((text) => text.includes('"BreadcrumbList"'))).toBe(true);
});

test("the admin sign in page links back to the public site", async ({ page }) => {
  await page.goto("/admin/login");
  const back = page.locator("[data-back-to-site]");
  await expect(back).toBeVisible();
  await back.click();
  await page.waitForURL((url) => url.pathname === "/");
});

test("header links roll to the serif label without moving and keep one name", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/ustalar");
  const nav = page.locator("header nav").first();
  const current = nav.getByRole("link", { name: "Ustalar", exact: true });
  const other = nav.getByRole("link", { name: "Xidmətlər", exact: true });
  await expect(current).toHaveAttribute("aria-current", "page");
  const links = nav.locator(".header-link");
  const boxes = () =>
    links.evaluateAll((items) => items.map((item) => item.getBoundingClientRect().toJSON()));
  const spark = (link: Locator) =>
    link.locator(".header-link-spark").evaluate((node) => getComputedStyle(node).opacity);
  await expect.poll(() => spark(current)).toBe("1");
  await expect.poll(() => spark(other)).toBe("0");

  const before = await boxes();
  await other.hover();
  const serif = other.locator(".header-link-serif > span").last();
  await expect
    .poll(() => serif.evaluate((node) => getComputedStyle(node).transform))
    .toBe("matrix(1, 0, 0, 1, 0, 0)");
  await expect.poll(() => spark(other)).toBe("1");
  expect(await boxes()).toEqual(before);
});
