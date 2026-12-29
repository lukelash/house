export type Series = { name: string; values: (number | null)[] };
export type Area = { name: string; now: number; y1: number | null; y5: number | null; y10: number | null };

export const usd = (v: number | null) => (v == null ? "–" : "$" + v.toLocaleString("en-US"));
export const pct = (a: number | null, b: number | null) => (a == null || b == null ? null : (a / b - 1) * 100);
export const fmtPct = (v: number | null) => (v == null ? "–" : (v > 0 ? "+" : "") + v.toFixed(1) + "%");
// Fixed names and UTC keep the server render and the browser identical.
export const month = (m: string) => `${"Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ")[+m.slice(5) - 1]} ${m.slice(0, 4)}`;
