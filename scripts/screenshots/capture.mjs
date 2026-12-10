import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright";

const root = path.resolve(import.meta.dirname, "../..");
const envFile = path.join(root, ".env.demo");
const outDir = path.join(root, "website/public/screens");

function loadEnv(file) {
  const values = {};
  for (const raw of fs.readFileSync(file, "utf8").split("\n")) {
    const line = raw.trim();
    if (!line || line.startsWith("#") || !line.includes("=")) continue;
    const index = line.indexOf("=");
    let value = line.slice(index + 1).trim();
    if (
      value.length >= 2 &&
      value[0] === value[value.length - 1] &&
      (value[0] === '"' || value[0] === "'")
    ) {
      value = value.slice(1, -1);
    }
    values[line.slice(0, index).trim()] = value;
  }
  return values;
}

const env = loadEnv(envFile);
const base = `http://127.0.0.1:${env.OJU_LOCAL_API_PORT}`;
const email = env.OJU_DEMO_OWNER_EMAIL;
const password = env.OJU_DEMO_OWNER_PASSWORD;

fs.mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch({ channel: "chrome" });

async function newContext(viewport) {
  return browser.newContext({
    viewport,
    deviceScaleFactor: 2,
    colorScheme: "dark",
    locale: "pt-BR",
    timezoneId: "America/Sao_Paulo",
    reducedMotion: "reduce",
  });
}

async function unsticky(page) {
  await page.addStyleTag({
    content: "header.sticky{position:static!important}",
  });
}

async function shot(page, name, options = {}) {
  await page.waitForTimeout(600);
  const target = path.join(outDir, name);
  await page.screenshot({ path: target, ...options });
  console.log(`screenshot ${name}`);
}

async function login(page) {
  await page.goto(`${base}/login`, { waitUntil: "domcontentloaded" });
  await page.fill('input[name="email"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForSelector('a[href^="/videos/"]', { timeout: 30000 });
}

async function waitImages(page) {
  await page
    .waitForFunction(
      () =>
        Array.from(document.images)
          .filter((img) => img.src.includes("thumbnail"))
          .every((img) => img.complete && img.naturalWidth > 0),
      null,
      { timeout: 20000 },
    )
    .catch(() => {});
}

const context = await newContext({ width: 1440, height: 900 });
const page = await context.newPage();

await page.goto(`${base}/login`, { waitUntil: "domcontentloaded" });
await shot(page, "login.png");

await login(page);

await page.waitForLoadState("domcontentloaded");
await waitImages(page);
await unsticky(page);
await shot(page, "videos-list.png", { fullPage: true });

await page.locator('a[href^="/videos/"]').first().click();
await page.waitForURL(/\/videos\/[^/]+$/, { timeout: 20000 });
await page.waitForSelector("text=Eventos detectados", { timeout: 20000 });
await page.waitForFunction(
  () => {
    const video = document.querySelector("video");
    return video && video.readyState >= 2;
  },
  null,
  { timeout: 30000 },
).catch(() => {});
const playButton = page.getByRole("button", { name: "Reproduzir" }).first();
if (await playButton.count()) {
  await playButton.click();
  await page.waitForTimeout(1500);
  await page.evaluate(() => document.querySelector("video")?.pause());
}
await waitImages(page);
await unsticky(page);
await shot(page, "video-detail.png", { fullPage: true });

await page.goto(`${base}/profiles`, { waitUntil: "domcontentloaded" });
await page.waitForSelector("text=Perfis de câmera", { timeout: 20000 });
await page.getByText("Portaria", { exact: true }).first().click();
await page.waitForTimeout(900);
await unsticky(page);
await shot(page, "camera-profiles.png", { fullPage: true });

await page.goto(`${base}/admin`, { waitUntil: "domcontentloaded" });
await page.waitForSelector("text=Membros", { timeout: 20000 });
await shot(page, "administration.png");

const apiKeysTab = page.getByRole("button", { name: "API keys", exact: true });
if (await apiKeysTab.count()) {
  await apiKeysTab.first().click();
  await page.waitForTimeout(800);
  await shot(page, "administration-api-keys.png");
}

await page.goto(`${base}/privacy/demo`, { waitUntil: "domcontentloaded" });
await page.waitForSelector("text=Seus direitos", { timeout: 20000 });
await unsticky(page);
await shot(page, "privacy-public.png", { fullPage: true });

await context.close();

const mobileContext = await newContext({ width: 390, height: 844 });
const mobile = await mobileContext.newPage();
await login(mobile);
await waitImages(mobile);
await unsticky(mobile);
await shot(mobile, "videos-list-mobile.png", { fullPage: true });
await mobileContext.close();

await browser.close();
console.log("captura concluída");
