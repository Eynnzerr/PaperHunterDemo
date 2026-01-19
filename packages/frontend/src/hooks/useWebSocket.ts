'use client';

import { useEffect, useRef, useState, useCallback } from 'react';
import { API_CONFIG } from '@/config';
import type { PaperListItem } from '@/lib/types';

interface UseWebSocketOptions {
  onMessage?: (papers: PaperListItem[]) => void;
  reconnectInterval?: number;
}

export function useWebSocket({ onMessage, reconnectInterval = 3000 }: UseWebSocketOptions = {}) {
  const [isConnected, setIsConnected] = useState(false);
  const [papers, setPapers] = useState<PaperListItem[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const connectRef = useRef<() => void>(() => {});

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    const ws = new WebSocket(`${API_CONFIG.wsUrl}/ws/connect`);

    ws.onopen = () => {
      console.log('WebSocket connected');
      setIsConnected(true);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data) as PaperListItem[];
        setPapers(data);
        onMessage?.(data);
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error);
      }
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected, reconnecting...');
      setIsConnected(false);
      wsRef.current = null;

      // Auto-reconnect using ref
      reconnectTimeoutRef.current = setTimeout(() => {
        connectRef.current();
      }, reconnectInterval);
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    wsRef.current = ws;
  }, [onMessage, reconnectInterval]);

  // Keep connectRef up to date
  useEffect(() => {
    connectRef.current = connect;
  }, [connect]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
    setIsConnected(false);
  }, []);

  useEffect(() => {
    connect();
    return () => {
      disconnect();
    };
  }, [connect, disconnect]);

  return {
    isConnected,
    papers,
    connect,
    disconnect,
  };
}

