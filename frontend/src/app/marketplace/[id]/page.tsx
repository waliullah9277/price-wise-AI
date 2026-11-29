"use client";

/* eslint-disable @next/next/no-img-element */

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, Cpu, HardDrive, Laptop2, MemoryStick } from "lucide-react";

import Navbar from "@/components/Navbar";
import { apiGet, Laptop, formatPrice, getImageUrl } from "@/lib/api";

export default function LaptopDetailsPage() {
  const { id } = useParams<{ id: string }>();

  const [laptop, setLaptop] = useState<Laptop | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    setLoading(true);
    setError("");

    apiGet<Laptop>(`/api/v1/laptops/${id}`, controller.signal)
      .then(setLaptop)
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
  }, [id]);

  const imageUrl = laptop ? getImageUrl(laptop.image_url) : null;

  return (
    <main className="min-h-screen bg-slate-950 text-white">
      <Navbar />

      <section className="mx-auto max-w-6xl px-5 py-12">
        <Link
          href="/marketplace"
          className="mb-8 inline-flex items-center gap-2 text-slate-400 hover:text-white"
        >
          <ArrowLeft size={17} />
          Back to Marketplace
        </Link>

        {loading ? (
          <p>Loading laptop details...</p>
        ) : error || !laptop ? (
          <p className="text-red-400">{error || "Laptop not found"}</p>
        ) : (
          <div className="grid gap-10 md:grid-cols-2">
            <div className="flex min-h-80 items-center justify-center overflow-hidden rounded-2xl bg-slate-800">
              {imageUrl ? (
                <img
                  src={imageUrl}
                  alt={laptop.title}
                  className="h-full max-h-[450px] w-full object-contain"
                />
              ) : (
                <Laptop2 size={100} className="text-slate-600" />
              )}
            </div>

            <div>
              <p className="text-violet-400">{laptop.brand}</p>

              <h1 className="mt-2 text-3xl font-bold">{laptop.title}</h1>

              <p className="mt-3 capitalize text-slate-400">
                Condition: {laptop.condition}
              </p>

              <p className="my-7 text-4xl font-bold text-violet-400">
                {formatPrice(laptop.asking_price)}
              </p>

              <div className="space-y-4 rounded-2xl border border-white/10 bg-slate-900 p-6">
                <p className="flex items-center gap-3">
                  <Cpu size={20} />
                  {laptop.processor}
                </p>
                <p className="flex items-center gap-3">
                  <MemoryStick size={20} />
                  {laptop.ram_gb}GB RAM
                </p>
                <p className="flex items-center gap-3">
                  <HardDrive size={20} />
                  {laptop.storage_gb}GB Storage
                </p>
                <p>
                  <span className="text-slate-400">GPU: </span>
                  {laptop.gpu || "Not specified"}
                </p>
                <p>
                  <span className="text-slate-400">Stock: </span>
                  {laptop.stock} available
                </p>
              </div>

              {laptop.description && (
                <div className="mt-7">
                  <h2 className="mb-2 text-xl font-semibold">Description</h2>
                  <p className="leading-7 text-slate-400">
                    {laptop.description}
                  </p>
                </div>
              )}
            </div>
          </div>
        )}
      </section>
    </main>
  );
}
