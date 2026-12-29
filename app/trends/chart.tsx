"use client";
import { useEffect, useRef, useState, type PointerEvent } from "react";
import { month, usd, type Series } from "./format";

export default function Chart({ months, series }: { months: string[]; series: Series[] }) {
  const box = useRef<HTMLDivElement>(null);
  const [W, setW] = useState(920);
  const [hover, setHover] = useState<number | null>(null);
  useEffect(() => {
    const observer = new ResizeObserver(([e]) => setW(Math.max(e.contentRect.width, 280)));
    observer.observe(box.current!);
    return () => observer.disconnect();
  }, []);

  const H = 320, L = 48, R = 16, T = 8, B = 24, last = months.length - 1;
  const max = Math.ceil(Math.max(...series.flatMap(s => s.values.map(v => v ?? 0))) / 1e5) * 1e5;
  const x = (i: number) => L + (i / last) * (W - L - R);
  const y = (v: number) => T + (1 - v / max) * (H - T - B);
  const move = (e: PointerEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    const i = Math.round((((e.clientX - r.left) * W) / r.width - L) / (W - L - R) * last);
    setHover(Math.min(last, Math.max(0, i)));
  };
  const shown = hover ?? last;

  return (
    <>
      <div className="legend">
        {series.map((s, k) => <span key={s.name}><i style={{ background: `var(--s${k + 1})` }} />{s.name}</span>)}
      </div>
      <p className="muted tip">{month(months[shown])} · {series.map(s => `${s.name} ${usd(s.values[shown])}`).join(" · ")}</p>
      <div ref={box}>
        <svg className="chart" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Line chart of typical Chicago home value by home type" onPointerMove={move} onPointerDown={move} onPointerLeave={() => setHover(null)}>
          {Array.from({ length: max / 1e5 + 1 }, (_, i) => i * 1e5).map(v => (
            <g key={v}>
              <line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke="var(--border)" />
              <text x={L - 6} y={y(v) + 4} textAnchor="end">{"$" + v / 1000 + "k"}</text>
            </g>
          ))}
          {months.map((m, i) => m.endsWith("-01") && +m.slice(0, 4) % 5 === 0 && <text key={m} x={x(i)} y={H - 6} textAnchor="middle">{m.slice(0, 4)}</text>)}
          {series.map((s, k) => (
            <path key={s.name} fill="none" stroke={`var(--s${k + 1})`} strokeWidth={2}
              d={s.values.map((v, i) => v == null ? "" : `${i && s.values[i - 1] != null ? "L" : "M"}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join("")} />
          ))}
          {hover != null && <line x1={x(hover)} x2={x(hover)} y1={T} y2={H - B} stroke="var(--muted-foreground)" />}
        </svg>
      </div>
    </>
  );
}
