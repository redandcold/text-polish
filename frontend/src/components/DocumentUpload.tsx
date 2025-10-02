'use client';

import { useState } from 'react';
import { uploadDocument, EssayType, UploadResponse } from '@/lib/api';

interface DocumentUploadProps {
  essayTypes: EssayType[];
}

export default function DocumentUpload({ essayTypes }: DocumentUploadProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [selectedType, setSelectedType] = useState('academic');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [title, setTitle] = useState('');
  const [metadata, setMetadata] = useState({
    category: '',
    subject: '',
    style: '',
    tone: '',
    genre: '',
    technique: '',
  });
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<UploadResponse | null>(null);
  const [error, setError] = useState('');

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setSelectedFile(file);
      // Auto-fill title from filename
      if (!title) {
        setTitle(file.name.replace(/\.[^/.]+$/, ''));
      }
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('파일을 선택해주세요.');
      return;
    }

    setUploading(true);
    setError('');
    setResult(null);

    try {
      const response = await uploadDocument({
        file: selectedFile,
        essay_type: selectedType,
        title: title || selectedFile.name,
        category: metadata.category,
        subject: metadata.subject,
        style: metadata.style,
        tone: metadata.tone,
        genre: metadata.genre,
        technique: metadata.technique,
      });

      setResult(response);
      // Reset form
      setSelectedFile(null);
      setTitle('');
      setMetadata({
        category: '',
        subject: '',
        style: '',
        tone: '',
        genre: '',
        technique: '',
      });
      // Reset file input
      const fileInput = document.getElementById('file-upload') as HTMLInputElement;
      if (fileInput) fileInput.value = '';
    } catch (err: any) {
      setError(err.response?.data?.detail || '업로드에 실패했습니다.');
      console.error('Upload error:', err);
    } finally {
      setUploading(false);
    }
  };

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-8 right-8 bg-green-600 text-white px-6 py-3 rounded-full shadow-lg hover:bg-green-700 transition-all flex items-center gap-2 z-50"
      >
        <span className="text-xl">📤</span>
        <span className="font-semibold">문서 업로드</span>
      </button>
    );
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b px-6 py-4 flex items-center justify-between rounded-t-2xl">
          <h2 className="text-2xl font-bold text-gray-900">📤 참고 문서 업로드</h2>
          <button
            onClick={() => setIsOpen(false)}
            className="text-gray-500 hover:text-gray-700 text-2xl"
          >
            ×
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Essay Type Selection */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-3">
              문서 유형 선택
            </label>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {essayTypes.map((type) => (
                <button
                  key={type.id}
                  type="button"
                  onClick={() => setSelectedType(type.id)}
                  className={`p-3 rounded-lg border-2 transition-all text-sm ${
                    selectedType === type.id
                      ? 'border-green-600 bg-green-50'
                      : 'border-gray-200 hover:border-green-300'
                  }`}
                >
                  <div className="font-semibold text-gray-900">{type.name}</div>
                </button>
              ))}
            </div>
          </div>

          {/* File Upload */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-3">
              파일 선택 (PDF, DOCX, TXT)
            </label>
            <input
              id="file-upload"
              type="file"
              accept=".pdf,.docx,.txt"
              onChange={handleFileSelect}
              className="w-full border-2 border-gray-200 rounded-lg p-3 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-green-50 file:text-green-700 hover:file:bg-green-100"
            />
            {selectedFile && (
              <p className="mt-2 text-sm text-gray-600">
                선택된 파일: {selectedFile.name} ({(selectedFile.size / 1024).toFixed(1)} KB)
              </p>
            )}
          </div>

          {/* Title */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-3">
              문서 제목 (선택사항)
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="문서 제목을 입력하세요"
              className="w-full border-2 border-gray-200 rounded-lg p-3 focus:border-green-600 focus:outline-none"
            />
          </div>

          {/* Metadata based on type */}
          {selectedType === 'academic' && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  카테고리
                </label>
                <input
                  type="text"
                  value={metadata.category}
                  onChange={(e) => setMetadata({ ...metadata, category: e.target.value })}
                  placeholder="예: 인문학, 과학"
                  className="w-full border-2 border-gray-200 rounded-lg p-2 focus:border-green-600 focus:outline-none text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  주제
                </label>
                <input
                  type="text"
                  value={metadata.subject}
                  onChange={(e) => setMetadata({ ...metadata, subject: e.target.value })}
                  placeholder="예: 철학, 물리학"
                  className="w-full border-2 border-gray-200 rounded-lg p-2 focus:border-green-600 focus:outline-none text-sm"
                />
              </div>
            </div>
          )}

          {selectedType === 'free_form' && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  스타일
                </label>
                <input
                  type="text"
                  value={metadata.style}
                  onChange={(e) => setMetadata({ ...metadata, style: e.target.value })}
                  placeholder="예: 개인적, 서사적"
                  className="w-full border-2 border-gray-200 rounded-lg p-2 focus:border-green-600 focus:outline-none text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  톤
                </label>
                <input
                  type="text"
                  value={metadata.tone}
                  onChange={(e) => setMetadata({ ...metadata, tone: e.target.value })}
                  placeholder="예: 캐주얼, 진지함"
                  className="w-full border-2 border-gray-200 rounded-lg p-2 focus:border-green-600 focus:outline-none text-sm"
                />
              </div>
            </div>
          )}

          {selectedType === 'literary' && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  장르
                </label>
                <input
                  type="text"
                  value={metadata.genre}
                  onChange={(e) => setMetadata({ ...metadata, genre: e.target.value })}
                  placeholder="예: 시, 산문"
                  className="w-full border-2 border-gray-200 rounded-lg p-2 focus:border-green-600 focus:outline-none text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                  기법
                </label>
                <input
                  type="text"
                  value={metadata.technique}
                  onChange={(e) => setMetadata({ ...metadata, technique: e.target.value })}
                  placeholder="예: 서사, 은유"
                  className="w-full border-2 border-gray-200 rounded-lg p-2 focus:border-green-600 focus:outline-none text-sm"
                />
              </div>
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
              {error}
            </div>
          )}

          {/* Success Message */}
          {result && (
            <div className="p-4 bg-green-50 border border-green-200 rounded-lg text-green-700 text-sm">
              <div className="font-semibold mb-2">✅ 업로드 성공!</div>
              <div className="space-y-1 text-xs">
                <div>파일: {result.filename}</div>
                <div>컬렉션: {result.collection}</div>
                <div>단어 수: {result.word_count.toLocaleString()}</div>
                <div>저장된 청크: {result.chunks_stored}</div>
              </div>
            </div>
          )}

          {/* Upload Button */}
          <button
            onClick={handleUpload}
            disabled={!selectedFile || uploading}
            className="w-full py-3 bg-green-600 text-white font-semibold rounded-lg hover:bg-green-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
          >
            {uploading ? '업로드 중...' : '업로드하기'}
          </button>
        </div>
      </div>
    </div>
  );
}
