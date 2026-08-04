"use client";

import { motion } from "framer-motion";
import { GitCompare, Loader2 } from "lucide-react";
import { useState } from "react";
import { api } from "@/lib/api";

export default function ComparePage() {
  const [idA, setIdA] = useState("");
  const [idB, setIdB] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Awaited<ReturnType<typeof api.compare>> | null>(null);

  const handleCompare = async () => {
    if (!idA || !idB) return;
    setLoading(true);
    try {
      const res = await api.compare(idA, idB);
      setResult(res);
    } catch {
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  const fieldLabels: Record<string, string> = {
    trade_name: "Название",
    inn: "МНН",
    manufacturer: "Производитель",
    country: "Страна",
    dosage_form: "Форма",
    strength: "Дозировка",
    route: "Путь введения",
    atc_class: "ATC",
    color: "Цвет",
    imprint: "Гравировка",
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <div className="flex items-center gap-3 mb-8">
          <GitCompare className="w-8 h-8 text-cyan-500" />
          <h1 className="text-3xl font-bold">Сравнение препаратов</h1>
        </div>

        <div className="glass-card grid sm:grid-cols-2 gap-4 mb-6">
          <input
            value={idA}
            onChange={(e) => setIdA(e.target.value)}
            placeholder="ID первого препарата"
            className="px-4 py-3 rounded-xl bg-slate-50/50 dark:bg-slate-800/50 border border-slate-200/50 dark:border-slate-700/50 focus:outline-none focus:ring-2 focus:ring-cyan-500/50"
          />
          <input
            value={idB}
            onChange={(e) => setIdB(e.target.value)}
            placeholder="ID второго препарата"
            className="px-4 py-3 rounded-xl bg-slate-50/50 dark:bg-slate-800/50 border border-slate-200/50 dark:border-slate-700/50 focus:outline-none focus:ring-2 focus:ring-cyan-500/50"
          />
        </div>

        <button onClick={handleCompare} className="btn-primary w-full mb-8" disabled={loading}>
          {loading ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Сравнить"}
        </button>

        {result && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass-card overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200/50 dark:border-slate-700/50">
                  <th className="text-left py-3 px-4 font-medium text-slate-500">Параметр</th>
                  <th className="text-left py-3 px-4 font-medium">{result.drug_a.trade_name}</th>
                  <th className="text-left py-3 px-4 font-medium">{result.drug_b.trade_name}</th>
                </tr>
              </thead>
              <tbody>
                {result.fields.map((f) => (
                  <tr
                    key={f.field}
                    className={`border-b border-slate-100/50 dark:border-slate-800/50 ${f.is_different ? "bg-cyan-500/5" : ""}`}
                  >
                    <td className="py-3 px-4 text-slate-500">{fieldLabels[f.field] || f.field}</td>
                    <td className="py-3 px-4">{f.value_a || "—"}</td>
                    <td className="py-3 px-4">{f.value_b || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
