import { useState } from 'react';
import { Brain, AlertCircle, CheckCircle, Activity, TrendingUp } from 'lucide-react';
import { apiRequest } from '../utils/api';
import { DiagnosisResult } from '../types';

export const DiagnosisPanel = () => {
  const [imageId, setImageId] = useState('');
  const [notes, setNotes] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<DiagnosisResult | null>(null);
  const [error, setError] = useState('');

  const handleDiagnosis = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setResult(null);
    setIsAnalyzing(true);

    try {
      const response = await apiRequest('/diagnosis', {
        method: 'POST',
        body: JSON.stringify({
          image_id: imageId,
          notes: notes || 'AI-powered diagnosis',
        }),
      });

      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Diagnosis failed');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-400';
    if (confidence >= 0.6) return 'text-yellow-400';
    return 'text-orange-400';
  };

  const getConfidenceBgColor = (confidence: number) => {
    if (confidence >= 0.8) return 'bg-green-500';
    if (confidence >= 0.6) return 'bg-yellow-500';
    return 'bg-orange-500';
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white mb-2">AI Diagnosis</h2>
        <p className="text-slate-400">Run AI-powered diagnosis on uploaded medical images</p>
      </div>

      <form onSubmit={handleDiagnosis} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Image ID *
          </label>
          <input
            type="text"
            value={imageId}
            onChange={(e) => setImageId(e.target.value)}
            className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white placeholder-slate-500"
            placeholder="Enter the image ID from gallery"
            required
            disabled={isAnalyzing}
          />
          <p className="mt-2 text-sm text-slate-500">
            Find the image ID in the Image Gallery tab
          </p>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Clinical Notes (Optional)
          </label>
          <textarea
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white placeholder-slate-500 min-h-[100px]"
            placeholder="Add any relevant clinical observations or patient history..."
            disabled={isAnalyzing}
          />
        </div>

        <button
          type="submit"
          disabled={isAnalyzing || !imageId}
          className="w-full bg-gradient-to-r from-cyan-500 to-blue-500 text-white font-semibold py-3 px-6 rounded-lg hover:from-cyan-600 hover:to-blue-600 focus:outline-none focus:ring-2 focus:ring-cyan-500 focus:ring-offset-2 focus:ring-offset-slate-900 transition-all transform hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none flex items-center justify-center space-x-2"
        >
          {isAnalyzing ? (
            <>
              <div className="animate-spin rounded-full h-5 w-5 border-2 border-white border-t-transparent"></div>
              <span>Analyzing...</span>
            </>
          ) : (
            <>
              <Brain className="w-5 h-5" />
              <span>Run AI Diagnosis</span>
            </>
          )}
        </button>
      </form>

      {error && (
        <div className="flex items-start space-x-3 bg-red-500/10 border border-red-500/50 text-red-400 p-4 rounded-lg">
          <AlertCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />
          <p>{error}</p>
        </div>
      )}

      {result && result.success && (
        <div className="space-y-4 animate-fadeIn">
          <div className="bg-gradient-to-r from-cyan-500/10 to-blue-500/10 border border-cyan-500/30 rounded-xl p-6">
            <div className="flex items-center space-x-3 mb-4">
              <div className="bg-gradient-to-br from-cyan-500 to-blue-500 p-2 rounded-lg">
                <Activity className="w-6 h-6 text-white" />
              </div>
              <h3 className="text-xl font-bold text-white">Diagnosis Result</h3>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="bg-slate-900/50 rounded-lg p-4 border border-slate-700">
                <div className="flex items-center space-x-2 mb-2">
                  {result.result === 'NORMAL' ? (
                    <CheckCircle className="w-5 h-5 text-green-400" />
                  ) : (
                    <AlertCircle className="w-5 h-5 text-orange-400" />
                  )}
                  <span className="text-sm text-slate-400">Diagnosis</span>
                </div>
                <div className={`text-2xl font-bold ${
                  result.result === 'NORMAL' ? 'text-green-400' : 'text-orange-400'
                }`}>
                  {result.result}
                </div>
              </div>

              <div className="bg-slate-900/50 rounded-lg p-4 border border-slate-700">
                <div className="flex items-center space-x-2 mb-2">
                  <TrendingUp className="w-5 h-5 text-cyan-400" />
                  <span className="text-sm text-slate-400">Confidence</span>
                </div>
                <div className={`text-2xl font-bold ${getConfidenceColor(result.confidence)}`}>
                  {(result.confidence * 100).toFixed(1)}%
                </div>
                <div className="mt-2 bg-slate-800 rounded-full h-2 overflow-hidden">
                  <div
                    className={`h-full ${getConfidenceBgColor(result.confidence)} transition-all duration-1000`}
                    style={{ width: `${result.confidence * 100}%` }}
                  ></div>
                </div>
              </div>
            </div>

            <div className="mt-4 p-4 bg-slate-900/50 rounded-lg border border-slate-700">
              <h4 className="text-sm font-semibold text-slate-300 mb-2">Interpretation</h4>
              <p className="text-slate-400 text-sm">
                {result.result === 'NORMAL'
                  ? 'The AI analysis indicates normal findings in this medical image. No signs of pneumonia or other abnormalities detected.'
                  : 'The AI analysis has detected signs consistent with pneumonia. This finding should be reviewed by a qualified radiologist for confirmation and further clinical correlation.'}
              </p>
            </div>

            {result.confidence < 0.7 && (
              <div className="mt-4 p-4 bg-yellow-500/10 border border-yellow-500/30 rounded-lg">
                <div className="flex items-start space-x-2">
                  <AlertCircle className="w-5 h-5 text-yellow-400 mt-0.5" />
                  <div>
                    <h4 className="text-sm font-semibold text-yellow-400 mb-1">Low Confidence Alert</h4>
                    <p className="text-sm text-yellow-400/80">
                      The confidence score is below optimal threshold. Consider additional imaging or expert review.
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>

          <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4">
            <h4 className="text-sm font-semibold text-blue-400 mb-2">Important Notice</h4>
            <p className="text-sm text-slate-300">
              This AI diagnosis is a supplementary tool and should not replace professional medical judgment.
              All findings must be reviewed and confirmed by a licensed healthcare professional.
            </p>
          </div>
        </div>
      )}
    </div>
  );
};
