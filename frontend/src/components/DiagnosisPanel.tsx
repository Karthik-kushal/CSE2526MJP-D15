import { useState, useEffect } from 'react';
import { Brain, AlertCircle, CheckCircle, Activity, TrendingUp, Image as ImageIcon, Calendar, User, Building2, Download } from 'lucide-react';
import { apiRequest, apiRequestBlob } from '../utils/api';
import { DiagnosisResult } from '../types';

interface Image {
  id: string;
  label: string;
  filename: string;
  patient_id: string;
  hospital_id: string;
  image_type: string;
  upload_date: string;
}

export const DiagnosisPanel = () => {
  const [imageId, setImageId] = useState('');
  const [notes, setNotes] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<DiagnosisResult | null>(null);
  const [error, setError] = useState('');
  const [images, setImages] = useState<Image[]>([]);
  const [isLoadingImages, setIsLoadingImages] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [selectedImage, setSelectedImage] = useState<Image | null>(null);
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [isLoadingImagePreview, setIsLoadingImagePreview] = useState(false);
  const [diagnosisHistory, setDiagnosisHistory] = useState<any[]>([]);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);

  // Fetch images accessible to current user on component mount
  useEffect(() => {
    const fetchImages = async () => {
      try {
        setIsLoadingImages(true);
        setLoadError(null);

        const response = await apiRequest('/images', { method: 'GET' });
        
        // Handle both response formats
        const imageList = Array.isArray(response) ? response : (response.images || []);
        
        // Transform images to include readable labels
        const formattedImages = imageList.map((img: any) => ({
          id: img.image_id,
          label: `${img.filename} - ${img.image_type} (${img.upload_date?.substring(0, 10)})`,
          filename: img.filename,
          patient_id: img.patient_id,
          hospital_id: img.hospital_id,
          image_type: img.image_type,
          upload_date: img.upload_date
        }));
        
        setImages(formattedImages);
      } catch (err) {
        console.error('Error fetching images:', err);
        setLoadError(err instanceof Error ? err.message : 'Failed to load images');
      } finally {
        setIsLoadingImages(false);
      }
    };

    fetchImages();
  }, []);

  // Function to fetch diagnosis history
  const fetchDiagnosisHistory = async () => {
    try {
      setIsLoadingHistory(true);
      const response = await apiRequest('/my-diagnoses', { method: 'GET' });
      if (response.success && response.diagnoses) {
        setDiagnosisHistory(response.diagnoses);
      }
    } catch (err) {
      console.error('Error fetching diagnosis history:', err);
    } finally {
      setIsLoadingHistory(false);
    }
  };

  // Fetch diagnosis history on component mount
  useEffect(() => {
    fetchDiagnosisHistory();
  }, []);

  // Handle image selection from dropdown
  const handleImageSelect = async (selectedImageId: string) => {
    setImageId(selectedImageId);
    
    const selected = images.find(img => img.id === selectedImageId);
    if (!selected) return;

    setSelectedImage(selected);
    setIsLoadingImagePreview(true);
    setError('');

    try {
      // Fetch image blob
      const blob = await apiRequestBlob(`/image/${selectedImageId}`, {
        method: 'GET',
      });
      const url = URL.createObjectURL(blob);
      setImageUrl(url);
    } catch (err) {
      setError('Failed to load image preview');
      console.error('Error loading image:', err);
    } finally {
      setIsLoadingImagePreview(false);
    }
  };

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

      // Refresh diagnosis history after successful diagnosis
      if (response.success) {
        setTimeout(() => {
          fetchDiagnosisHistory();
        }, 500);
      }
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

      {loadError && (
        <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4">
          <p className="text-red-400 text-sm">⚠️ {loadError}</p>
        </div>
      )}

      <form onSubmit={handleDiagnosis} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Select Image *
          </label>
          {isLoadingImages ? (
            <input
              type="text"
              disabled
              className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white placeholder-slate-500"
              placeholder="Loading your images..."
            />
          ) : (
            <select
              value={imageId}
              onChange={(e) => handleImageSelect(e.target.value)}
              className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white placeholder-slate-500 disabled:opacity-50"
              disabled={isAnalyzing || images.length === 0}
            >
              <option value="">-- Select an Image --</option>
              {images.map((image) => (
                <option key={image.id} value={image.id}>
                  {image.label}
                </option>
              ))}
            </select>
          )}
          {images.length === 0 && !isLoadingImages && (
            <p className="text-yellow-400 text-xs mt-1">No images available in the system. Please check back later or contact your administrator.</p>
          )}
        </div>

        {/* Image Preview Section */}
        {selectedImage && (
          <div className="bg-slate-900/50 border border-slate-700 rounded-lg p-6 space-y-4">
            <h3 className="text-lg font-semibold text-white mb-4">Image Preview</h3>
            
            {isLoadingImagePreview ? (
              <div className="flex items-center justify-center py-12">
                <div className="text-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-4 border-cyan-500 border-t-transparent mx-auto mb-4"></div>
                  <p className="text-slate-400">Loading image...</p>
                </div>
              </div>
            ) : imageUrl ? (
              <>
                <div className="bg-slate-800 rounded-lg overflow-hidden border border-slate-700">
                  <img
                    src={imageUrl}
                    alt={selectedImage.filename}
                    className="w-full h-auto max-h-96 object-contain"
                  />
                </div>
              </>
            ) : (
              <div className="bg-slate-800 rounded-lg p-8 text-center">
                <ImageIcon className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                <p className="text-slate-500">Image could not be loaded</p>
              </div>
            )}

            {/* Image Metadata */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div className="bg-slate-800/50 rounded-lg p-3">
                <div className="text-xs text-slate-400 mb-1 flex items-center space-x-1">
                  <User className="w-3 h-3" />
                  <span>Patient ID</span>
                </div>
                <div className="text-white font-medium text-sm">{selectedImage.patient_id}</div>
              </div>
              
              <div className="bg-slate-800/50 rounded-lg p-3">
                <div className="text-xs text-slate-400 mb-1 flex items-center space-x-1">
                  <Building2 className="w-3 h-3" />
                  <span>Hospital ID</span>
                </div>
                <div className="text-white font-medium text-sm">{selectedImage.hospital_id}</div>
              </div>

              <div className="bg-slate-800/50 rounded-lg p-3">
                <div className="text-xs text-slate-400 mb-1">Image Type</div>
                <div className="text-cyan-400 font-medium text-sm">{selectedImage.image_type}</div>
              </div>

              <div className="bg-slate-800/50 rounded-lg p-3">
                <div className="text-xs text-slate-400 mb-1 flex items-center space-x-1">
                  <Calendar className="w-3 h-3" />
                  <span>Upload Date</span>
                </div>
                <div className="text-white font-medium text-sm">
                  {new Date(selectedImage.upload_date).toLocaleDateString()}
                </div>
              </div>
            </div>
          </div>
        )}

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

          {/* Lab Report Download Button */}
          {result.report_id && result.diagnosis_id && (
            <div className="flex justify-center pt-4">
              <a
                href={`http://localhost:8000/reports/${result.diagnosis_id}/pdf`}
                download={`report_${result.diagnosis_id}.pdf`}
                className="inline-flex items-center space-x-2 bg-gradient-to-r from-purple-500 to-pink-500 text-white px-6 py-3 rounded-lg hover:opacity-90 transition-opacity font-semibold"
              >
                <Download className="w-5 h-5" />
                <span>Download Report</span>
              </a>
            </div>
          )}

          <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4">
            <h4 className="text-sm font-semibold text-blue-400 mb-2">Important Notice</h4>
            <p className="text-sm text-slate-300">
              This AI diagnosis is a supplementary tool and should not replace professional medical judgment.
              All findings must be reviewed and confirmed by a licensed healthcare professional.
            </p>
          </div>
        </div>
      )}

      {/* Diagnosis History */}
      <div className="mt-8 pt-8 border-t border-slate-700">
        <h3 className="text-xl font-bold text-white mb-4">Your Diagnosis History</h3>
        
        {isLoadingHistory ? (
          <div className="flex items-center justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-2 border-cyan-500 border-t-transparent"></div>
          </div>
        ) : diagnosisHistory.length === 0 ? (
          <div className="bg-slate-800/50 border border-slate-700 rounded-lg p-6 text-center">
            <Activity className="w-12 h-12 text-slate-600 mx-auto mb-3" />
            <p className="text-slate-400">No diagnoses yet. Run an AI diagnosis to see results here.</p>
          </div>
        ) : (
          <div className="grid gap-3">
            {diagnosisHistory.map((diag: any) => (
              <div
                key={diag.diagnosis_id}
                className="bg-slate-800/50 border border-slate-700 rounded-lg p-4 hover:border-cyan-500/50 transition-all"
              >
                <div className="grid grid-cols-1 md:grid-cols-5 gap-4 items-start">
                  <div>
                    <p className="text-xs text-slate-400 mb-1">Patient</p>
                    <p className="text-white font-medium text-sm">{diag.patient_name || diag.patient_id}</p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-400 mb-1">Diagnosis</p>
                    <span className={`inline-block text-xs font-bold px-3 py-1 rounded ${
                      diag.diagnosis_result === 'NORMAL' 
                        ? 'bg-green-500/20 text-green-400' 
                        : 'bg-orange-500/20 text-orange-400'
                    }`}>
                      {diag.diagnosis_result}
                    </span>
                  </div>
                  <div>
                    <p className="text-xs text-slate-400 mb-1">Confidence</p>
                    <p className={`text-white font-medium text-sm mb-1 ${getConfidenceColor(diag.confidence)}`}>
                      {(diag.confidence * 100).toFixed(1)}%
                    </p>
                    <div className="bg-slate-700 rounded-full h-2 overflow-hidden">
                      <div
                        className={`h-full ${getConfidenceBgColor(diag.confidence)} transition-all`}
                        style={{ width: `${diag.confidence * 100}%` }}
                      ></div>
                    </div>
                  </div>
                  <div>
                    <p className="text-xs text-slate-400 mb-1">Date</p>
                    <p className="text-white text-sm">{new Date(diag.performed_at).toLocaleDateString()}</p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-400 mb-1">File</p>
                    <p className="text-cyan-400 text-xs truncate">{diag.filename || 'N/A'}</p>
                  </div>
                </div>
                {diag.notes && (
                  <div className="mt-3 pt-3 border-t border-slate-700">
                    <p className="text-xs text-slate-400 mb-1">Notes</p>
                    <p className="text-slate-300 text-sm">{diag.notes}</p>
                  </div>
                )}
                <div className="mt-3 pt-3 border-t border-slate-700 flex justify-end">
                  <a
                    href={`http://localhost:8000/reports/${diag.diagnosis_id}/pdf`}
                    download={`report_${diag.diagnosis_id}.pdf`}
                    className="inline-flex items-center space-x-1 bg-gradient-to-r from-purple-500/20 to-pink-500/20 hover:from-purple-500/30 hover:to-pink-500/30 border border-purple-500/30 text-purple-400 px-3 py-1.5 rounded text-xs font-medium transition-all"
                    title="Download PDF Report"
                  >
                    <Download className="w-3.5 h-3.5" />
                    <span>Report</span>
                  </a>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
