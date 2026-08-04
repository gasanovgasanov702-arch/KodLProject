"use client";

import { motion } from "framer-motion";
import { Heart } from "lucide-react";
import Link from "next/link";

export default function FavoritesPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <div className="flex items-center gap-3 mb-8">
          <Heart className="w-8 h-8 text-red-400" />
          <h1 className="text-3xl font-bold">Избранное</h1>
        </div>

        <div className="glass-card text-center py-12 text-slate-500">
          <p className="mb-4">Сохраняйте препараты в избранное для быстрого доступа</p>
          <Link href="/search" className="btn-primary inline-block">Найти препарат</Link>
        </div>
      </motion.div>
    </div>
  );
}
