'use client';

import { useState } from 'react';
import { PaperList } from '@/components/sidebar/PaperList';
import { PDFViewer } from '@/components/viewer/PDFViewer';
import { useWebSocket } from '@/hooks/useWebSocket';
import { cn } from '@/lib/utils';
import { BookOpen, ChevronLeft, ChevronRight, Wifi, WifiOff } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';

export function AppLayout() {
  const [selectedPaperId, setSelectedPaperId] = useState<string | null>(null);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const { papers, isConnected } = useWebSocket();

  return (
    <TooltipProvider>
      <div className="h-screen flex bg-background overflow-hidden">
        {/* Sidebar */}
        <aside
          className={cn(
            'relative flex flex-col border-r border-border/50 bg-card/50 backdrop-blur-sm transition-all duration-300 ease-in-out',
            sidebarCollapsed ? 'w-0' : 'w-72'
          )}
        >
          {/* Header */}
          <div className={cn(
            'flex items-center gap-3 p-4 border-b border-border/50 transition-opacity',
            sidebarCollapsed ? 'opacity-0' : 'opacity-100'
          )}>
            <div className="p-2 rounded-lg bg-primary/10">
              <BookOpen className="h-5 w-5 text-primary" />
            </div>
            <div className="flex-1 min-w-0">
              <h1 className="text-base font-semibold truncate">Paper Hunter</h1>
              <p className="text-xs text-muted-foreground">Research Library</p>
            </div>
            {/* Connection status */}
            <Tooltip>
              <TooltipTrigger asChild>
                <div className={cn(
                  'p-1.5 rounded-full',
                  isConnected ? 'bg-green-500/10' : 'bg-red-500/10'
                )}>
                  {isConnected ? (
                    <Wifi className="h-3.5 w-3.5 text-green-500" />
                  ) : (
                    <WifiOff className="h-3.5 w-3.5 text-red-500" />
                  )}
                </div>
              </TooltipTrigger>
              <TooltipContent side="bottom">
                <p>{isConnected ? 'Connected to server' : 'Disconnected'}</p>
              </TooltipContent>
            </Tooltip>
          </div>

          {/* Paper List */}
          <div className={cn(
            'flex-1 overflow-hidden transition-opacity',
            sidebarCollapsed ? 'opacity-0' : 'opacity-100'
          )}>
            <PaperList
              papers={papers}
              selectedPaperId={selectedPaperId}
              onSelectPaper={setSelectedPaperId}
            />
          </div>

          {/* Papers count */}
          <div className={cn(
            'p-3 border-t border-border/50 text-xs text-muted-foreground text-center transition-opacity',
            sidebarCollapsed ? 'opacity-0' : 'opacity-100'
          )}>
            {papers.length} {papers.length === 1 ? 'paper' : 'papers'} in library
          </div>

          {/* Collapse toggle button */}
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            className="absolute -right-3 top-1/2 -translate-y-1/2 h-6 w-6 rounded-full border border-border bg-background shadow-sm hover:bg-accent z-10"
          >
            {sidebarCollapsed ? (
              <ChevronRight className="h-3 w-3" />
            ) : (
              <ChevronLeft className="h-3 w-3" />
            )}
          </Button>
        </aside>

        {/* Main Content */}
        <main className="flex-1 relative">
          <PDFViewer paperId={selectedPaperId} />
        </main>
      </div>
    </TooltipProvider>
  );
}
