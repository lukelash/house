"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { buttonVariants } from "@/components/ui/button";

export default function Nav() {
  const path = usePathname().replace(/\/$/, "");
  return (
    <nav>
      {[["/", "Properties"], ["/trends/", "Chicago trends"], ["/areas/", "Area trends"], ["/amortization/", "Amortization"]].map(([href, label]) => {
        const current = path === href.replace(/\/$/, "");
        return (
          <Link key={href} href={href} aria-current={current ? "page" : undefined} className={buttonVariants({ variant: current ? "secondary" : "ghost" })}>{label}</Link>
        );
      })}
    </nav>
  );
}
