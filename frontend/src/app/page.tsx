import Link from "next/link";
import {
  ArrowRight,
  BrainCircuit,
  Search,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

import Navbar from "@/components/Navbar";

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950 text-white">
      <Navbar />

      <section className="relative overflow-hidden px-6 py-24">
        <div className="absolute -right-32 top-0 h-96 w-96 rounded-full bg-violet-700/20 blur-3xl" />

        <div className="relative mx-auto max-w-5xl text-center">
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-violet-500/30 bg-violet-500/10 px-4 py-2 text-sm text-violet-300">
            <BrainCircuit size={17} />
            AI-Powered Laptop Marketplace
          </div>

          <h1 className="text-4xl font-bold leading-tight md:text-6xl">
            Find Your Next Laptop
            <span className="block text-violet-400">The Smarter Way</span>
          </h1>

          <p className="mx-auto mt-6 max-w-2xl text-lg leading-8 text-slate-400">
            Explore reconditioned laptops from multiple sellers, compare
            specifications, and discover smart AI-powered recommendations.
          </p>

          <div className="mt-9 flex flex-wrap justify-center gap-4">
            <Link
              href="/marketplace"
              className="flex items-center gap-2 rounded-xl bg-violet-600 px-6 py-3 font-semibold hover:bg-violet-500"
            >
              Explore Marketplace
              <ArrowRight size={18} />
            </Link>

            <Link
              href="/recommendations"
              className="flex items-center gap-2 rounded-xl border border-white/20 px-6 py-3 font-semibold hover:bg-white/10"
            >
              <Sparkles size={18} />
              Get AI Recommendations
            </Link>
          </div>
        </div>
      </section>

      <section className="mx-auto grid max-w-6xl gap-5 px-6 pb-24 md:grid-cols-3">
        {[
          {
            icon: <Search size={26} />,
            title: "Smart Marketplace",
            description:
              "Browse laptops from different sellers with advanced search and filters.",
          },
          {
            icon: <Sparkles size={26} />,
            title: "AI Recommendations",
            description:
              "Find laptops matching your budget and specifications.",
          },
          {
            icon: <ShieldCheck size={26} />,
            title: "Verified Listings",
            description:
              "Browse laptop listings reviewed and approved by marketplace admins.",
          },
        ].map((feature) => (
          <div
            key={feature.title}
            className="rounded-2xl border border-white/10 bg-slate-900 p-7"
          >
            <div className="mb-5 text-violet-400">{feature.icon}</div>

            <h3 className="mb-3 text-xl font-semibold">{feature.title}</h3>

            <p className="leading-7 text-slate-400">{feature.description}</p>
          </div>
        ))}
      </section>
    </main>
  );
}
