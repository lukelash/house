"use client";
import { useState } from "react";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";

// [points a year vs city, standard error, flag, growth % a year]
type Cell = [number, number, number, number] | null;
export type Trends = { years: number[]; minWindow: number; city: Record<string, number[]>; data: Record<string, Record<string, Cell[]>> };

const title = (n: string) => n.toLowerCase().replace(/\b\w/g, c => c.toUpperCase()).replace("Ohare", "O'Hare").replace(/^Mc(\w)/, (_, c) => "Mc" + c.toUpperCase());
const sign = (v: number) => (v > 0 ? "+" : "") + v.toFixed(1);

function Pick({ label, value, items, onChange }: { label: string; value: string; items: [string, string][]; onChange: (v: string) => void }) {
  return (
    <div className="grid gap-1.5">
      <Label>{label}</Label>
      <Select items={items.map(([value, label]) => ({ value, label }))} value={value} onValueChange={v => v !== null && onChange(v as string)}>
        <SelectTrigger aria-label={label} className="w-full"><SelectValue /></SelectTrigger>
        <SelectContent>{items.map(([v, l]) => <SelectItem key={v} value={v}>{l}</SelectItem>)}</SelectContent>
      </Select>
    </div>
  );
}

export default function Explorer({ years, minWindow, city, data }: Trends) {
  const [type, setType] = useState("house");
  const [level, setLevel] = useState("community");
  const [from, setFrom] = useState(String(Math.max(years.indexOf(2019), 0)));
  const [to, setTo] = useState(String(years.length - 2));

  // Windows are every (start, end) pair at least minWindow apart, in the script's order.
  const at = new Map<string, number>();
  years.forEach((_, s) => years.forEach((_, e) => { if (e >= s + minWindow) at.set(`${s}-${e}`, at.size); }));

  const s = +from, e = +to, i = at.get(`${s}-${e}`);
  const all = Object.entries(data[`${type}|${level}`]);
  const ranked = i === undefined ? [] : all.filter(([, v]) => v[i]).sort((a, b) => b[1][i]![0] - a[1][i]![0]);
  const cityGrowth = i === undefined ? 0 : ((city[type][e] / city[type][s]) ** (1 / (e - s)) - 1) * 100;
  const ends = years.map((_, k) => k).slice(minWindow);
  const yearItems = years.map((y, k) => [String(k), String(y)] as [string, string]);

  return (
    <>
      <div className="fields mt-4">
        <Pick label="Property type" value={type} onChange={setType} items={[["house", "Houses"], ["condo", "Condos"]]} />
        <Pick label="Area level" value={level} onChange={setLevel} items={[["community", "Community areas"], ["zip", "ZIP codes"]]} />
        <Pick label="From" value={from} onChange={setFrom} items={yearItems} />
        <Pick label="To" value={to} onChange={setTo} items={yearItems} />
      </div>

      <h2>Ranking</h2>
      {i === undefined ? <p className="muted">Choose an end year at least {minWindow} years after the start year.</p> : (
        <>
          <p className="muted">City: {sign(cityGrowth)}% a year. {ranked.length} areas have enough data; {all.length - ranked.length} listed areas do not.</p>
          <div className="scroll striped mt-2">
            <Table>
              <TableHeader><TableRow>{["Area", "Growth a year", "Vs city, points", "95% interval", "Result"].map(h => <TableHead key={h}>{h}</TableHead>)}</TableRow></TableHeader>
              <TableBody>
                {ranked.map(([name, v]) => {
                  const [diff, se, flag, growth] = v[i]!;
                  return (
                    <TableRow key={name}>
                      <TableCell>{title(name)}</TableCell><TableCell>{sign(growth)}%</TableCell><TableCell>{sign(diff)}</TableCell>
                      <TableCell>{sign(diff - 1.96 * se)} to {sign(diff + 1.96 * se)}</TableCell>
                      <TableCell>{flag > 0 ? "▲ clearly ahead" : flag < 0 ? "▼ clearly behind" : "not clear"}</TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </div>
        </>
      )}

      <h2>When each area beat or trailed the city</h2>
      <p className="muted">Each cell is the {minWindow}-year window ending in that year. Hover for the figures. Blank means not enough data.</p>
      <p className="muted heat-key"><i style={{ background: "var(--down)" }} />trails the city<i style={{ background: "var(--muted)" }} />about the same<i style={{ background: "var(--s1)" }} />beats the city (full color at 5 points a year or more)</p>
      <div className="scroll heat mt-2">
        <table>
          <thead><tr><th>Area</th>{ends.map(k => <th key={k}>{String(years[k]).slice(2)}</th>)}</tr></thead>
          <tbody>
            {all.map(([name, v]) => (
              <tr key={name}>
                <td>{title(name)}</td>
                {ends.map(k => {
                  const x = v[at.get(`${k - minWindow}-${k}`)!];
                  if (!x) return <td key={k} />;
                  const share = Math.min(Math.abs(x[0]) / 5, 1) * 100;
                  return <td key={k} style={{ background: `color-mix(in srgb, var(${x[0] > 0 ? "--s1" : "--down"}) ${share}%, var(--muted))` }}
                    title={`${title(name)}, ${years[k - minWindow]}–${years[k]}: ${sign(x[0])} ±${(1.96 * x[1]).toFixed(1)} points a year vs city`} />;
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
