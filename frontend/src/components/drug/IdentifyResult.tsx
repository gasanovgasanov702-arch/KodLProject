"use client";

import { motion } from "framer-motion";
import { AlertTriangle, CheckCircle2, Sparkles } from "lucide-react";
import type { Drug, IdentifyResponse } from "@/lib/api";
import { DISCLAIMER, cn } from "@/lib/utils";

interface IdentifyResultProps {
  result: IdentifyResponse;
}

export function IdentifyResult({ result }: IdentifyResultProps) {
  if (result.status === "retake") {
    return (
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card border-amber-500/30">
        <div className="flex items-start gap-3">
          <AlertTriangle className="w-6 h-6 text-amber-500 shrink-0 mt-0.5" />
          <div>
            <h3 className="font-semibold text-lg mb-2">Улучшите качество фото</h3>
            <ul className="space-y-1 text-slate-600 dark:text-slate-400">
              {result.quality_tips?.map((tip, i) => (
                <li key={i}>• {tip}</li>
              ))}
            </ul>
          </div>
        </div>
      </motion.div>
    );
  }

  if (result.status === "not_found") {
    return (
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card text-center py-8">
        <p className="text-lg font-medium mb-2">Препарат не найден</p>
        <p className="text-slate-500">Попробуйте другое фото или воспользуйтесь поиском</p>
      </motion.div>
    );
  }

  const drug = result.drug!;
  const confidence = result.confidence ?? 0;

  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card">
        <div className="flex flex-col md:flex-row gap-6">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-4">
              <CheckCircle2 className="w-6 h-6 text-emerald-500" />
              <span className={cn(
                "px-3 py-1 rounded-full text-sm font-medium",
                confidence >= 0.8 ? "bg-emerald-500/10 text-emerald-600" : "bg-amber-500/10 text-amber-600"
              )}>
                {Math.round(confidence * 100)}% совпадение
              </span>
            </div>
            <h2 className="text-3xl font-bold mb-1">{drug.trade_name}</h2>
            {drug.inn && <p className="text-lg text-slate-500 mb-4">МНН: {drug.inn}</p>}
            <DrugMetaGrid drug={drug} />
          </div>
        </div>
      </motion.div>

      {result.candidates && result.candidates.length > 1 && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.2 }} className="glass-card">
          <h3 className="font-semibold mb-3">Другие варианты</h3>
          <div className="grid gap-2">
            {result.candidates.slice(1).map((c) => (
              <div key={c.drug_id} className="flex justify-between items-center p-3 rounded-xl bg-slate-50/50 dark:bg-slate-800/30">
                <span>{c.trade_name}</span>
                <span className="text-sm text-slate-500">{Math.round(c.confidence * 100)}%</span>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {result.ai_recommendation && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }} className="glass-card border-cyan-500/20">
          <div className="flex items-center gap-2 mb-3">
            <Sparkles className="w-5 h-5 text-cyan-500" />
            <h3 className="font-semibold">ИИ рекомендация</h3>
          </div>
          <p className="mb-2">{result.ai_recommendation.summary}</p>
          {result.ai_recommendation.usual_use && <p className="text-slate-600 dark:text-slate-400 mb-2">{result.ai_recommendation.usual_use}</p>}
          {result.ai_recommendation.caution && <p className="text-amber-600 dark:text-amber-400 mb-4">{result.ai_recommendation.caution}</p>}
          <p className="text-xs text-slate-500 border-t border-slate-200/50 dark:border-slate-700/50 pt-3">{DISCLAIMER}</p>
        </motion.div>
      )}

      {drug.instructions && <InstructionTabs instructions={drug.instructions} />}
    </div>
  );
}

function DrugMetaGrid({ drug }: { drug: Drug }) {
  const fields = [
    ["Производитель", drug.manufacturer],
    ["Страна", drug.country],
    ["Форма выпуска", drug.dosage_form],
    ["Дозировка", drug.strength],
    ["Путь введения", drug.route],
    ["ATC", drug.atc_class],
    ["Цвет", drug.color],
    ["Гравировка", drug.imprint],
  ].filter(([, v]) => v);

  return (
    <div className="grid grid-cols-2 gap-3 mt-4">
      {fields.map(([label, value]) => (
        <div key={label as string} className="p-3 rounded-xl bg-slate-50/50 dark:bg-slate-800/30">
          <p className="text-xs text-slate-500 mb-0.5">{label}</p>
          <p className="font-medium text-sm">{value}</p>
        </div>
      ))}
      {drug.identifiers && drug.identifiers.length > 0 && (
        <div className="col-span-2 p-3 rounded-xl bg-slate-50/50 dark:bg-slate-800/30">
          <p className="text-xs text-slate-500 mb-1">Идентификаторы</p>
          <div className="flex flex-wrap gap-2">
            {drug.identifiers.map((id) => (
              <span key={id.value} className="px-2 py-0.5 rounded-md bg-cyan-500/10 text-cyan-700 dark:text-cyan-300 text-xs font-mono">
                {id.identifier_type.toUpperCase()}: {id.value}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

const INSTRUCTION_SECTIONS = [
  ["indications", "Показания"],
  ["contraindications", "Противопоказания"],
  ["side_effects", "Побочные эффекты"],
  ["how_to_take", "Как принимать"],
  ["drug_interactions", "Взаимодействия"],
  ["pregnancy", "Беременность"],
  ["overdose", "Передозировка"],
  ["storage", "Хранение"],
] as const;

function InstructionTabs({ instructions }: { instructions: Record<string, string | undefined> }) {
  const available = INSTRUCTION_SECTIONS.filter(([key]) => instructions[key]);
  if (available.length === 0) return null;

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.4 }} className="glass-card">
      <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
        <span className="text-slate-400">════</span> Инструкция <span className="text-slate-400">════</span>
      </h3>
      <div className="space-y-4">
        {available.map(([key, label]) => (
          <div key={key}>
            <h4 className="font-semibold text-cyan-600 dark:text-cyan-400 mb-1">{label}</h4>
            <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">{instructions[key]}</p>
          </div>
        ))}
      </div>
    </motion.div>
  );
}
