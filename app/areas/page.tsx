import type { Metadata } from "next";
import data from "../../data/area_trends.json";
import Explorer, { type Trends } from "./explorer";

export const metadata: Metadata = { title: "Chicago price growth by area" };

export default function Areas() {
  const { notes, ...trends } = data;
  return (
    <>
      <h1>Price growth by area</h1>
      <p className="muted">Where Chicago home prices grew faster or slower than the city, from a repeat-sales index of Cook County sales through {data.latest}. Read the methodology, assumptions and gaps below before relying on any figure.</p>
      <Explorer {...(trends as unknown as Trends)} />
      <h2>Wicker Park median sale price</h2>
      {/* Drawn by scripts/neighborhood_charts.py. basePath is not added to plain img sources. */}
      <img src="/house/wicker-park.png" width={1300} height={975} className="h-auto w-full rounded-lg border"
        alt="Line chart of Wicker Park median sale prices for houses, condos and all homes since 2000, with bars for the yearly change of all homes." />
      <p className="muted mt-2">Every market sale of a house or condo inside the City of Chicago&apos;s Wicker Park boundary, not only repeat sales, so this is not the index used above. Houses include small multi-unit buildings. Medians move with the mix of homes sold. Sales of parcels with no map location are missing, more in earlier years. The latest year is partial. Parking spaces are excluded.</p>
      <h2>Lincoln Park median sale price</h2>
      <img src="/house/lincoln-park.png" width={1300} height={975} className="h-auto w-full rounded-lg border"
        alt="Line chart of Lincoln Park median sale prices for houses, condos and all homes since 2000, with bars for the yearly change of all homes." />
      <p className="muted mt-2">Built the same way as the Wicker Park chart, using the official Lincoln Park community area, the same area as in the ranking above.</p>
      <h2>South Loop median sale price</h2>
      <img src="/house/south-loop.png" width={1300} height={975} className="h-auto w-full rounded-lg border"
        alt="Line chart of South Loop median sale prices since 2000, with bars for the yearly change of all homes." />
      <p className="muted mt-2">Built the same way. The South Loop has no official outline, so this uses the Near South Side community area plus the part of the Loop south of Ida B. Wells Drive. Years with fewer than 10 sales of a type are left blank.</p>
      <h2>West Loop median sale price</h2>
      <img src="/house/west-loop.png" width={1300} height={975} className="h-auto w-full rounded-lg border"
        alt="Line chart of West Loop median sale prices since 2000, with bars for the yearly change of all homes." />
      <p className="muted mt-2">Built the same way, using the City of Chicago&apos;s West Loop neighborhood boundary. Years with fewer than 10 sales of a type are left blank.</p>
      {/* Written by scripts/analyze_trends.py, so the page and the method cannot drift apart. */}
      <div className="notes" dangerouslySetInnerHTML={{ __html: notes }} />
    </>
  );
}
