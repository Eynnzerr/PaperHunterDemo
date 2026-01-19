// Dify Chatbot Configuration
export const DIFY_CONFIG = {
  token: 'j6gYFQafNW4P8W1F',
  baseUrl: 'http://192.168.120.66',
  embedScript: 'http://192.168.120.66/embed.min.js',
};

// Backend API Configuration
export const API_CONFIG = {
  baseUrl: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:28080',
  wsUrl: process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:28080',
};
