"use client";

import { useEffect, useState } from "react";

export default function Home() {
  const [apiStatus, setApiStatus] = useState("Checking...");

  useEffect(() => {
    const controller = new AbortController();
    const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

    fetch(`${apiUrl}/api/v1/health`, {
      signal: controller.signal,
    })
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend unavailable");
        }
        return response.json();
      })
      .then((data) => {
        setApiStatus(data.status === "ok" ? "Connected" : "Unavailable");
      })
      .catch((error) => {
        if (error.name !== "AbortError") {
          setApiStatus("Disconnected");
        }
      });

    return () => controller.abort();
  }, []);

  const features = [
    "AI Laptop Price Prediction",
    "Smart Laptop Recommendation",
    "Multi-Vendor Marketplace",
  ];

  return (
    <main className="min-h-screen bg-slate-950 text-white">
      <div className="mx-auto max-w-5xl px-6 py-20">
        <p className="mb-4 font-semibold text-violet-400">
          AI-Powered Laptop Marketplace
        </p>

        <h1 className="text-5xl font-bold">Welcome to PriceWise AI</h1>

        <p className="mt-5 max-w-2xl text-slate-400">
          A smart marketplace for reconditioned laptops, powered by Machine
          Learning.
        </p>

        <div className="mt-8 rounded-xl border border-slate-700 p-5">
          <h2 className="font-semibold">System Status</h2>

          <p className="mt-2 text-slate-300">Python Backend: {apiStatus}</p>
        </div>

        <div className="mt-10 grid gap-4 md:grid-cols-3">
          {features.map((feature) => (
            <div
              key={feature}
              className="rounded-xl border border-slate-700 bg-slate-900 p-6"
            >
              <h3 className="font-semibold">{feature}</h3>
              <p className="mt-2 text-sm text-slate-400">Coming Soon</p>
            </div>
          ))}
        </div>
      </div>
    </main>
  );
}
