import test from "node:test";
import assert from "node:assert/strict";
import { monthlyCosts, monthlyPayment, schedule } from "../lib/amortization.ts";

// Money is in cents. The expected payment is found a different way from the app's formula:
// the loan equals the sum of every payment discounted back to today.
function referencePayment(principal, ratePct, months) {
  let discount = 1, sum = 0;
  for (let k = 0; k < months; k++) {
    discount /= 1 + ratePct / 100 / 12;
    sum += discount;
  }
  return Math.round(principal / sum);
}

const PRICES = [7500000, 15000000, 25000000, 35000000, 43750000, 72500000, 125000000, 300000000];
const DOWN = [0, 3.5, 10, 20, 35, 80];
const RATES = [0, 0.5, 2.875, 4, 5.875, 6.5, 9.99, 15];
const MONTHS = [60, 120, 180, 240, 360, 480];
const loans = PRICES.flatMap(price => DOWN.flatMap(down => RATES.flatMap(ratePct => MONTHS.map(months => (
  { price, principal: price - Math.round((price * down) / 100), ratePct, months })))));

test("fixed examples from standard payment tables", () => {
  assert.equal(monthlyPayment(10000000, 6, 360), 59955);
  assert.equal(monthlyPayment(20000000, 5, 360), 107364);
  assert.equal(monthlyPayment(10000000, 12, 12), 888488);
  assert.equal(monthlyPayment(120000, 0, 12), 10000);
  assert.equal(monthlyPayment(28000000, 6.5, 360), 176979);
});

test(`payment matches the reference for ${loans.length} loans`, () => {
  for (const l of loans) assert.equal(monthlyPayment(l.principal, l.ratePct, l.months), referencePayment(l.principal, l.ratePct, l.months), JSON.stringify(l));
});

test("every schedule repays exactly the loan, on time", () => {
  for (const l of loans) {
    const rows = schedule(l), label = JSON.stringify(l);
    assert.equal(rows.at(-1).balance, 0, label);
    assert.equal(rows.reduce((a, p) => a + p.principal, 0), l.principal, label);
    assert.ok(rows.length <= l.months && rows.every(p => p.principal >= 0 && p.interest >= 0 && p.balance >= 0), label);
  }
});

test("extra payments repay the loan sooner with less interest", () => {
  const interest = rows => rows.reduce((a, p) => a + p.interest, 0);
  for (const l of loans.filter(l => l.months >= 120)) {
    for (const [extraMonthly, lump, lumpAt] of [[10000, 0, 1], [0, 1000000, 12], [50000, 2500000, 60], [0, 999999999999, 1]]) {
      const rows = schedule({ ...l, extraMonthly, lump, lumpAt }), base = schedule(l), label = JSON.stringify({ ...l, extraMonthly, lump, lumpAt });
      assert.equal(rows.at(-1).balance, 0, label);
      assert.equal(rows.reduce((a, p) => a + p.principal + p.extra, 0), l.principal, label);
      assert.ok(rows.length <= base.length && interest(rows) <= interest(base), label);
    }
  }
});

test("total with other costs adds every part", () => {
  for (const price of PRICES) for (const down of DOWN) for (const insuranceYearly of [0, 90000, 220000, 615000]) for (const [hoa, pmi] of [[0, 0], [35000, 0], [0, 12000], [87550, 21575]]) {
    const principal = price - Math.round((price * down) / 100);
    const payment = referencePayment(principal, 6.5, 360), taxYearly = Math.round(price * 0.018);
    const got = monthlyCosts({ price, principal, payment, taxYearly, insuranceYearly, hoa, pmi });
    const charged = down < 20 ? pmi : 0;
    assert.equal(got.total, payment + Math.round(taxYearly / 12) + Math.round(insuranceYearly / 12) + hoa + charged, JSON.stringify({ price, down, insuranceYearly, hoa, pmi }));
  }
});

test("PMI applies only with less than 20% down", () => {
  const at = principal => monthlyCosts({ price: 10000000, principal, payment: 0, taxYearly: 0, insuranceYearly: 0, hoa: 0, pmi: 100 }).total;
  assert.equal(at(7900000), 0); // 21% down: above 78% of the price, but no PMI
  assert.equal(at(8000000), 0); // exactly 20% down
  assert.equal(at(8000001), 100);
});
