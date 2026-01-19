'use client';

import { useEffect } from 'react';
import Script from 'next/script';
import { DIFY_CONFIG } from '@/config';

// Extend Window interface for Dify config
declare global {
  interface Window {
    difyChatbotConfig?: {
      token: string;
      baseUrl: string;
      inputs?: Record<string, string>;
      systemVariables?: Record<string, string>;
      userVariables?: Record<string, string>;
    };
  }
}

export function DifyChatbot() {
  useEffect(() => {
    // Set Dify config before script loads
    window.difyChatbotConfig = {
      token: DIFY_CONFIG.token,
      baseUrl: DIFY_CONFIG.baseUrl,
      inputs: {},
      systemVariables: {},
      userVariables: {},
    };
  }, []);

  return (
    <>
      <Script 
        src={DIFY_CONFIG.embedScript}
        id={DIFY_CONFIG.token}
        strategy="afterInteractive"
      />
      <style jsx global>{`
        #dify-chatbot-bubble-button {
          background-color: #1C64F2 !important;
        }
        #dify-chatbot-bubble-window {
          width: 24rem !important;
          height: 40rem !important;
        }
      `}</style>
    </>
  );
}
