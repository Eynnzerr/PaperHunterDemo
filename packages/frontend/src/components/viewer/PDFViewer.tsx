'use client';

import { api } from '@/lib/api';
import { FileX } from 'lucide-react';

interface PDFViewerProps {
  paperId: string | null;
}

export function PDFViewer({ paperId }: PDFViewerProps) {
  if (!paperId) {
    return (
      <div className="h-full flex flex-col items-center justify-center text-muted-foreground bg-gradient-to-br from-background to-muted/30">
        <div className="relative">
          <div className="absolute inset-0 bg-primary/5 rounded-full blur-3xl" />
          <FileX className="h-24 w-24 mb-4 opacity-30 relative" />
        </div>
        <p className="text-lg font-medium">No paper selected</p>
        <p className="text-sm mt-1 opacity-70">Select a paper from the sidebar to view</p>
      </div>
    );
  }

  const pdfUrl = api.getPaperViewUrl(paperId);

  return (
    <div className="h-full w-full relative">
      <iframe
        src={pdfUrl}
        className="w-full h-full border-0"
        title={`PDF Viewer - ${paperId}`}
      />
      {/* Subtle top border gradient */}
      <div className="absolute top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-border to-transparent" />
    </div>
  );
}
