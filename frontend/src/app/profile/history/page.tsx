"use client";

import { motion } from "framer-motion";
import { History, Loader2 } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

export default function HistoryPage() {
  const [history, setHistory] = useState<unknown[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getHistory()
      .then(setHistory)
      .catch(() => setHistory([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <div className="flex items-center gap-3 mb-8">
          <History className="w-8 h-8 text-cyan-500" />
          <h1 className="text-3xl font-bold">История распознаваний</h1>
        </div>

        {loading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="w-8 h-8 animate-spin text-cyan-500" />
          </div>
        ) : history.length === 0 ? (
          <div className="glass-card text-center py-12 text-slate-500">
            <p className="mb-4">История пуста</p>
            <Link href="/" className="btn-primary inline-block">Распознать лекарство</Link>
          </div>
        ) : (
          <div className="space-y-2">
            {(history as { id: string; drug?: { trade_name: string }; confidence?: number; created_at: string; drug_id?: string }[]).map((item) => (
              <Link
                key={item.id}
                href={item.drug_id ? `/drug/${item.drug_id}` : "#"}
                className="block glass-card hover:shadow-2xl transition-all"
              >
                <div className="flex justify-between">
                  <span className="font-medium">{item.drug?.trade_name || "Не определено"}</span>
                  {item.confidence && (
                    <span className="text-sm text-slate-500">{Math.round(item.confidence * 100)}%</span>
                  )}
                </div>
                <p className="text-xs text-slate-400 mt-1">
                  {new Date(item.created_at).toLocaleString("ru-RU")}
                </p>
              </Link>
            ))}
          </div>
        )}
      </motion.div>
    </div>
  );
}
