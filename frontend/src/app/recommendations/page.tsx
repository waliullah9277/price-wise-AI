"use client";

import { FormEvent, useState } from "react";
import { Sparkles } from "lucide-react";

import Navbar from "@/components/Navbar";
import LaptopCard from "@/components/LaptopCard";

import { apiGet, RecommendationResponse } from "@/lib/api";

export default function RecommendationsPage() {
  const [budget, setBudget] = useState("40000");
  const [ram, setRam] = useState("8");
  const [storage, setStorage] = useState("256");
  const [brand, setBrand] = useState("");
  const [processor, setProcessor] = useState("");
  const [condition, setCondition] = useState("");

  const [result, setResult] = useState<RecommendationResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleRecommend(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    const params = new URLSearchParams({
      budget,
      min_ram_gb: ram,
      min_storage_gb: storage,
      limit: "10",
    });

    if (brand.trim()) {
      params.set("preferred_brand", brand.trim());
    }

    if (processor.trim()) {
      params.set("preferred_processor", processor.trim());
    }

    if (condition) {
      params.set("condition", condition);
    }

    try {
      const data = await apiGet<RecommendationResponse>(
        `/api/v1/recommendations?${params.toString()}`,
      );

      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Recommendation request failed",
      );
    } finally {
      setLoading(false);
    }
  }

  const inputClass =
    "w-full rounded-lg border border-slate-700 bg-slate-800 p-3 text-white outline-none focus:border-violet-500";

  return (
    <main className="min-h-screen bg-slate-950 text-white">
      <Navbar />

      <section className="mx-auto max-w-7xl px-5 py-12">
        <div className="mb-9 text-center">
          <Sparkles size={38} className="mx-auto mb-4 text-violet-400" />

          <h1 className="text-3xl font-bold md:text-4xl">
            Smart Laptop Recommendations
          </h1>

          <p className="mt-3 text-slate-400">
            Find suitable laptops based on your budget and preferences.
          </p>
        </div>

        <div className="mx-auto max-w-3xl rounded-2xl border border-white/10 bg-slate-900 p-6 md:p-8">
          <form
            onSubmit={handleRecommend}
            className="grid gap-5 md:grid-cols-2"
          >
            <div>
              <label className="mb-2 block text-sm">Maximum Budget (BDT)</label>

              <input
                type="number"
                min="1"
                required
                value={budget}
                onChange={(e) => setBudget(e.target.value)}
                className={inputClass}
              />
            </div>

            <div>
              <label className="mb-2 block text-sm">Minimum RAM</label>

              <select
                value={ram}
                onChange={(e) => setRam(e.target.value)}
                className={inputClass}
              >
                <option value="4">4GB</option>
                <option value="8">8GB</option>
                <option value="16">16GB</option>
                <option value="32">32GB</option>
              </select>
            </div>

            <div>
              <label className="mb-2 block text-sm">Minimum Storage</label>

              <select
                value={storage}
                onChange={(e) => setStorage(e.target.value)}
                className={inputClass}
              >
                <option value="128">128GB</option>
                <option value="256">256GB</option>
                <option value="512">512GB</option>
                <option value="1024">1TB</option>
              </select>
            </div>

            <div>
              <label className="mb-2 block text-sm">Preferred Brand</label>

              <select
                value={brand}
                onChange={(e) => setBrand(e.target.value)}
                className={inputClass}
              >
                <option value="">Any Brand</option>
                <option value="Dell">Dell</option>
                <option value="HP">HP</option>
                <option value="Lenovo">Lenovo</option>
                <option value="Asus">Asus</option>
                <option value="Acer">Acer</option>
              </select>
            </div>

            <div>
              <label className="mb-2 block text-sm">Preferred Processor</label>

              <input
                value={processor}
                onChange={(e) => setProcessor(e.target.value)}
                placeholder="i5, i7, Ryzen..."
                className={inputClass}
              />
            </div>

            <div>
              <label className="mb-2 block text-sm">Condition</label>

              <select
                value={condition}
                onChange={(e) => setCondition(e.target.value)}
                className={inputClass}
              >
                <option value="">Any Condition</option>
                <option value="excellent">Excellent</option>
                <option value="good">Good</option>
                <option value="fair">Fair</option>
              </select>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="flex items-center justify-center gap-2 rounded-xl bg-violet-600 p-4 font-semibold hover:bg-violet-500 disabled:opacity-50 md:col-span-2"
            >
              <Sparkles size={18} />
              {loading ? "Finding Laptops..." : "Get Smart Recommendations"}
            </button>
          </form>
        </div>

        {error && (
          <p className="mx-auto mt-7 max-w-3xl rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-300">
            {error}
          </p>
        )}

        {result && (
          <section className="mt-14">
            <div className="mb-6 flex items-center justify-between">
              <h2 className="text-2xl font-bold">Recommended Laptops</h2>
              <span className="text-slate-400">
                {result.total_recommended} results
              </span>
            </div>

            {result.results.length === 0 ? (
              <p className="rounded-xl border border-white/10 p-8 text-center text-slate-400">
                No laptops match your requirements. Try a higher budget or lower
                minimum specs.
              </p>
            ) : (
              <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
                {result.results.map((item) => (
                  <div key={item.laptop.id}>
                    <LaptopCard
                      laptop={item.laptop}
                      matchScore={item.match_score}
                    />

                    <div className="mt-2 rounded-lg border border-white/10 bg-slate-900 p-3">
                      {item.reasons.map((reason) => (
                        <p key={reason} className="mb-1 text-xs text-slate-400">
                          ✓ {reason}
                        </p>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}

            <p className="mt-5 text-xs text-slate-500">
              Match scores are ranking scores based on similarity and
              specifications, not prediction probabilities.
            </p>
          </section>
        )}
      </section>
    </main>
  );
}
