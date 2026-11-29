"use client";

import { FormEvent, useEffect, useState } from "react";
import { Search, SlidersHorizontal } from "lucide-react";

import Navbar from "@/components/Navbar";
import LaptopCard from "@/components/LaptopCard";
import { apiGet, Laptop } from "@/lib/api";

type Filters = {
  search: string;
  brand: string;
  condition: string;
  max_price: string;
};

const initialFilters: Filters = {
  search: "",
  brand: "",
  condition: "",
  max_price: "",
};

export default function MarketplacePage() {
  const [filters, setFilters] = useState(initialFilters);
  const [applied, setApplied] = useState(initialFilters);

  const [laptops, setLaptops] = useState<Laptop[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams();

    if (applied.search.trim()) {
      params.set("search", applied.search.trim());
    }

    if (applied.brand) {
      params.set("brand", applied.brand);
    }

    if (applied.condition) {
      params.set("condition", applied.condition);
    }

    if (applied.max_price) {
      params.set("max_price", applied.max_price);
    }

    params.set("limit", "50");

    setLoading(true);
    setError("");

    apiGet<Laptop[]>(`/api/v1/laptops?${params.toString()}`, controller.signal)
      .then(setLaptops)
      .catch((err) => {
        if (!controller.signal.aborted) {
          setError(err.message);
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => controller.abort();
  }, [applied]);

  function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setApplied({ ...filters });
  }

  return (
    <main className="min-h-screen bg-slate-950 text-white">
      <Navbar />

      <section className="mx-auto max-w-7xl px-5 py-12">
        <div className="mb-9">
          <p className="text-sm font-semibold text-violet-400">
            PRICEWISE MARKETPLACE
          </p>
          <h1 className="mt-2 text-3xl font-bold md:text-4xl">
            Explore Reconditioned Laptops
          </h1>
          <p className="mt-3 text-slate-400">
            Search and compare available laptop listings.
          </p>
        </div>

        <div className="grid gap-8 lg:grid-cols-[260px_1fr]">
          {/* Filters */}
          <aside className="h-fit rounded-2xl border border-white/10 bg-slate-900 p-5">
            <div className="mb-5 flex items-center gap-2">
              <SlidersHorizontal size={20} />
              <h2 className="font-semibold">Filters</h2>
            </div>

            <form onSubmit={handleSearch} className="space-y-5">
              <div>
                <label className="mb-2 block text-sm">Search Laptop</label>
                <input
                  value={filters.search}
                  onChange={(e) =>
                    setFilters({
                      ...filters,
                      search: e.target.value,
                    })
                  }
                  placeholder="Dell Latitude, i5..."
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3 text-sm outline-none focus:border-violet-500"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm">Brand</label>
                <select
                  value={filters.brand}
                  onChange={(e) =>
                    setFilters({
                      ...filters,
                      brand: e.target.value,
                    })
                  }
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
                >
                  <option value="">All Brands</option>
                  <option value="Dell">Dell</option>
                  <option value="HP">HP</option>
                  <option value="Lenovo">Lenovo</option>
                  <option value="Asus">Asus</option>
                  <option value="Acer">Acer</option>
                </select>
              </div>

              <div>
                <label className="mb-2 block text-sm">Condition</label>
                <select
                  value={filters.condition}
                  onChange={(e) =>
                    setFilters({
                      ...filters,
                      condition: e.target.value,
                    })
                  }
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
                >
                  <option value="">All Conditions</option>
                  <option value="excellent">Excellent</option>
                  <option value="good">Good</option>
                  <option value="fair">Fair</option>
                </select>
              </div>

              <div>
                <label className="mb-2 block text-sm">
                  Maximum Price (BDT)
                </label>
                <input
                  type="number"
                  min="0"
                  value={filters.max_price}
                  onChange={(e) =>
                    setFilters({
                      ...filters,
                      max_price: e.target.value,
                    })
                  }
                  placeholder="40000"
                  className="w-full rounded-lg border border-slate-700 bg-slate-800 p-3"
                />
              </div>

              <button
                type="submit"
                className="flex w-full items-center justify-center gap-2 rounded-lg bg-violet-600 p-3 font-semibold hover:bg-violet-500"
              >
                <Search size={17} />
                Apply Filters
              </button>

              <button
                type="button"
                onClick={() => {
                  setFilters({ ...initialFilters });
                  setApplied({ ...initialFilters });
                }}
                className="w-full text-sm text-slate-400 hover:text-white"
              >
                Clear Filters
              </button>
            </form>
          </aside>

          {/* Product results */}
          <div>
            <div className="mb-5 flex items-center justify-between">
              <h2 className="text-lg font-semibold">Available Laptops</h2>
              {!loading && (
                <span className="text-sm text-slate-400">
                  {laptops.length} shown
                </span>
              )}
            </div>

            {loading ? (
              <p className="text-slate-400">Loading laptops...</p>
            ) : error ? (
              <p className="rounded-xl border border-red-500/30 bg-red-500/10 p-5 text-red-300">
                {error}
              </p>
            ) : laptops.length === 0 ? (
              <div className="rounded-xl border border-white/10 p-12 text-center text-slate-400">
                No matching laptops found.
              </div>
            ) : (
              <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
                {laptops.map((laptop) => (
                  <LaptopCard key={laptop.id} laptop={laptop} />
                ))}
              </div>
            )}
          </div>
        </div>
      </section>
    </main>
  );
}
