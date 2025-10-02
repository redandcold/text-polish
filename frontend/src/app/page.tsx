'use client';

import { useState, useEffect } from 'react';
import { editEssay, getEssayTypes, getAvailableModels, EssayType, Model, EssayResponse } from '@/lib/api';
import DocumentUpload from '@/components/DocumentUpload';

export default function Home() {
  const [essayTypes, setEssayTypes] = useState<EssayType[]>([]);
  const [models, setModels] = useState<Model[]>([]);
  const [selectedType, setSelectedType] = useState<string>('academic');
  const [selectedModel, setSelectedModel] = useState<string>('claude');
  const [useRAG, setUseRAG] = useState<boolean>(true);
  const [essayContent, setEssayContent] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<EssayResponse | null>(null);
  const [error, setError] = useState<string>('');

  // Load essay types and models on mount
  useEffect(() => {
    const loadData = async () => {
      try {
        const [typesData, modelsData] = await Promise.all([
          getEssayTypes(),
          getAvailableModels()
        ]);
        setEssayTypes(typesData.types);
        setModels(modelsData.models);

        // Set default model to first available
        if (modelsData.models.length > 0) {
          setSelectedModel(modelsData.models[0].id);
        }
      } catch (err) {
        console.error('Failed to load data:', err);
      }
    };
    loadData();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!essayContent.trim()) {
      setError('에세이 내용을 입력해주세요.');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await editEssay({
        content: essayContent,
        essay_type: selectedType,
        model: selectedModel,
        use_rag: useRAG,
      });
      setResult(response);
    } catch (err: any) {
      setError(err.response?.data?.detail || '첨삭 요청에 실패했습니다. 백엔드 서버와 API 키를 확인해주세요.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError('');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <header className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            ✍️ LLM 에세이 첨삭
          </h1>
          <p className="text-lg text-gray-600">
            RAG 기반 맞춤형 글쓰기 피드백 시스템
          </p>
        </header>

        {/* Main Content */}
        {!result ? (
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <form onSubmit={handleSubmit}>
              {/* Model Selection */}
              <div className="mb-6">
                <label className="block text-sm font-semibold text-gray-700 mb-3">
                  AI 모델 선택
                </label>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {models.map((model) => (
                    <button
                      key={model.id}
                      type="button"
                      onClick={() => setSelectedModel(model.id)}
                      className={`p-4 rounded-lg border-2 transition-all ${
                        selectedModel === model.id
                          ? 'border-purple-600 bg-purple-50'
                          : 'border-gray-200 hover:border-purple-300'
                      }`}
                    >
                      <div className="font-semibold text-gray-900">{model.name}</div>
                      <div className="text-sm text-gray-600 mt-1">{model.description}</div>
                    </button>
                  ))}
                </div>
              </div>

              {/* RAG Toggle */}
              <div className="mb-6">
                <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg border-2 border-gray-200">
                  <div>
                    <div className="font-semibold text-gray-900">RAG 기능 사용</div>
                    <div className="text-sm text-gray-600 mt-1">
                      벡터 스토어의 참고 문서를 활용하여 첨삭 (OFF: LLM만 사용)
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => setUseRAG(!useRAG)}
                    className={`relative inline-flex h-8 w-14 items-center rounded-full transition-colors ${
                      useRAG ? 'bg-green-600' : 'bg-gray-300'
                    }`}
                  >
                    <span
                      className={`inline-block h-6 w-6 transform rounded-full bg-white transition-transform ${
                        useRAG ? 'translate-x-7' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>
              </div>

              {/* Essay Type Selection */}
              <div className="mb-6">
                <label className="block text-sm font-semibold text-gray-700 mb-3">
                  에세이 유형 선택
                </label>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {essayTypes.map((type) => (
                    <button
                      key={type.id}
                      type="button"
                      onClick={() => setSelectedType(type.id)}
                      className={`p-4 rounded-lg border-2 transition-all ${
                        selectedType === type.id
                          ? 'border-indigo-600 bg-indigo-50'
                          : 'border-gray-200 hover:border-indigo-300'
                      }`}
                    >
                      <div className="font-semibold text-gray-900">{type.name}</div>
                      <div className="text-sm text-gray-600 mt-1">{type.description}</div>
                    </button>
                  ))}
                </div>
              </div>

              {/* Essay Input */}
              <div className="mb-6">
                <label className="block text-sm font-semibold text-gray-700 mb-3">
                  에세이 내용 입력
                </label>
                <textarea
                  value={essayContent}
                  onChange={(e) => setEssayContent(e.target.value)}
                  placeholder="첨삭받을 에세이를 입력하세요..."
                  className="w-full h-96 p-4 border-2 border-gray-200 rounded-lg focus:border-indigo-600 focus:outline-none resize-none font-mono text-sm"
                  disabled={loading}
                />
                <div className="text-right text-sm text-gray-500 mt-2">
                  {essayContent.length} 글자
                </div>
              </div>

              {/* Error Message */}
              {error && (
                <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
                  {error}
                </div>
              )}

              {/* Submit Button */}
              <button
                type="submit"
                disabled={loading || !essayContent.trim()}
                className="w-full py-4 bg-indigo-600 text-white font-semibold rounded-lg hover:bg-indigo-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
              >
                {loading ? '첨삭 중...' : '첨삭 요청하기'}
              </button>
            </form>
          </div>
        ) : (
          /* Results Display */
          <div className="space-y-6">
            {/* Feedback Section */}
            <div className="bg-white rounded-2xl shadow-xl p-8">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">📊 AI 피드백</h2>
              <div className="prose max-w-none">
                <p className="text-gray-700 whitespace-pre-wrap">{result.feedback}</p>
              </div>
            </div>

            {/* Comparison Section */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Original */}
              <div className="bg-white rounded-2xl shadow-xl p-8">
                <h3 className="text-xl font-bold text-gray-900 mb-4">📝 원본</h3>
                <div className="prose max-w-none">
                  <p className="text-gray-700 whitespace-pre-wrap text-sm">
                    {result.original_content}
                  </p>
                </div>
              </div>

              {/* Edited */}
              <div className="bg-white rounded-2xl shadow-xl p-8">
                <h3 className="text-xl font-bold text-indigo-600 mb-4">✨ 첨삭 결과</h3>
                <div className="prose max-w-none">
                  <p className="text-gray-700 whitespace-pre-wrap text-sm">
                    {result.edited_content}
                  </p>
                </div>
              </div>
            </div>

            {/* Suggestions */}
            {result.suggestions && result.suggestions.length > 0 && (
              <div className="bg-white rounded-2xl shadow-xl p-8">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">💡 개선 제안</h2>
                <ul className="list-disc list-inside space-y-2">
                  {result.suggestions.map((suggestion, index) => (
                    <li key={index} className="text-gray-700">
                      {suggestion}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Reset Button */}
            <button
              onClick={handleReset}
              className="w-full py-4 bg-gray-600 text-white font-semibold rounded-lg hover:bg-gray-700 transition-colors"
            >
              새로운 에세이 첨삭하기
            </button>
          </div>
        )}
      </div>

      {/* Document Upload Modal */}
      <DocumentUpload essayTypes={essayTypes} />
    </div>
  );
}
