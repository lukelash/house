"use client";
import { Fragment, useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { schedule, monthlyPayment, type Payment } from "@/lib/amortization";
import { month } from "../trends/format";

const money = (cents: number) => (cents / 100).toLocaleString("en-US", { style: "currency", currency: "USD" });
const UNITS = [{ value: "percent", label: "%" }, { value: "dollars", label: "$" }];
// Rough Chicago estimates: property tax as a share of the price, and a yearly insurance premium.
const TAX_RATE = 0.018;
const START = { price: "350000", down: "20", unit: "percent", rate: "6.5", years: "30", first: "", tax: null as string | null, insurance: "2200", hoa: "", pmi: "", extra: "", lump: "", lumpMonth: "", income: "" };
type Form = typeof START;

// "2027-02" <-> a count of months, so dates can be added and subtracted.
const index = (m: string) => +m.slice(0, 4) * 12 + +m.slice(5) - 1;
const fromIndex = (i: number) => `${Math.floor(i / 12)}-${String((i % 12) + 1).padStart(2, "0")}`;
const isMonth = (m: string) => /^\d{4}-(0[1-9]|1[0-2])$/.test(m);

export default function Calculator() {
  const [f, setF] = useState<Form>(START);
  const [open, setOpen] = useState<string[]>([]);
  // Set after load: the page is prerendered, so today's date is only known in the browser.
  useEffect(() => {
    const now = new Date();
    setF(old => ({ ...old, first: old.first || fromIndex(now.getFullYear() * 12 + now.getMonth() + 1) }));
  }, []);

  // Until a tax figure is typed, it follows the home price.
  const taxText = f.tax ?? String(Math.round(Number(f.price || 0) * TAX_RATE));

  const field = (key: keyof Form, label: string, props: React.ComponentProps<typeof Input> = {}) => (
    <div className="grid gap-1.5">
      <Label htmlFor={key}>{label}</Label>
      <Input id={key} type="number" min="0" step="any" inputMode="decimal" value={(key === "tax" ? taxText : f[key]) ?? ""} onChange={e => setF({ ...f, [key]: e.target.value })} {...props} />
    </div>
  );

  const num = (s: string) => Number(s || 0);
  const cents = (s: string) => Math.round(num(s) * 100);
  const price = cents(f.price);
  const down = f.unit === "percent" ? Math.round((price * num(f.down)) / 100) : cents(f.down);
  const principal = price - down;
  const rate = num(f.rate);
  const months = Math.round(num(f.years) * 12);
  const lumpAt = isMonth(f.lumpMonth) && isMonth(f.first) ? index(f.lumpMonth) - index(f.first) + 1 : 1;

  const error =
    [f.price, f.down, f.rate, f.years, taxText, f.insurance, f.hoa, f.pmi, f.extra, f.lump, f.income].some(v => !(num(v) >= 0)) ? "Amounts cannot be negative."
    : price <= 0 || price > 1e11 ? "Enter a home price."
    : principal <= 0 ? "The down payment must be less than the home price."
    : !f.rate || rate > 30 ? "Enter an interest rate from 0 to 30%."
    : months < 1 || months > 600 ? "Enter a term of up to 50 years."
    : !isMonth(f.first) ? "Enter the first payment month as YYYY-MM."
    : num(f.lump) > 0 && (lumpAt < 1 || lumpAt > months) ? "The lump sum month must fall within the loan term."
    : null;

  let results = null;
  if (!error) {
    const loan = { principal, ratePct: rate, months };
    const base = schedule(loan);
    const rows = schedule({ ...loan, extraMonthly: cents(f.extra), lump: cents(f.lump), lumpAt });
    const total = (list: Payment[], key: "interest" | "principal" | "extra") => list.reduce((sum, p) => sum + p[key], 0);
    const payment = monthlyPayment(principal, rate, months);
    const tax = Math.round(cents(taxText) / 12), insurance = Math.round(cents(f.insurance) / 12), hoa = cents(f.hoa), pmi = cents(f.pmi);
    // PMI normally ends once the scheduled balance reaches 78% of the home's original value.
    const needsPmi = pmi > 0 && principal > price * 0.78;
    const pmiEnds = needsPmi ? base.find(p => p.balance <= price * 0.78)?.n : undefined;
    const monthly = payment + tax + insurance + hoa + (needsPmi ? pmi : 0);
    const saved = total(base, "interest") - total(rows, "interest");
    const cut = base.length - rows.length;
    const date = (n: number) => fromIndex(index(f.first) + n - 1);
    const years = new Map<string, Payment[]>();
    for (const p of rows) {
      const y = date(p.n).slice(0, 4);
      years.set(y, [...(years.get(y) ?? []), p]);
    }
    const cells = (list: Payment[]) => {
      const interest = total(list, "interest"), paid = total(list, "principal"), extra = total(list, "extra");
      return [interest + paid + extra, paid, interest, extra, list[list.length - 1].balance].map((v, i) => <TableCell key={i}>{money(v)}</TableCell>);
    };

    results = (
      <>
        <div className="tiles grid grid-cols-1 min-[460px]:grid-cols-2 sm:grid-cols-3">
          <div><span className="muted">Principal and interest</span><b>{money(payment)}</b><span className="muted">per month</span></div>
          <div><span className="muted">With other costs</span><b>{money(monthly)}</b><span className="muted">per month</span></div>
          <div>
            <span className="muted">Share of gross income</span>
            <b>{num(f.income) > 0 ? `${((monthly / cents(f.income)) * 100).toFixed(1)}%` : "–"}</b>
            <span className="muted">{num(f.income) > 0 ? "guideline: 28% or less" : "enter your income above"}</span>
          </div>
          <div><span className="muted">Loan amount</span><b>{money(principal)}</b></div>
          <div><span className="muted">Total interest</span><b>{money(total(rows, "interest"))}</b></div>
          <div><span className="muted">Paid off</span><b>{month(date(rows.length))}</b><span className="muted">{rows.length} payments</span></div>
        </div>
        <p className="muted">
          Other costs per month: property tax {money(tax)}, insurance {money(insurance)}, HOA {money(hoa)}, PMI {money(needsPmi ? pmi : 0)}.
          {pmiEnds && ` PMI ends after ${month(date(pmiEnds))}, based on the schedule without extra payments.`}
          {pmi > 0 && !needsPmi && " PMI is left out because the loan is at or below 78% of the price."}
        </p>
        {(cents(f.extra) > 0 || cents(f.lump) > 0) && (
          <p><strong>Extra payments save {money(saved)} in interest and pay the loan off {cut} {cut === 1 ? "month" : "months"} sooner.</strong></p>
        )}
        <h2>Amortization table</h2>
        <p className="muted">Select a year to see its months.</p>
        <div className="scroll striped mt-3">
          <Table>
            <TableHeader><TableRow>{["Date", "Paid", "Principal", "Interest", "Extra", "Balance"].map(h => <TableHead key={h}>{h}</TableHead>)}</TableRow></TableHeader>
            <TableBody>
              {[...years].map(([year, list]) => {
                const expanded = open.includes(year);
                return (
                  <Fragment key={year}>
                    <TableRow>
                      <TableCell>
                        <Button variant="ghost" size="sm" aria-expanded={expanded} onClick={() => setOpen(expanded ? open.filter(y => y !== year) : [...open, year])}>
                          {expanded ? "▾" : "▸"} {year}
                        </Button>
                      </TableCell>
                      {cells(list)}
                    </TableRow>
                    {expanded && list.map(p => (
                      <TableRow key={p.n} className="text-muted-foreground"><TableCell className="pl-8">{month(date(p.n))}</TableCell>{cells([p])}</TableRow>
                    ))}
                  </Fragment>
                );
              })}
            </TableBody>
          </Table>
        </div>
      </>
    );
  }

  return (
    <>
      <form className="mt-4 grid gap-6" onSubmit={e => e.preventDefault()}>
        <fieldset className="fields">
          <legend>Loan</legend>
          {field("price", "Home price ($)")}
          <div className="grid gap-1.5">
            <Label htmlFor="down">Down payment</Label>
            <div className="flex gap-2">
              <Input id="down" type="number" min="0" step="any" inputMode="decimal" value={f.down} onChange={e => setF({ ...f, down: e.target.value })} />
              <Select items={UNITS} value={f.unit} onValueChange={unit => {
                // Keep the same down payment when switching between % and $.
                const converted = price > 0 && f.down ? String(+(unit === "percent" ? (down / price) * 100 : down / 100).toFixed(2)) : f.down;
                setF({ ...f, unit: unit as string, down: converted });
              }}>
                <SelectTrigger aria-label="Down payment unit"><SelectValue /></SelectTrigger>
                <SelectContent>{UNITS.map(u => <SelectItem key={u.value} value={u.value}>{u.label}</SelectItem>)}</SelectContent>
              </Select>
            </div>
          </div>
          {field("rate", "Interest rate (% per year)")}
          {field("years", "Term (years)")}
          {field("first", "First payment month", { type: "month", placeholder: "YYYY-MM" })}
        </fieldset>
        <fieldset className="fields">
          <legend>Other costs (optional)</legend>
          {field("tax", "Property tax ($ per year)")}
          {field("insurance", "Homeowners insurance ($ per year)")}
          {field("hoa", "HOA fee ($ per month)")}
          {field("pmi", "PMI ($ per month)")}
          <p className="muted col-span-full">Property tax starts at {(TAX_RATE * 100).toFixed(1)}% of the price and insurance at $2,200, based on published Chicago estimates from 2026. Replace them with the property&apos;s real figures if you have them.</p>
        </fieldset>
        <fieldset className="fields">
          <legend>Income (optional)</legend>
          {field("income", "Gross monthly income ($, before tax)")}
        </fieldset>
        <fieldset className="fields">
          <legend>Extra payments (optional)</legend>
          {field("extra", "Extra each month ($)")}
          {field("lump", "One-time lump sum ($)")}
          {field("lumpMonth", "Lump sum month (blank = first)", { type: "month", placeholder: "YYYY-MM" })}
        </fieldset>
      </form>
      {error ? <p className="empty mt-6" role="status">{error}</p> : results}
    </>
  );
}
