"use client";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { fmtPct, pct, usd, type Area } from "./format";

const groups = [{ value: "neighborhoods", label: "Neighborhood" }, { value: "zips", label: "ZIP code" }];

export default function Areas({ neighborhoods, zips }: { neighborhoods: Area[]; zips: Area[] }) {
  const [group, setGroup] = useState("neighborhoods");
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
      <div className="mb-3 flex flex-wrap items-center gap-2">
        <span id="group-label">Group by</span>
        <Select items={groups} value={group} onValueChange={v => v && setGroup(v)}>
          <SelectTrigger aria-labelledby="group-label" className="w-40"><SelectValue /></SelectTrigger>
          <SelectContent>{groups.map(g => <SelectItem key={g.value} value={g.value}>{g.label}</SelectItem>)}</SelectContent>
        </Select>
        <span className="muted">Select a column heading to sort.</span>
      </div>
      <div className="scroll">
        <Table>
          <TableHeader>
            <TableRow>{headings.map((h, i) => (
              <TableHead key={i} aria-sort={i === sort ? (dir > 0 ? "ascending" : "descending") : undefined}>
                <Button variant="ghost" size="sm" onClick={() => setSort([i, i === sort ? -dir : i ? -1 : 1])}>{h}{i === sort ? (dir > 0 ? " ▲" : " ▼") : ""}</Button>
              </TableHead>
            ))}</TableRow>
          </TableHeader>
          <TableBody>
            {rows.map(([name, now, ...changes]) => (
              <TableRow key={name}><TableCell>{name}</TableCell><TableCell>{usd(now)}</TableCell>{changes.map((c, i) => <TableCell key={i}>{fmtPct(c)}</TableCell>)}</TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    </>
  );
}
