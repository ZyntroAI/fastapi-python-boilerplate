// src/components/storage/org-file-uploader.tsx
"use client";

import { useState, useRef, useCallback, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { toast } from "sonner";
import { uploadOrgFile } from "@/lib/storage/resumable-upload";
import { Loader2, Upload, CheckCircle2, X, FileIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface OrgFileUploaderProps {
  orgId: string;
  folder?: string;
  accept?: string;
  maxSizeMB?: number;
  onUploadComplete?: (path: string) => void;
}

export function OrgFileUploader({
  orgId,
  folder = "uploads",
  accept = "image/*,application/pdf",
  maxSizeMB = 50,
  onUploadComplete,
}: OrgFileUploaderProps) {
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState<"idle" | "uploading" | "success" | "error">("idle");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null);
      return;
    }
    if (file.type.startsWith("image/")) {
      const objectUrl = URL.createObjectURL(file);
      setPreviewUrl(objectUrl);
      return () => URL.revokeObjectURL(objectUrl);
    } else {
      setPreviewUrl(null);
    }
  }, [file]);

  const validateAndSetFile = useCallback(
    (selected: File) => {
      const maxBytes = maxSizeMB * 1024 * 1024;
      if (selected.size > maxBytes) {
        toast.error(`ไฟล์ใหญ่เกิน ${maxSizeMB} MB`);
        return;
      }
      setFile(selected);
      setStatus("idle");
      setProgress(0);
      setErrorMessage(null);
    },
    [maxSizeMB]
  );

  function handleFileSelect(e: React.ChangeEvent<HTMLInputElement>) {
    const selected = e.target.files?.[0];
    if (selected) validateAndSetFile(selected);
  }

  function handleDragOver(e: React.DragEvent) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  }

  function handleDragLeave(e: React.DragEvent) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const droppedFile = e.dataTransfer.files?.[0];
    if (droppedFile) {
      validateAndSetFile(droppedFile);
    }
  }

  async function handleUpload() {
    if (!file) return;

    setStatus("uploading");
    setProgress(0);
    setErrorMessage(null);

    try {
      const path = await uploadOrgFile({
        orgId,
        folder,
        file,
        onProgress: (percent) => setProgress(percent),
      });

      setStatus("success");
      toast.success("อัปโหลดสำเร็จ");
      onUploadComplete?.(path);
    } catch (err) {
      const message = err instanceof Error ? err.message : "อัปโหลดล้มเหลว";
      setStatus("error");
      setErrorMessage(message);
      toast.error(message);
    }
  }

  function reset() {
    setFile(null);
    setPreviewUrl(null);
    setProgress(0);
    setStatus("idle");
    setErrorMessage(null);
    setIsDragging(false);
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <div className="w-full max-w-md space-y-4">
      {/* Drop Zone */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => status !== "uploading" && inputRef.current?.click()}
        className={cn(
          "relative flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-8 transition-colors",
          isDragging
            ? "border-primary bg-primary/5"
            : "border-muted-foreground/25 hover:border-primary/50 hover:bg-muted/50",
          status === "uploading" && "pointer-events-none opacity-60"
        )}
      >
        <input
          ref={inputRef}
          type="file"
          accept={accept}
          onChange={handleFileSelect}
          disabled={status === "uploading"}
          className="hidden"
        />

        {file ? (
          <div className="flex flex-col items-center gap-2 text-center">
            {previewUrl ? (
              <img
                src={previewUrl}
                alt="preview"
                className="max-h-48 max-w-full rounded-md object-contain shadow-sm"
              />
            ) : (
              <FileIcon className="h-10 w-10 text-primary" />
            )}
            <p className="text-sm font-medium">{file.name}</p>
            <p className="text-xs text-muted-foreground">
              {(file.size / 1024 / 1024).toFixed(2)} MB
            </p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2 text-center">
            <Upload className="h-10 w-10 text-muted-foreground" />
            <p className="text-sm font-medium">
              {isDragging ? "วางไฟล์ที่นี่" : "ลากไฟล์มาวางที่นี่"}
            </p>
            <p className="text-xs text-muted-foreground">
              หรือคลิกเพื่อเลือกไฟล์ (สูงสุด {maxSizeMB} MB)
            </p>
          </div>
        )}
      </div>

      {/* Progress */}
      {status === "uploading" && (
        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span>กำลังอัปโหลด...</span>
            <span>{progress}%</span>
          </div>
          <Progress value={progress} className="h-2" />
        </div>
      )}

      {/* Success */}
      {status === "success" && (
        <div className="flex items-center gap-2 text-sm text-green-600">
          <CheckCircle2 className="h-4 w-4" />
          <span>อัปโหลดเรียบร้อยแล้ว</span>
        </div>
      )}

      {/* Error */}
      {status === "error" && errorMessage && (
        <div className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">
          {errorMessage}
        </div>
      )}

      {/* Actions */}
      <div className="flex gap-2">
        {status !== "uploading" && status !== "success" && (
          <Button onClick={handleUpload} disabled={!file} className="flex-1">
            <Upload className="mr-2 h-4 w-4" />
            อัปโหลด
          </Button>
        )}

        {status === "uploading" && (
          <Button disabled className="flex-1">
            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            กำลังอัปโหลด...
          </Button>
        )}

        {(file || status === "success" || status === "error") && (
          <Button
            variant="outline"
            onClick={reset}
            disabled={status === "uploading"}
          >
            <X className="mr-2 h-4 w-4" />
            ล้าง
          </Button>
        )}
      </div>
    </div>
  );
}
