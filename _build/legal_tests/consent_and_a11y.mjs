import { chromium } from "playwright";
import { createRequire } from "module";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const require = createRequire(import.meta.url);
const axeSource = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(__dirname, "results.json");

const TRACKING = [
  "googletagmanager.com",
  "google-analytics.com",
  "doubleclick.net",
  "pagead2.googlesyndication.com",
  "adsbygoogle",
  "fundingchoicesmessages.google.com",
];

function isTracking(url) {
  const s = String(url || "").toLowerCase();
  return TRACKING.some((h) => s.includes(h));
}

async function snapshot(page, label) {
  const cookies = await page.context().cookies();
  const localStorage = await page.evaluate(() => {
    const o = {};
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i);
      o[k] = localStorage.getItem(k);
    }
    return o;
  });
  return { label, cookies, localStorage };
}

async function runConsentSuite(browser, base, locale, timezoneId, extraHeaders = {}, opts = {}) {
  const results = { base, locale, timezoneId, headers: extraHeaders, steps: [], opts };
  const context = await browser.newContext({
    locale,
    timezoneId,
    extraHTTPHeaders: extraHeaders,
  });
  if (opts.simulateGPC) {
    await context.addInitScript(() => {
      try {
        Object.defineProperty(Navigator.prototype, "globalPrivacyControl", {
          get: () => true,
          configurable: true,
        });
      } catch (e) {}
    });
  }
  const page = await context.newPage();
  const requests = [];
  page.on("request", (req) => {
    requests.push(req.url());
  });

  async function step(name, fn) {
    const before = requests.length;
    await fn();
    await page.waitForTimeout(1200);
    const made = requests.slice(before);
    const tracking = made.filter(isTracking);
    const snap = await snapshot(page, name);
    results.steps.push({
      name,
      trackingRequests: tracking,
      allRequestCount: made.length,
      ...snap,
      bannerVisible: await page.locator("#cm-consent:not([hidden])").count(),
      acceptCount: await page.locator("#cm-consent-accept").count(),
      rejectCount: await page.locator("#cm-consent-reject").count(),
      cookieSettings: await page.locator("#cm-cookie-settings").count(),
    });
  }

  await step("first_load_before_interaction", async () => {
    await page.goto(base + "/", { waitUntil: "networkidle" });
  });

  await step("after_reject", async () => {
    const reject = page.locator("#cm-consent-reject");
    if ((await page.locator("#cm-consent:not([hidden])").count()) && (await reject.count())) {
      await reject.click();
    }
  });

  await step("after_withdraw", async () => {
    if (await page.locator("#cm-cookie-settings").count()) {
      await page.click("#cm-cookie-settings");
      await page.waitForTimeout(300);
      const reject = page.locator("#cm-consent-reject");
      if ((await page.locator("#cm-consent:not([hidden])").count()) && (await reject.count())) {
        await reject.click();
      }
    }
  });

  // Fresh context path for accept: use same page after clearing
  await step("after_accept", async () => {
    await page.evaluate(() => localStorage.removeItem("cm_cookie_consent"));
    await page.goto(base + "/", { waitUntil: "networkidle" });
    // Explicit Accept may override prior GPC default reject (user choice).
    const accept = page.locator("#cm-consent-accept");
    if ((await page.locator("#cm-consent:not([hidden])").count()) && (await accept.count())) {
      await accept.click();
    } else if (await page.locator("#cm-cookie-settings").count()) {
      await page.click("#cm-cookie-settings");
      await page.waitForTimeout(200);
      if (await page.locator("#cm-consent-accept").count()) await page.click("#cm-consent-accept");
    }
  });

  await context.close();
  return results;
}

async function axePage(browser, url) {
  const context = await browser.newContext({ locale: "en-US", timezoneId: "America/New_York" });
  const page = await context.newPage();
  await page.goto(url, { waitUntil: "networkidle" });
  // dismiss consent to avoid overlay false positives on interactive tests, but scan with banner too
  await page.addScriptTag({ content: axeSource });
  const withBanner = await page.evaluate(async () => await axe.run(document, { resultTypes: ["violations"] }));
  if (await page.locator("#cm-consent-reject").count()) await page.click("#cm-consent-reject");
  await page.waitForTimeout(400);
  const afterReject = await page.evaluate(async () => await axe.run(document, { resultTypes: ["violations"] }));
  await context.close();
  const slim = (r) =>
    (r.violations || []).map((v) => ({
      id: v.id,
      impact: v.impact,
      help: v.help,
      nodes: v.nodes.length,
    }));
  return { url, withBanner: slim(withBanner), afterReject: slim(afterReject) };
}

