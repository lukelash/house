// Compares the amortization page with calculator.net in a headless browser.
// Run `npm run build` first, then `npm run compare`. Writes docs/calculator-comparison.md.
// Uses the installed Microsoft Edge. Not part of CI, because it depends on another website.
import { createServer } from "node:http";
import { readFile, writeFile } from "node:fs/promises";
import { extname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const root = fileURLToPath(new URL("..", import.meta.url));
const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".woff2": "font/woff2" };
const server = createServer(async (req, res) => {
  let path = decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/^\/house/, "");
  if (path.endsWith("/")) path += "index.html";
  try {
    const body = await readFile(join(root, "out", path));
    res.writeHead(200, { "content-type": types[extname(path)] ?? "application/octet-stream" }).end(body);
  } catch {
    res.writeHead(404).end();
  }
});
await new Promise(r => server.listen(0, "127.0.0.1", r));

// price $, down %, rate %, years, property tax $/yr, insurance $/yr, HOA $/mo, PMI $/mo
const CASES = [
  [350000, 20, 6.5, 30, 6300, 2200, 0, 0], [350000, 20, 6.5, 15, 6300, 2200, 0, 0], [437500, 15, 5.875, 15, 7875, 2200, 350, 0],
  [75000, 20, 6.5, 30, 1350, 900, 0, 0], [75000, 0, 9.99, 5, 1350, 900, 0, 45], [99999, 3.5, 7.125, 10, 1800, 1100, 125, 60],
  [150000, 10, 4, 20, 2700, 1500, 250, 75], [185500, 5, 3.25, 30, 3339, 1650, 0, 95], [225000, 3, 6.875, 30, 4050, 1800, 410, 140],
  [275000, 25, 2.875, 15, 4950, 2000, 0, 0], [300000, 0, 6, 30, 5400, 2200, 0, 180], [333333, 12.5, 5.375, 25, 6000, 2199, 199, 111],
  [400000, 22, 7.237, 30, 7200, 2400, 0, 0], [450000, 10, 8.5, 30, 8100, 2500, 300, 210], [500000, 35, 4.99, 10, 9000, 2700, 0, 0],
  [550000, 20, 0.5, 30, 9900, 2900, 500, 0], [625000, 40, 12, 20, 11250, 3100, 0, 0], [725000, 20, 15, 30, 13050, 3400, 650, 0],
  [850000, 50, 6.25, 40, 15300, 3800, 0, 0], [999999, 19.99, 6.99, 30, 18000, 4200, 875, 0], [1250000, 30, 5.5, 30, 22500, 5200, 1200, 0],
  [1600000, 25, 3.75, 15, 28800, 6150, 0, 0], [2000000, 80, 6.5, 5, 36000, 8000, 2000, 0], [2500000, 20, 7.75, 30, 45000, 9500, 0, 0],
  [3000000, 0, 1, 40, 54000, 12000, 2500, 900], [350000, 20, 0, 30, 6300, 2200, 0, 0], [120000, 80, 0, 5, 0, 0, 0, 0],
  [350000, 22, 6.5, 30, 6300, 2200, 0, 120], [350000, 21, 6.5, 30, 6300, 2200, 0, 120], [260000, 10, 6.5, 30, 0, 0, 0, 0],
];
const FIELDS = ["Principal and interest", "Property tax", "Insurance", "HOA", "PMI", "Total with other costs"];
const num = s => (s == null ? 0 : Number(s.replace(/[$,]/g, "")));
const find = (text, re) => text.match(re)?.[1];

