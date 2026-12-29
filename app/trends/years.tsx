"use client";
import { Button } from "@/components/ui/button";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { month, usd, type Series } from "./format";

export default function Years({ months, series }: { months: string[]; series: Series[] }) {
  const last = months.length - 1;
  return (
    <Collapsible>
      <CollapsibleTrigger render={<Button variant="outline" />}>Yearly values as a table</CollapsibleTrigger>
      <CollapsibleContent>
        <div className="scroll mt-3">
          <Table>
            <TableHeader><TableRow><TableHead>Month</TableHead>{series.map(s => <TableHead key={s.name}>{s.name}</TableHead>)}</TableRow></TableHeader>
            <TableBody>
              {months.map((m, i) => (i === last || m.endsWith("-12")) && (
                <TableRow key={m}><TableCell>{month(m)}</TableCell>{series.map(s => <TableCell key={s.name}>{usd(s.values[i])}</TableCell>)}</TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </CollapsibleContent>
    </Collapsible>
  );
}
