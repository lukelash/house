// All amounts are in cents, so balances never drift by fractions of a cent.
export type Loan = { principal: number; ratePct: number; months: number; extraMonthly?: number; lump?: number; lumpAt?: number };
export type Payment = { n: number; interest: number; principal: number; extra: number; balance: number };

export function monthlyPayment(principal: number, ratePct: number, months: number) {
  const r = ratePct / 1200;
  return Math.round(r === 0 ? principal / months : (principal * r) / (1 - (1 + r) ** -months));
}

/** Fixed-rate schedule. `lumpAt` is the payment number the one-time extra is paid with. */
export function schedule({ principal, ratePct, months, extraMonthly = 0, lump = 0, lumpAt = 1 }: Loan): Payment[] {
  const payment = monthlyPayment(principal, ratePct, months);
  const rows: Payment[] = [];
  let balance = principal;
  for (let n = 1; n <= months && balance > 0; n++) {
    const interest = Math.round((balance * ratePct) / 1200);
    // The last scheduled payment clears whatever rounding left over.
    const base = n === months ? balance : Math.min(balance, payment - interest);
    const extra = Math.min(balance - base, extraMonthly + (n === lumpAt ? lump : 0));
    balance -= base + extra;
    rows.push({ n, interest, principal: base, extra, balance });
  }
  return rows;
}
