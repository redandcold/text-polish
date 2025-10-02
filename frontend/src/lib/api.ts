import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface EssayType {
  id: string;
  name: string;
  description: string;
}

export interface Model {
  id: string;
  name: string;
  description: string;
  available: boolean;
}

export interface EssayRequest {
  content: string;
  essay_type: string;
  model?: string;
  use_rag?: boolean;
}

export interface EssayResponse {
  original_content: string;
  edited_content: string;
  suggestions: string[];
  feedback: string;
}

export interface UploadResponse {
  filename: string;
  status: string;
  essay_type: string;
  collection: string;
  text_length: number;
  word_count: number;
  chunks_stored: number;
}

export interface UploadRequest {
  file: File;
  essay_type: string;
  title?: string;
  category?: string;
  subject?: string;
  style?: string;
  tone?: string;
  genre?: string;
  technique?: string;
}

// Get available essay types
export const getEssayTypes = async (): Promise<{ types: EssayType[] }> => {
  const response = await apiClient.get('/essay-types');
  return response.data;
};

// Get available models
export const getAvailableModels = async (): Promise<{ models: Model[] }> => {
  const response = await apiClient.get('/available-models');
  return response.data;
};

// Submit essay for editing
export const editEssay = async (request: EssayRequest): Promise<EssayResponse> => {
  const response = await apiClient.post('/edit-essay', request);
  return response.data;
};

// Upload document file
export const uploadDocument = async (request: UploadRequest): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', request.file);
  formData.append('essay_type', request.essay_type);

  if (request.title) formData.append('title', request.title);
  if (request.category) formData.append('category', request.category);
  if (request.subject) formData.append('subject', request.subject);
  if (request.style) formData.append('style', request.style);
  if (request.tone) formData.append('tone', request.tone);
  if (request.genre) formData.append('genre', request.genre);
  if (request.technique) formData.append('technique', request.technique);

  const response = await apiClient.post('/upload-document', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Health check
export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await apiClient.get('/health');
  return response.data;
};
