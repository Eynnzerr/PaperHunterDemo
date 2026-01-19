import { API_CONFIG } from '@/config';
import type { PaperListItem, PaperResponse, SearchRequest } from '@/lib/types';

/**
 * API client for Paper Hunter backend
 */
export const api = {
  /**
   * Get list of downloaded papers
   */
  async getPapersList(): Promise<PaperListItem[]> {
    const response = await fetch(`${API_CONFIG.baseUrl}/papers/list`);
    if (!response.ok) {
      throw new Error('Failed to fetch papers list');
    }
    return response.json();
  },

  /**
   * Search papers on Arxiv
   */
  async searchPapers(request: SearchRequest): Promise<PaperResponse[]> {
    const response = await fetch(`${API_CONFIG.baseUrl}/search`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });
    if (!response.ok) {
      throw new Error('Failed to search papers');
    }
    return response.json();
  },

  /**
   * Get PDF viewer URL for a paper
   */
  getPaperViewUrl(shortId: string): string {
    return `${API_CONFIG.baseUrl}/paper/view/${shortId}`;
  },
};
