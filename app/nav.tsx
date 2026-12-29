"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

export default function Nav() {
  const path = usePathname();
  return (
    <nav>
      {[["/", "Properties"], ["/trends/", "Chicago trends"]].map(([href, label]) => (
        <Link key={href} href={href} aria-current={path.replace(/\/$/, "") === href.replace(/\/$/, "") ? "page" : undefined}>{label}</Link>
      ))}
    </nav>
  );
}
