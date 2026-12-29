import type { Metadata } from "next";
import data from "../../data/chicago.json";
import Areas from "./areas";
import Chart from "./chart";
import { fmtPct, month, pct, usd } from "./format";

export const metadata: Metadata = { title: "Chicago home value trends" };

export default function Trends() {
  const { months, series, neighborhoods, zips } = data;
  const last = months.length - 1;
  const all = series[0].values;
  const change = (back: number) => fmtPct(pct(all[last], all[last - back]));
  const tiles = [["Typical home", usd(all[last])], ["1-year change", change(12)], ["5-year change", change(60)], ["10-year change", change(120)]];
  return (
    <>
      <h1>Chicago home value trends</h1>
      <p className="muted">City of Chicago only. Typical home value (Zillow Home Value Index, middle price tier, smoothed and seasonally adjusted), not sale prices. Data through {month(months[last])}.</p>
      <div className="tiles">
        {tiles.map(([label, value]) => <div key={label}><span className="muted">{label}</span><b>{value}</b></div>)}
      </div>
      <h2>Typical value since {months[0].slice(0, 4)}, by home type</h2>
      <Chart months={months} series={series} />
      <details>
        <summary>Yearly values as a table</summary>
        <div className="scroll">
          <table>
            <thead><tr><th>Month</th>{series.map(s => <th key={s.name}>{s.name}</th>)}</tr></thead>
            <tbody>
              {months.map((m, i) => (i === last || m.endsWith("-12")) && (
                <tr key={m}><td>{month(m)}</td>{series.map(s => <td key={s.name}>{usd(s.values[i])}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
      <h2>By area</h2>
      <Areas neighborhoods={neighborhoods} zips={zips} />
      <p className="muted">Source: <a href="https://www.zillow.com/research/data/">Zillow Research</a>. Changes are not adjusted for inflation.</p>
    </>
  );
}
