import type { Metadata } from "next";
import Nav from "./nav";
import "./globals.css";
import { Geist } from "next/font/google";
import { cn } from "@/lib/utils";

const geist = Geist({subsets:['latin'],variable:'--font-sans'});

export const metadata: Metadata = { title: "Chicago Area House Prices", description: "Examining house prices in the Chicago area." };

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={cn("font-sans", geist.variable)}>
      <body>
        <Nav />
        <main>{children}</main>
      </body>
    </html>
  );
}
