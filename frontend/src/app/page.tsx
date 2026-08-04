"use client";

import { motion } from "framer-motion";
import { Brain, Search, Shield, Zap } from "lucide-react";
import { useState } from "react";
import { PhotoDropzone } from "@/components/upload/PhotoDropzone";
import { IdentifyResult } from "@/components/drug/IdentifyResult";
import { api, type IdentifyResponse } from "@/lib/api";
import { DISCLAIMER } from "@/lib/utils";

const features = [
  { icon: Brain, title: "AI Vision", desc: "YOLO + OCR + CLIP + VLM" },
  { icon: Search, title: "Умный поиск", desc: "RxNorm, NDC, ATC, штрихкод" },
  { icon: Shield, title: "Официальные данные", desc: "DailyMed, openFDA, RxNorm" },
  { icon: Zap, title: "Быстрый поиск", desc: "< 300 мс локальный индекс" },
];

export default function HomePage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<IdentifyResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleUpload = async (file: File) => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await api.identify(file);
      setResult(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка распознавания");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen">
      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-cyan-500/5 to-transparent pointer-events-none" />
        <div className="max-w-4xl mx-auto px-4 py-20 text-center">
          <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <h1 className="text-5xl sm:text-6xl font-bold mb-6 tracking-tight">
              Определите лекарство
              <br />
              <span className="gradient-text">по фотографии</span>
            </h1>
            <p className="text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto mb-12">
              MedVision AI распознаёт упаковку, блистер, таблетку или флакон и показывает полную информацию из официальных баз данных
            </p>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
            <PhotoDropzone onUpload={handleUpload} loading={loading} />
          </motion.div>

          {error && (
            <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-4 text-red-500">
              {error}
            </motion.p>
          )}

          {result && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-8 text-left">
              <IdentifyResult result={result} />
            </motion.div>
          )}
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-4 py-16">
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {features.map(({ icon: Icon, title, desc }, i) => (
            <motion.div
              key={title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              viewport={{ once: true }}
              className="glass-card text-center"
            >
              <div className="inline-flex p-3 rounded-xl bg-cyan-500/10 mb-3">
                <Icon className="w-6 h-6 text-cyan-500" />
              </div>
              <h3 className="font-semibold mb-1">{title}</h3>
              <p className="text-sm text-slate-500">{desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Disclaimer */}
      <footer className="border-t border-slate-200/50 dark:border-slate-800/50 py-8 text-center">
        <p className="text-sm text-slate-500 max-w-xl mx-auto px-4">{DISCLAIMER}</p>
      </footer>
    </div>
  );
}
