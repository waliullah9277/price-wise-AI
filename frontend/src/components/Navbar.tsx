import Link from "next/link";
import { BrainCircuit, Laptop, Store } from "lucide-react";

export default function Navbar() {
  return (
    <header className="border-b border-white/10 bg-slate-950">
      <nav className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-5 py-5">
        <Link
          href="/"
          className="flex items-center gap-2 text-xl font-bold text-white"
        >
          <BrainCircuit className="text-violet-400" />
          <span>PriceWise AI</span>
        </Link>

        <div className="flex items-center gap-4 text-sm text-slate-300 md:gap-7">
          <Link
            href="/marketplace"
            className="flex items-center gap-1 hover:text-white"
          >
            <Store size={17} />
            <span>Marketplace</span>
          </Link>

          <Link
            href="/recommendations"
            className="flex items-center gap-1 hover:text-white"
          >
            <Laptop size={17} />
            <span>AI Recommendations</span>
          </Link>
        </div>
      </nav>
    </header>
  );
}
