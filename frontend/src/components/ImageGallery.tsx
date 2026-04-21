import { useState, useEffect } from 'react';
import { Image as ImageIcon, Calendar, User, Shield, CheckCircle, XCircle, RefreshCw } from 'lucide-react';
import { apiRequest, apiRequestBlob } from '../utils/api';
import { MedicalImage } from '../types';

export const ImageGallery = () => {
  const [images, setImages] = useState<MedicalImage[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedImage, setSelectedImage] = useState<MedicalImage | null>(null);
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [verifyingWatermark, setVerifyingWatermark] = useState(false);
  const [watermarkResult, setWatermarkResult] = useState<{ verified: boolean } | null>(null);

  const fetchImages = async () => {
    setIsLoading(true);
    setError('');

    try {
      const response = await apiRequest('/images', {
        method: 'GET',
      });

      setImages(response || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load images');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchImages();
  }, []);

  const handleImageClick = async (image: MedicalImage) => {
    setSelectedImage(image);
    setWatermarkResult(null);

    try {
      const blob = await apiRequestBlob(`/image/${image.image_id}`, {
        method: 'GET',
      });
      const url = URL.createObjectURL(blob);
      setImageUrl(url);
    } catch (err) {
      setError('Failed to load image preview');
    }
  };

  const handleVerifyWatermark = async () => {
    if (!selectedImage) return;

    setVerifyingWatermark(true);
    try {
      const response = await apiRequest('/watermark/verify', {
        method: 'POST',
        body: JSON.stringify({ image_id: selectedImage.image_id }),
      });

      setWatermarkResult({ verified: response.watermark_verified });
    } catch (err) {
      setError('Failed to verify watermark');
    } finally {
      setVerifyingWatermark(false);
    }
  };

  const closeModal = () => {
    // This is now just a function to deselect image
    setSelectedImage(null);
    if (imageUrl) {
      URL.revokeObjectURL(imageUrl);
      setImageUrl(null);
    }
    setWatermarkResult(null);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white mb-2">Image Gallery</h2>
          <p className="text-slate-400">View and manage medical imaging records</p>
        </div>
        <button
          onClick={fetchImages}
          className="flex items-center space-x-2 bg-cyan-500/10 hover:bg-cyan-500/20 text-cyan-400 px-4 py-2 rounded-lg transition-all border border-cyan-500/30"
        >
          <RefreshCw className="w-4 h-4" />
          <span className="text-sm font-medium">Refresh</span>
        </button>
      </div>

      {error && (
        <div className="bg-red-500/10 border border-red-500/50 text-red-400 p-4 rounded-lg">
          {error}
        </div>
      )}

      {isLoading ? (
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-4 border-cyan-500 border-t-transparent mx-auto mb-4"></div>
            <p className="text-slate-400">Loading images...</p>
          </div>
        </div>
      ) : images.length === 0 ? (
        <div className="text-center py-12">
          <div className="bg-slate-800 rounded-full w-20 h-20 flex items-center justify-center mx-auto mb-4">
            <ImageIcon className="w-10 h-10 text-slate-600" />
          </div>
          <h3 className="text-lg font-semibold text-slate-300 mb-2">No images found</h3>
          <p className="text-slate-500">Upload your first medical image to get started</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {images.map((image) => (
            <div
              key={image.image_id}
              onClick={() => handleImageClick(image)}
              className="bg-slate-900/50 border border-slate-700 rounded-xl p-4 hover:border-cyan-500/50 transition-all cursor-pointer group"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="bg-gradient-to-br from-cyan-500 to-blue-500 p-2 rounded-lg group-hover:scale-110 transition-transform">
                  <ImageIcon className="w-5 h-5 text-white" />
                </div>
                {image.watermarked && (
                  <div className="bg-green-500/10 border border-green-500/30 rounded-full px-2 py-1">
                    <Shield className="w-4 h-4 text-green-400" />
                  </div>
                )}
              </div>

              <h3 className="font-semibold text-white mb-2 truncate">{image.filename}</h3>

              <div className="space-y-2 text-sm">
                <div className="flex items-center space-x-2 text-slate-400">
                  <User className="w-4 h-4" />
                  <span>Patient: {image.patient_id}</span>
                </div>
                <div className="flex items-center space-x-2 text-slate-400">
                  <Calendar className="w-4 h-4" />
                  <span>{new Date(image.upload_date).toLocaleDateString()}</span>
                </div>
              </div>

              <div className="mt-3 pt-3 border-t border-slate-700">
                <span className="text-xs text-cyan-400 bg-cyan-500/10 px-2 py-1 rounded">
                  {image.image_type}
                </span>
                <span className="text-xs text-slate-500 ml-2">ID: {image.image_id}</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {selectedImage && (
        <div className="mt-12 space-y-6">
          {/* Selected Image Section */}
          <div className="bg-slate-900/50 border border-slate-700 rounded-xl p-8">
            <div className="flex items-start justify-between mb-6">
              <div>
                <h3 className="text-2xl font-bold text-white mb-2">{selectedImage.filename}</h3>
                <p className="text-sm text-slate-400">Image ID: {selectedImage.image_id}</p>
              </div>
              <button
                onClick={closeModal}
                className="text-slate-400 hover:text-white hover:bg-slate-700/50 p-2 rounded-lg transition-all"
              >
                <XCircle className="w-6 h-6" />
              </button>
            </div>

            {/* Image - Full Width */}
            <div className="space-y-6">
              {imageUrl ? (
                <div className="bg-slate-800 rounded-lg overflow-hidden border border-slate-700">
                  <img
                    src={imageUrl}
                    alt={selectedImage.filename}
                    className="w-full h-auto object-contain max-h-[600px]"
                  />
                </div>
              ) : (
                <div className="bg-slate-800 rounded-lg p-8 text-center">
                  <ImageIcon className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                  <p className="text-slate-500">Loading image...</p>
                </div>
              )}

              {/* Metadata Grid */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-slate-800/50 rounded-lg p-4">
                  <div className="text-xs text-slate-400 mb-1 flex items-center space-x-1">
                    <User className="w-3 h-3" />
                    <span>Patient ID</span>
                  </div>
                  <div className="text-white font-medium">{selectedImage.patient_id}</div>
                </div>
                <div className="bg-slate-800/50 rounded-lg p-4">
                  <div className="text-xs text-slate-400 mb-1">Hospital ID</div>
                  <div className="text-white font-medium">{selectedImage.hospital_id || 'N/A'}</div>
                </div>
                <div className="bg-slate-800/50 rounded-lg p-4">
                  <div className="text-xs text-slate-400 mb-1">Image Type</div>
                  <div className="text-cyan-400 font-medium">{selectedImage.image_type}</div>
                </div>
                <div className="bg-slate-800/50 rounded-lg p-4">
                  <div className="text-xs text-slate-400 mb-1 flex items-center space-x-1">
                    <Calendar className="w-3 h-3" />
                    <span>Upload Date</span>
                  </div>
                  <div className="text-white font-medium">
                    {new Date(selectedImage.upload_date).toLocaleDateString()}
                  </div>
                </div>
              </div>

              {/* Watermark Verification */}
              {selectedImage.watermarked && (
                <div className="space-y-3">
                  <button
                    onClick={handleVerifyWatermark}
                    disabled={verifyingWatermark}
                    className="w-full bg-gradient-to-r from-cyan-500 to-blue-500 text-white font-semibold py-3 px-4 rounded-lg hover:from-cyan-600 hover:to-blue-600 transition-all disabled:opacity-50 flex items-center justify-center space-x-2"
                  >
                    {verifyingWatermark ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-2 border-white border-t-transparent"></div>
                        <span>Verifying...</span>
                      </>
                    ) : (
                      <>
                        <Shield className="w-5 h-5" />
                        <span>Verify Watermark</span>
                      </>
                    )}
                  </button>

                  {watermarkResult && (
                    <div
                      className={`flex items-center space-x-3 p-4 rounded-lg border ${
                        watermarkResult.verified
                          ? 'bg-green-500/10 border-green-500/50 text-green-400'
                          : 'bg-red-500/10 border-red-500/50 text-red-400'
                      }`}
                    >
                      {watermarkResult.verified ? (
                        <CheckCircle className="w-5 h-5" />
                      ) : (
                        <XCircle className="w-5 h-5" />
                      )}
                      <div>
                        <div className="font-semibold">
                          {watermarkResult.verified
                            ? 'Watermark Verified'
                            : 'Watermark Verification Failed'}
                        </div>
                        <div className="text-sm opacity-80">
                          {watermarkResult.verified
                            ? 'This image is authentic and has not been tampered with'
                            : 'This image may have been modified or the watermark is invalid'}
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
