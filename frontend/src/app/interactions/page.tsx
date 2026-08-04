"use client";

import { motion } from "framer-motion";
import { Loader2, Plus, ShieldAlert, X } from "lucide-react";
import { useState } from "react";
import { api } from "@/lib/api";
import { DISCLAIMER } from "@/lib/utils";

export default function InteractionsPage() {
  const [drugIds, setDrugIds] = useState<string[]>(["", ""]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Awaited<ReturnType<typeof api.checkInteractions>> | null>(null);

  const handleCheck = async () => {
    const ids = drugIds.filter(Boolean);
    if (ids.length < 2) return;
    setLoading(true);
    try {
      const res = await api.checkInteractions(ids);
      setResult(res);
    } catch {
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <div className="flex items-center gap-3 mb-2">
          <ShieldAlert className="w-8 h-8 text-amber-500" />
          <h1 className="text-3xl font-bold">Поиск взаимодействий</h1>
        </div>
        <p className="text-slate-500 mb-8">Добавьте несколько препаратов для анализа возможных взаимодействий</p>

        <div className="glass-card space-y-3 mb-6">
          {drugIds.map((id, i) => (
            <div key={i} className="flex gap-2">
              <input
                value={id}
                onChange={(e) => {
                  const next = [...drugIds];
                  next[i] = e.target.value;
                  setDrugIds(next);
                }}
                placeholder={`ID препарата ${i + 1}`}
                className="flex-1 px-4 py-3 rounded-xl bg-slate-50/50 dark:bg-slate-800/50 border border-slate-200/50 dark:border-slate-700/50 focus:outline-none focus:ring-2 focus:ring-cyan-500/50"
              />
              {drugIds.length > 2 && (
                <button onClick={() => setDrugIds(drugIds.filter((_, j) => j !== i))} className="p-3 rounded-xl hover:bg-red-500/10">
                  <X className="w-5 h-5 text-red-500" />
                </button>
              )}
            </div>
          ))}
          <button onClick={() => setDrugIds([...drugIds, ""])} className="flex items-center gap-2 text-cyan-600 text-sm">
            <Plus className="w-4 h-4" /> Добавить препарат
          </button>
        </div>

        <button onClick={handleCheck} className="btn-primary w-full mb-8" disabled={loading}>
          {loading ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Проверить взаимодействия"}
        </button>

        {result && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-4">
            {result.ai_summary && (
              <div className="glass-card border-amber-500/20">
                <p>{result.ai_summary}</p>
              </div>
            )}
            {result.interactions.length === 0 ? (
              <div className="glass-card text-center py-8 text-emerald-600">
                Серьёзных взаимодействий не обнаружено
              </div>
            ) : (
              result.interactions.map((inter, i) => (
                <div key={i} className="glass-card">
                  <div className="flex items-center gap-2 mb-2">
                    <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                      inter.severity === "major" ? "bg-red-500/10 text-red-600" : "bg-amber-500/10 text-amber-600"
                    }`}>
                      {inter.severity}
                    </span>
                    <span className="font-medium">{inter.drug_a} + {inter.drug_b}</span>
                  </div>
                  <p className="text-sm text-slate-600 dark:text-slate-400">{inter.description}</p>
                </div>
              ))
            )}
            <p className="text-xs text-slate-500 text-center">{DISCLAIMER}</p>
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
