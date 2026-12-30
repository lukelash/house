import type { Metadata } from "next";
import Calculator from "./calculator";

export const metadata: Metadata = { title: "Mortgage amortization" };

export default function Amortization() {
  return (
    <>
      <h1>Mortgage amortization</h1>
      <p className="muted">Fixed-rate loans. Everything is calculated in your browser; nothing you enter is sent or saved.</p>
      <Calculator />
    </>
  );
}
