"use client";
import { useState } from "react";
import { fmtPct, pct, usd, type Area } from "./format";

export default function Areas({ neighborhoods, zips }: { neighborhoods: Area[]; zips: Area[] }) {
  const [group, setGroup] = useState<"neighborhoods" | "zips">("neighborhoods");
  const [[sort, dir], setSort] = useState([1, -1]);
  const rows = (group === "zips" ? zips : neighborhoods)
    .map(a => [a.name, a.now, pct(a.now, a.y1), pct(a.now, a.y5), pct(a.now, a.y10)] as const)
    .sort((a, b) => {
      const p = a[sort], q = b[sort];
      if (p == null) return 1;
      if (q == null) return -1;
      return dir * (typeof p === "string" ? p.localeCompare(q as string) : p - (q as number));
    });
  const headings = [group === "zips" ? "ZIP code" : "Neighborhood", "Typical value", "1 year", "5 years", "10 years"];

  return (
    <>
      <p>
        <label>Group by{" "}
          <select value={group} onChange={e => setGroup(e.target.value as typeof group)}>
            <option value="neighborhoods">Neighborhood</option>
            <option value="zips">ZIP code</option>
          </select>
        </label>{" "}
        <span className="muted">Select a column heading to sort.</span>
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>{headings.map((h, i) => (
              <th key={i} aria-sort={i === sort ? (dir > 0 ? "ascending" : "descending") : undefined}>
                <button onClick={() => setSort([i, i === sort ? -dir : i ? -1 : 1])}>{h}{i === sort ? (dir > 0 ? " ▲" : " ▼") : ""}</button>
              </th>
            ))}</tr>
          </thead>
          <tbody>
            {rows.map(([name, now, ...changes]) => (
              <tr key={name}><td>{name}</td><td>{usd(now)}</td>{changes.map((c, i) => <td key={i}>{fmtPct(c)}</td>)}</tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
