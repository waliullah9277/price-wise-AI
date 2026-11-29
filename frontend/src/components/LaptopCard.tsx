/* eslint-disable @next/next/no-img-element */
import Link from "next/link";
import { ArrowUpRight, Cpu, HardDrive, MemoryStick } from "lucide-react";

import { Laptop, formatPrice, getImageUrl } from "@/lib/api";

interface LaptopCardProps {
  laptop: Laptop;
  matchScore?: number;
}

export default function LaptopCard({ laptop, matchScore }: LaptopCardProps) {
  const imageUrl = getImageUrl(laptop.image_url);

  return (
    <div className="overflow-hidden rounded-2xl border border-white/10 bg-slate-900 transition hover:border-violet-500/60">
      <div className="relative flex h-52 items-center justify-center bg-slate-800">
        {imageUrl ? (
          <img
            src={imageUrl}
            alt={laptop.title}
            className="h-full w-full object-cover"
          />
        ) : (
          <HardDrive size={64} className="text-slate-500" />
        )}

        <span className="absolute left-3 top-3 rounded-full bg-slate-950/90 px-3 py-1 text-xs capitalize text-white">
          {laptop.condition}
        </span>

        {matchScore !== undefined && (
          <span className="absolute right-3 top-3 rounded-full bg-emerald-600 px-3 py-1 text-xs font-semibold text-white">
            {matchScore.toFixed(1)}% Match
          </span>
        )}
      </div>

      <div className="space-y-4 p-5">
        <div>
          <p className="mb-1 text-xs text-violet-400">{laptop.brand}</p>

          <h3 className="line-clamp-2 min-h-12 text-lg font-semibold text-white">
            {laptop.title}
          </h3>
        </div>

        <div className="space-y-2 text-sm text-slate-400">
          <p className="flex items-center gap-2">
            <Cpu size={16} />
            {laptop.processor}
          </p>

          <p className="flex items-center gap-2">
            <MemoryStick size={16} />
            {laptop.ram_gb}GB RAM
          </p>

          <p className="flex items-center gap-2">
            <HardDrive size={16} />
            {laptop.storage_gb}GB Storage
          </p>
        </div>

        <div className="flex items-center justify-between border-t border-white/10 pt-4">
          <span className="text-xl font-bold text-white">
            {formatPrice(laptop.asking_price)}
          </span>

          <Link
            href={`/marketplace/${laptop.id}`}
            className="flex items-center gap-1 rounded-lg bg-violet-600 px-3 py-2 text-sm font-medium text-white hover:bg-violet-500"
          >
            Details
            <ArrowUpRight size={15} />
          </Link>
        </div>
      </div>
    </div>
  );
}
