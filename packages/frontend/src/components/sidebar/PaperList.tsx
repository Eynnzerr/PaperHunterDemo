'use client';

import { ScrollArea } from '@/components/ui/scroll-area';
import { cn } from '@/lib/utils';
import type { PaperListItem } from '@/lib/types';
import { FileText, Loader2 } from 'lucide-react';

interface PaperListProps {
  papers: PaperListItem[];
  selectedPaperId: string | null;
  onSelectPaper: (paperId: string) => void;
  isLoading?: boolean;
}

export function PaperList({
  papers,
  selectedPaperId,
  onSelectPaper,
  isLoading = false,
}: PaperListProps) {
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
      </div>
    );
  }

  if (papers.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-muted-foreground p-4 text-center">
        <FileText className="h-12 w-12 mb-2 opacity-50" />
        <p className="text-sm">No papers downloaded yet</p>
        <p className="text-xs mt-1">Use the chatbot to search and sync papers</p>
      </div>
    );
  }

  return (
    <ScrollArea className="h-full">
      <div className="p-2 space-y-1">
        {papers.map((paper) => (
          <button
            key={paper.id}
            onClick={() => onSelectPaper(paper.id)}
            className={cn(
              'w-full text-left px-3 py-2.5 rounded-lg transition-all duration-200',
              'hover:bg-accent/80 hover:shadow-sm',
              'focus:outline-none focus:ring-2 focus:ring-primary/50',
              'group relative overflow-hidden',
              selectedPaperId === paper.id
                ? 'bg-primary/10 text-primary shadow-sm border border-primary/20'
                : 'text-foreground/80 hover:text-foreground'
            )}
          >
            <div className="flex items-center gap-2">
              <FileText className={cn(
                'h-4 w-4 flex-shrink-0 transition-colors',
                selectedPaperId === paper.id ? 'text-primary' : 'text-muted-foreground group-hover:text-foreground'
              )} />
              <span className="text-sm font-medium truncate">
                {paper.name}
              </span>
            </div>
            {/* Subtle gradient overlay on hover */}
            <div className="absolute inset-0 bg-gradient-to-r from-transparent to-primary/5 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none" />
          </button>
        ))}
      </div>
    </ScrollArea>
  );
}
