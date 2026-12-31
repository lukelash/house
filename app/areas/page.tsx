import type { Metadata } from "next";
import data from "../../data/area_trends.json";
import Explorer, { type Trends } from "./explorer";
import Neighborhoods from "./neighborhoods";

export const metadata: Metadata = { title: "Chicago price growth by area" };

export default function Areas() {
  const { notes, ...trends } = data;
  return (
    <>
      <h1>Price growth by area</h1>
      <p className="muted">Where Chicago home prices grew faster or slower than the city, from a repeat-sales index of Cook County sales through {data.latest}. Read the methodology, assumptions and gaps below before relying on any figure.</p>
      <Explorer {...(trends as unknown as Trends)} />
      <Neighborhoods />
      {/* Written by scripts/analyze_trends.py, so the page and the method cannot drift apart. */}
      <div className="notes" dangerouslySetInnerHTML={{ __html: notes }} />
    </>
  );
}