const browser = await chromium.launch({ channel: "msedge" });
const ours = await browser.newPage(), theirs = await browser.newPage();
const results = [], skipped = [];
for (const [i, c] of CASES.entries()) {
  const [price, down, rate, years, tax, insurance, hoa, pmi] = c;
  try {
    await ours.goto(`http://127.0.0.1:${server.address().port}/house/amortization/`, { waitUntil: "networkidle" });
    for (const [id, v] of Object.entries({ price, down, rate, years, tax, insurance, hoa, pmi })) await ours.fill(`#${id}`, String(v));
    const mine = await ours.locator("main").innerText();
    const a = [/Principal and interest\s+\$([\d,.]+)/, /property tax \$([\d,.]+)/, /insurance \$([\d,.]+)/, /HOA \$([\d,.]+)/, /PMI \$([\d,.]*\d)/, /With other costs\s+\$([\d,.]+)/]
      .map(re => find(mine, re));
    if (a.some(v => v == null)) throw new Error("our page showed no result");

    // The site takes HOA and PMI per year.
    const query = new URLSearchParams({ chouseprice: price, cdownpayment: down, cdownpaymentunit: "p", cloanterm: years, cinterestrate: rate,
      cstartmonth: 1, cstartyear: 2027, caddoptional: 1, cpropertytaxes: tax, cpropertytaxesunit: "d", chomeins: insurance, chomeinsunit: "d",
      cpmi: pmi * 12, cpmiunit: "d", choa: hoa * 12, choaunit: "d", cothercost: 0, cothercostunit: "d", printit: 0, x: "Calculate" });
    await theirs.goto(`https://www.calculator.net/mortgage-calculator.html?${query}`, { waitUntil: "domcontentloaded", timeout: 60000 });
    const page = await theirs.locator("body").innerText();
    const payment = find(page, /Mortgage Payment\s+\$([\d,.]+)/);
    if (payment == null) throw new Error("calculator.net showed no result");
    const b = [payment, ...[/Property Tax\s+\$([\d,.]+)/, /Home Insurance\s+\$([\d,.]+)/, /HOA Fee\s+\$([\d,.]+)/, /\nPMI\s+\$([\d,.]+)/].map(re => find(page, re)),
      find(page, /Total Out-of-Pocket\s+\$([\d,.]+)/) ?? payment];
    const t = b.map(num);
    // A row the script failed to read would show up here.
    if (Math.abs(t[0] + t[1] + t[2] + t[3] + t[4] - t[5]) > 0.03) throw new Error("calculator.net parts do not add up to its total");
    results.push({ i: i + 1, c, ours: a.map(num), theirs: t });
    console.log(`case ${i + 1}: ours ${num(a[5])} theirs ${num(b[5])}`);
  } catch (e) {
    skipped.push({ i: i + 1, c, why: e.message.split("\n")[0] });
    console.log(`case ${i + 1}: skipped, ${e.message.split("\n")[0]}`);
  }
  await theirs.waitForTimeout(2000); // Go easy on the other site.
}
await browser.close();
server.close();

const money = v => "$" + v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const diff = (a, b) => Math.round((a - b) * 100) / 100;
const pct = (a, b) => (diff(a, b) === 0 ? "0%" : b === 0 ? "n/a" : ((diff(a, b) / b) * 100).toFixed(4) + "%");
const input = c => `${money(c[0])}, ${c[1]}% down, ${c[2]}%, ${c[3]} yr, tax ${c[4]}, ins ${c[5]}, HOA ${c[6]}, PMI ${c[7]}`;
let md = `# Comparison with calculator.net\n\nRun ${new Date().toISOString().slice(0, 10)} against <https://www.calculator.net/mortgage-calculator.html>. ${results.length} cases compared, ${skipped.length} skipped. Differences are ours minus theirs. Tax and insurance are per year; HOA and PMI per month.\n\n`;
md += "## By field\n\n| Field | Identical | Different | Largest difference |\n|---|---|---|---|\n";
FIELDS.forEach((f, k) => {
  const d = results.map(r => ({ r, d: diff(r.ours[k], r.theirs[k]) })).filter(x => x.d !== 0);
  const worst = d.sort((x, y) => Math.abs(y.d) - Math.abs(x.d))[0];
  md += `| ${f} | ${results.length - d.length} | ${d.length} | ${worst ? `${money(worst.d)} (${pct(worst.r.ours[k], worst.r.theirs[k])}, case ${worst.r.i})` : "none"} |\n`;
});
md += "\n## Every difference\n\n| Case | Field | Ours | Theirs | Difference | Percent |\n|---|---|---|---|---|---|\n";
for (const r of results) FIELDS.forEach((f, k) => {
  if (diff(r.ours[k], r.theirs[k])) md += `| ${r.i} | ${f} | ${money(r.ours[k])} | ${money(r.theirs[k])} | ${money(diff(r.ours[k], r.theirs[k]))} | ${pct(r.ours[k], r.theirs[k])} |\n`;
});
md += "\n## All cases\n\n| Case | Inputs | Our total | Their total | Percent |\n|---|---|---|---|---|\n";
for (const r of results) md += `| ${r.i} | ${input(r.c)} | ${money(r.ours[5])} | ${money(r.theirs[5])} | ${pct(r.ours[5], r.theirs[5])} |\n`;
if (skipped.length) md += "\n## Skipped\n\n" + skipped.map(s => `- Case ${s.i} (${input(s.c)}): ${s.why}`).join("\n") + "\n";
await writeFile(join(root, "docs", "calculator-comparison.md"), md);
console.log(md.split("## All cases")[0]);