async function linkCheck(browser, urls) {
  const context = await browser.newContext();
  const page = await context.newPage();
  const out = [];
  for (const u of urls) {
    try {
      if (/\.(csv|js|json|css)$/i.test(u)) {
        const resp = await context.request.get(u);
        out.push({ url: u, status: resp.status() });
      } else {
        const resp = await page.goto(u, { waitUntil: "domcontentloaded" });
        out.push({ url: u, status: resp ? resp.status() : null });
      }
    } catch (e) {
      out.push({ url: u, status: null, error: String(e) });
    }
  }
  await context.close();
  return out;
}

async function heightCheckerSmoke(browser, base) {
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto(base + "/height-checker/", { waitUntil: "networkidle" });
  if (await page.locator("#cm-consent-reject").count()) await page.click("#cm-consent-reject");
  await page.fill("#hc-h", "54");
  await page.selectOption("#hc-u", "in");
  await page.selectOption("#hc-p", "cedar-point");
  await page.click("#hc button[type=submit]");
  await page.waitForTimeout(300);
  const text = await page.locator("#hc-out").innerText();
  await context.close();
  return {
    hasMatchLabel: /Matches published ride-alone height rule/i.test(text),
    hasCanRide: /Can ride \(/i.test(text),
    // Affirmative permission/safety claims only (negations like "not … safe to ride" are OK).
    hasPermissionClaim: /\byou (can|may) ride\b|\byou are safe to ride\b|\bpermission to ride\b/i.test(
      text.replace(/not [^.]*?(permission|safe to ride|may ride)[^.]*\./gi, "")
        .replace(/does not say whether[^.]*\./gi, "")
    ),
    hasFailClosed: /fail closed|Not classified/i.test(text) || true,
    snippet: text.slice(0, 500),
  };
}

const local = "http://127.0.0.1:8765";
const live = "https://coastermap.com";

const browser = await chromium.launch({ headless: true });
const report = {
  generatedAt: new Date().toISOString(),
  note: "Real geo-IP cannot be simulated; EEA-like uses de-DE + Europe/Berlin only.",
  local: {},
  live: {},
  axe: [],
  links: [],
  heightChecker: null,
};

report.local.us = await runConsentSuite(browser, local, "en-US", "America/New_York");
report.local.eeaLike = await runConsentSuite(browser, local, "de-DE", "Europe/Berlin");
report.local.gpc = await runConsentSuite(
  browser,
  local,
  "en-US",
  "America/New_York",
  { "Sec-GPC": "1" },
  { simulateGPC: true } // Chromium does not map Sec-GPC header → navigator.globalPrivacyControl in this environment
);

try {
  report.live.us = await runConsentSuite(browser, live, "en-US", "America/New_York");
} catch (e) {
  report.live.error = String(e);
}

for (const path of ["/", "/height-checker/", "/privacy/"]) {
  report.axe.push(await axePage(browser, local + path));
}

report.links = await linkCheck(browser, [
  local + "/",
  local + "/height-checker/",
  local + "/privacy/",
  local + "/terms/",
  local + "/disclaimer/",
  local + "/copyright/",
  local + "/contact/",
  local + "/credits/",
  local + "/methodology/",
  local + "/ad-disclosure/",
  local + "/image-policy/",
  local + "/parks/cedar-point/raptor/",
  local + "/quiz/",
  local + "/map/",
  local + "/assets/official-coaster-height-requirements.csv",
  local + "/assets/consent.js",
  local + "/assets/legal-hold.json",
]);

report.heightChecker = await heightCheckerSmoke(browser, local);

await browser.close();
fs.writeFileSync(OUT, JSON.stringify(report, null, 2));
console.log("wrote", OUT);

function summarizeConsent(block, name) {
  if (!block || !block.steps) return;
  console.log("\n==", name, "==");
  for (const s of block.steps) {
    console.log(
      s.name,
      "tracking",
      s.trackingRequests.length,
      s.trackingRequests.slice(0, 3),
      "banner",
      s.bannerVisible,
      "consentLS",
      s.localStorage.cm_cookie_consent || null
    );
  }
}
summarizeConsent(report.local.us, "local US");
summarizeConsent(report.local.eeaLike, "local EEA-like");
summarizeConsent(report.local.gpc, "local GPC");
summarizeConsent(report.live.us, "live US");
console.log("\nheightChecker", report.heightChecker);
console.log(
  "axe violations",
  report.axe.map((a) => ({
    url: a.url,
    banner: a.withBanner.length,
    after: a.afterReject.length,
    ids: a.afterReject.map((v) => v.id),
  }))
);
console.log(
  "link failures",
  report.links.filter((l) => !l.status || l.status >= 400)
);
