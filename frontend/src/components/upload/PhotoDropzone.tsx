"use client";

import { motion } from "framer-motion";
import { Camera, ImagePlus, Loader2, Upload } from "lucide-react";
import { useCallback, useState } from "react";
import { cn } from "@/lib/utils";

interface PhotoDropzoneProps {
  onUpload: (file: File) => void;
  loading?: boolean;
}

export function PhotoDropzone({ onUpload, loading }: PhotoDropzoneProps) {
  const [dragging, setDragging] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);

  const handleFile = useCallback(
    (file: File) => {
      if (!file.type.startsWith("image/")) return;
      setPreview(URL.createObjectURL(file));
      onUpload(file);
    },
    [onUpload]
  );

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile]
  );

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className={cn(
        "relative glass-card border-2 border-dashed cursor-pointer overflow-hidden",
        dragging ? "border-cyan-500 bg-cyan-500/5" : "border-slate-300/50 dark:border-slate-600/50",
        loading && "pointer-events-none opacity-70"
      )}
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      onClick={() => document.getElementById("file-input")?.click()}
    >
      <input
        id="file-input"
        type="file"
        accept="image/*"
        capture="environment"
        className="hidden"
        onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
      />

      <div className="flex flex-col items-center justify-center py-16 px-8 text-center min-h-[280px]">
        {loading ? (
          <>
            <Loader2 className="w-12 h-12 text-cyan-500 animate-spin mb-4" />
            <p className="text-lg font-medium">Анализируем фото...</p>
            <p className="text-sm text-slate-500 mt-2">OCR + CLIP + AI matching</p>
          </>
        ) : preview ? (
          <>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={preview} alt="Preview" className="max-h-48 rounded-xl mb-4 object-contain" />
            <p className="text-sm text-slate-500">Нажмите, чтобы загрузить другое фото</p>
          </>
        ) : (
          <>
            <div className="relative mb-6">
              <div className="absolute inset-0 bg-cyan-500/20 rounded-full blur-2xl animate-pulse-slow" />
              <div className="relative p-5 rounded-2xl bg-gradient-to-br from-cyan-500/10 to-blue-600/10">
                <Upload className="w-10 h-10 text-cyan-500" />
              </div>
            </div>
            <h3 className="text-xl font-semibold mb-2">Загрузите фото лекарства</h3>
            <p className="text-slate-500 dark:text-slate-400 mb-6 max-w-md">
              Упаковка, блистер, таблетка или флакон — перетащите или нажмите для выбора
            </p>
            <div className="flex gap-3">
              <span className="flex items-center gap-1.5 text-sm text-slate-500">
                <Camera className="w-4 h-4" /> Камера
              </span>
              <span className="flex items-center gap-1.5 text-sm text-slate-500">
                <ImagePlus className="w-4 h-4" /> Галерея
              </span>
            </div>
          </>
        )}
      </div>
    </motion.div>
  );
}
