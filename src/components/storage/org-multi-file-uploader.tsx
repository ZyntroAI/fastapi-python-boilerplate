// src/components/storage/org-multi-file-uploader.tsx
"use client";

import { useState, useRef, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { toast } from "sonner";
import { uploadOrgFile, type UploadResult } from "@/lib/storage/resumable-upload";
import { Loader2, Upload, CheckCircle2, X, FileText, Link2 } from "lucide-react";

interface QueuedFile {
  id: string;
  file: File;
  progress: number;
  status: "queued" | "uploading" | "success" | "error";
  errorMessage?: string;
  result?: UploadResult;
  abortController?: AbortController;
}

interface OrgMultiFileUploaderProps {
  orgId: string;
  folder?: string;
  bucket?: string;
  accept?: string;
  maxSizeMB?: number;
  maxFiles?: number;
  onAllUploadComplete?: (results: UploadResult[]) => void;
  onSingleUploadComplete?: (result: UploadResult) => void;
}

export function OrgMultiFileUploader({
  orgId,
  folder = "uploads",
  bucket = "org-files",
  accept = "image/*,application/pdf",
  maxSizeMB = 100,
  maxFiles = 10,
  onAllUploadComplete,
  onSingleUploadComplete,
}: OrgMultiFileUploaderProps) {
  const [queue, setQueue] = useState<QueuedFile[]>([]);
  const [isDragOver, setIsDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const maxBytes = maxSizeMB * 1024 * 1024;

  const generateFileId = () => `${Date.now()}-${Math.random().toString(36).slice(2,9)}`;

  const addFilesToQueue = useCallback((files: FileList | File[]) => {
    const incomingFiles = Array.from(files);
    setQueue((prev) => {
      const currentCount = prev.length;
      const availableSlots = maxFiles - currentCount;
      if (availableSlots <= 0) {
        toast.error(`สามารถอัปโหลดได้สูงสุด ${maxFiles} ไฟล์เท่านั้น`);
        return prev;
      }

      const newQueuedFiles: QueuedFile[] = [];
      for (const f of incomingFiles.slice(0, availableSlots)) {
        if (f.size > maxBytes) {
          toast.error(`ไฟล์ ${f.name} มีขนาดเกิน ${maxSizeMB} MB`);
          continue;
        }
        newQueuedFiles.push({
          id: generateFileId(),
          file: f,
          progress: 0,
          status: "queued",
        });
      }
      return [...prev, ...newQueuedFiles];
    });
  }, [maxBytes, maxFiles, maxSizeMB]);

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files) return;
    addFilesToQueue(e.target.files);
    if (inputRef.current) inputRef.current.value = "";
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = () => setIsDragOver(false);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files) addFilesToQueue(e.dataTransfer.files);
  };

  const startUploadAll = async () => {
    const queuedItems = queue.filter((item) => item.status === "queued");
    const finalResults: UploadResult[] = [];

    for (const item of queuedItems) {
      const abortController = new AbortController();
      setQueue((prev) => prev.map((q) =>
        q.id === item.id
          ? { ...q, status: "uploading", abortController }
          : q
      ));

      try {
        const uploadResult = await uploadOrgFile({
          bucket,
          orgId,
          folder,
          file: item.file,
          signal: abortController.signal,
          onProgress: (pct) => {
            setQueue((prev) => prev.map((q) =>
              q.id === item.id ? { ...q, progress: pct } : q
            ));
          },
        });
        finalResults.push(uploadResult);
        onSingleUploadComplete?.(uploadResult);
        setQueue((prev) => prev.map((q) =>
          q.id === item.id ? { ...q, status: "success", result: uploadResult } : q
        ));
      } catch (err) {
        const msg = err instanceof Error ? err.message : "Upload failed";
        setQueue((prev) => prev.map((q) =>
          q.id === item.id ? { ...q, status: "error", errorMessage: msg } : q
        ));
      }
    }
    onAllUploadComplete?.(finalResults);
  };

  const cancelSingleUpload = (fileId: string) => {
    const target = queue.find((q) => q.id === fileId);
    target?.abortController?.abort();
    setQueue((prev) => prev.filter((q) => q.id !== fileId));
  };

  const clearAllCompleted = () => {
    setQueue((prev) => prev.filter((q) => q.status !== "success" && q.status !== "error"));
  };

  const hasUploading = queue.some((q) => q.status === "uploading");
  const hasQueued = queue.some((q) => q.status === "queued");

  return (
    <div className="w-full max-w-md space-y-4 rounded-lg border p-4">
      {/* Drag & Drop Zone */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        className={`cursor-pointer rounded-md border-2 border-dashed p-6 text-center transition-colors ${
          isDragOver ? "border-primary bg-primary/5" : "border-muted-foreground/30"
        }`}
      >
        <Upload className="mx-auto h-8 w-8 text-muted-foreground" />
        <p className="mt-2 text-sm font-medium">ลากวางไฟล์ หรือคลิกเพื่อเลือกไฟล์</p>
        <p className="text-xs text-muted-foreground">รองรับ {accept} สูงสุด {maxFiles} ไฟล์</p>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept={accept}
          onChange={handleFileInputChange}
          disabled={hasUploading}
          className="hidden"
        />
      </div>

      {/* Queue List */}
      {queue.length > 0 && (
        <div className="space-y-3">
          {queue.map((item) => (
            <div key={item.id} className="space-y-1 rounded-md border p-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 truncate">
                  <FileText className="h-4 w-4 shrink-0" />
                  <span className="truncate text-sm">{item.file.name}</span>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-6 w-6"
                  onClick={() => cancelSingleUpload(item.id)}
                  disabled={hasUploading && item.status === "uploading"}
                >
                  <X className="h-3 w-3" />
                </Button>
              </div>

              {item.status === "uploading" && (
                <>
                  <div className="flex justify-between text-xs">
                    <span>กำลังอัปโหลด...</span>
                    <span>{item.progress}%</span>
                  </div>
                  <Progress value={item.progress} className="h-1.5" />
                </>
              )}

              {item.status === "success" && item.result && (
                <div className="flex items-center gap-2 text-xs text-green-600">
                  <CheckCircle2 className="h-3 w-3" />
                  <a
                    href={item.result.publicUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 underline"
                  >
                    <Link2 className="h-3 w-3" /> ดูไฟล์
                  </a>
                </div>
              )}

              {item.status === "error" && (
                <p className="text-xs text-destructive">{item.errorMessage}</p>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex gap-2">
        <Button onClick={startUploadAll} disabled={!hasQueued || hasUploading} className="flex-1">
          {hasUploading ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" /> กำลังอัปโหลด
            </>
          ) : (
            <>
              <Upload className="mr-2 h-4 w-4" /> เริ่มอัปโหลดทั้งหมด
            </>
          )}
        </Button>
        <Button variant="outline" onClick={clearAllCompleted}>ล้างรายการที่เสร็จแล้ว</Button>
      </div>
    </div>
  );
}
