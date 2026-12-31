"use client";
import { useState } from "react";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

// Images are drawn by scripts/neighborhood_charts.py.
const OUTLINE = "City of Chicago neighborhood boundary.";
const AREAS: Record<string, [string, string]> = {
  "andersonville": ["Andersonville", OUTLINE],
  "avondale": ["Avondale", OUTLINE],
  "edgewater": ["Edgewater", OUTLINE + " The city draws Andersonville separately, so this is smaller than the Edgewater community area."],
  "irving-park": ["Irving Park", OUTLINE],
  "lincoln-park": ["Lincoln Park", "Official community area, the same area as in the ranking above."],
  "logan-square": ["Logan Square", OUTLINE],
  "south-loop": ["South Loop", "No official outline exists, so this is the Near South Side community area plus the part of the Loop south of Ida B. Wells Drive."],
  "west-loop": ["West Loop", OUTLINE],
  "wicker-park": ["Wicker Park", OUTLINE],
};

export default function Neighborhoods() {
  const [slug, setSlug] = useState("wicker-park");
  const [name, boundary] = AREAS[slug];
  return (
    <>
      <h2>Neighborhood median sale price</h2>
      <div className="mb-3 grid max-w-xs gap-1.5">
        <Label>Neighborhood</Label>
        <Select items={Object.entries(AREAS).map(([value, [label]]) => ({ value, label }))} value={slug} onValueChange={v => v !== null && setSlug(v as string)}>
          <SelectTrigger aria-label="Neighborhood" className="w-full"><SelectValue /></SelectTrigger>
          <SelectContent>{Object.entries(AREAS).map(([value, [label]]) => <SelectItem key={value} value={value}>{label}</SelectItem>)}</SelectContent>
        </Select>
      </div>
      {/* basePath is not added to plain img sources. */}
      <img src={`/house/${slug}.png`} width={1300} height={975} className="h-auto w-full rounded-lg border"
        alt={`Line chart of ${name} median sale prices since 2000, with bars for the yearly change of all homes.`} />
      <p className="muted mt-2">{boundary} Every market sale of a house or condo, not only repeat sales, so this is not the index used above. Houses include small multi-unit buildings. Medians move with the mix of homes sold. Parking spaces are excluded, parcels with no map location may be missing (more in earlier years), years with fewer than 10 sales of a type are left blank, and the latest year is partial.</p>
    </>
  );
}
