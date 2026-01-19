// Types matching backend models.py

export interface PaperListItem {
  id: string;
  name: string;
}

export interface PaperResponse {
  id: string;
  title: string;
  summary: string;
  published: string;
  authors: string[];
  pdf_url: string;
  primary_category: string;
}

export interface PaperTextResponse {
  id: string;
  text: string;
  truncated: boolean;
}

export interface SearchRequest {
  keyword: string;
  limit?: number;
  time_range?: string;
}

export interface SyncRequest {
  paper_ids: string[];
}
