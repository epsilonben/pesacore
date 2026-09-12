// Types pour les réponses API
export interface ApiResponse<T = any> {
  success: boolean;
  message: string;
  data?: T;
  error?: string;
}

export interface PaginatedApiResponse<T = any> extends ApiResponse<T[]> {
  count: number;
  next: string | null;
  previous: string | null;
  page: number;
  pages: number;
  page_size: number;
}

export interface ApiError {
  message: string;
  code?: string;
  details?: any;
}
