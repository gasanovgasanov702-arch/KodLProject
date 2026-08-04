"use client";

import { motion } from "framer-motion";
import { Loader2 } from "lucide-react";
import { useEffect, useState } from "react";
import { api, type Drug } from "@/lib/api";
import { IdentifyResult } from "@/components/drug/IdentifyResult";
import { useParams } from "next/navigation";

export default function DrugPage() {
  const params = useParams();
  const id = params.id as string;
  const [drug, setDrug] = useState<Drug | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getDrug(id)
      .then(setDrug)
      .catch(() => setDrug(null))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <Loader2 className="w-8 h-8 animate-spin text-cyan-500" />
      </div>
    );
  }

  if (!drug) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12 text-center text-slate-500">
        Препарат не найден
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <IdentifyResult
          result={{
            status: "identified",
            confidence: 1,
            drug,
            ai_recommendation: {
              summary: `Это лекарство «${drug.trade_name}»${drug.inn ? ` (${drug.inn})` : ""}.`,
              disclaimer: "Информация носит справочный характер и не заменяет консультацию врача.",
            },
          }}
        />
      </motion.div>
    </div>
  );
}
