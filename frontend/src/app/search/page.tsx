"use client";

import { motion } from "framer-motion";
import { Loader2, Search as SearchIcon } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { api, type SearchResponse } from "@/lib/api";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [searchType, setSearchType] = useState("");
  const [results, setResults] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    try {
      const res = await api.search(query, searchType || undefined);
      setResults(res);
    } catch {
      setResults(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold mb-2">Умный поиск</h1>
        <p className="text-slate-500 mb-8">По названию, производителю, МНН, NDC, RxNorm, ATC, штрихкоду</p>

        <form onSubmit={handleSearch} className="glass-card mb-8">
          <div className="flex gap-3">
            <div className="relative flex-1">
              <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Advil, Ibuprofen, NDC..."
                className="w-full pl-10 pr-4 py-3 rounded-xl bg-slate-50/50 dark:bg-slate-800/50 border border-slate-200/50 dark:border-slate-700/50 focus:outline-none focus:ring-2 focus:ring-cyan-500/50"
              />
            </div>
            <select
              value={searchType}
              onChange={(e) => setSearchType(e.target.value)}
              className="px-3 py-3 rounded-xl bg-slate-50/50 dark:bg-slate-800/50 border border-slate-200/50 dark:border-slate-700/50"
            >
              <option value="">Все</option>
              <option value="ndc">NDC</option>
              <option value="rxnorm">RxNorm</option>
              <option value="atc">ATC</option>
              <option value="barcode">Штрихкод</option>
            </select>
            <button type="submit" className="btn-primary" disabled={loading}>
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : "Найти"}
            </button>
          </div>
        </form>

        {results && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <p className="text-sm text-slate-500 mb-4">
              Найдено: {results.total} · {results.took_ms} мс
            </p>
            <div className="space-y-2">
              {results.results.map((r) => (
                <Link
                  key={r.id}
                  href={`/drug/${r.id}`}
                  className="block glass-card hover:shadow-2xl transition-all"
                >
                  <div className="flex justify-between items-center">
                    <div>
                      <h3 className="font-semibold">{r.trade_name}</h3>
                      <p className="text-sm text-slate-500">
                        {[r.inn, r.manufacturer, r.strength].filter(Boolean).join(" · ")}
                      </p>
                    </div>
                  </div>
                </Link>
              ))}
              {results.results.length === 0 && (
                <p className="text-center text-slate-500 py-8">Ничего не найдено</p>
              )}
            </div>
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
