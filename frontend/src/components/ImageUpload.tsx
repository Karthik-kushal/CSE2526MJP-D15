import { useState, useCallback, useEffect } from 'react';
import { Upload, CheckCircle, AlertCircle, Shield } from 'lucide-react';
import { apiRequest } from '../utils/api';

interface Patient {
  id: string;
  label: string;
  username: string;
  email: string;
}

interface Hospital {
  id: string;
  label: string;
  name: string;
  city: string;
  state: string;
  country: string;
}

export const ImageUpload = () => {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState<{ success: boolean; message: string; imageId?: string } | null>(null);
  const [patientId, setPatientId] = useState('');
  const [hospitalId, setHospitalId] = useState('');
  const [imageType, setImageType] = useState('X-RAY');
  const [patients, setPatients] = useState<Patient[]>([]);
  const [hospitals, setHospitals] = useState<Hospital[]>([]);
  const [isLoadingData, setIsLoadingData] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  // Fetch patients and hospitals on component mount
  useEffect(() => {
    const fetchData = async () => {
      try {
        setIsLoadingData(true);
        setLoadError(null);

        // Fetch patients
        const patientsResponse = await apiRequest('/patients', { method: 'GET' });
        if (patientsResponse.success) {
          setPatients(patientsResponse.patients || []);
        }

        // Fetch hospitals
        const hospitalsResponse = await apiRequest('/hospitals', { method: 'GET' });
        if (hospitalsResponse.success) {
          setHospitals(hospitalsResponse.hospitals || []);
        }
      } catch (error) {
        console.error('Error fetching data:', error);
        setLoadError(error instanceof Error ? error.message : 'Failed to load patients and hospitals');
      } finally {
        setIsLoadingData(false);
      }
    };

    fetchData();
  }, []);

  const handleDragEnter = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
  }, []);

  const handleDrop = useCallback(async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      await handleFileUpload(files[0]);
    }
  }, [patientId, hospitalId, imageType]);

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      await handleFileUpload(files[0]);
    }
  };

  const handleFileUpload = async (file: File) => {
    if (!patientId || !hospitalId) {
      setUploadResult({
        success: false,
        message: 'Please select a Patient and Hospital',
      });
      return;
    }

    if (!file.type.startsWith('image/')) {
      setUploadResult({
        success: false,
        message: 'Please upload a valid image file',
      });
      return;
    }

    setIsUploading(true);
    setUploadResult(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('patient_id', patientId);
      formData.append('hospital_id', hospitalId);
      formData.append('image_type', imageType);

      const response = await apiRequest('/upload', {
        method: 'POST',
        body: formData,
      });

      if (response.success) {
        setUploadResult({
          success: true,
          message: `Image uploaded successfully! Image ID: ${response.image_id}`,
          imageId: response.image_id,
        });
        setPatientId('');
        setHospitalId('');
      } else {
        setUploadResult({
          success: false,
          message: 'Upload failed. Please try again.',
        });
      }
    } catch (error) {
      setUploadResult({
        success: false,
        message: error instanceof Error ? error.message : 'Upload failed',
      });
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white mb-2">Upload Medical Image</h2>
        <p className="text-slate-400">Upload X-rays, CT scans, or MRI images for AI analysis</p>
      </div>

      {loadError && (
        <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-4">
          <p className="text-red-400 text-sm">⚠️ {loadError}</p>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Patient *
          </label>
          {isLoadingData ? (
            <input
              type="text"
              disabled
              className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white placeholder-slate-500"
              placeholder="Loading patients..."
            />
          ) : (
            <select
              value={patientId}
              onChange={(e) => setPatientId(e.target.value)}
              className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white placeholder-slate-500 disabled:opacity-50"
              disabled={isUploading || patients.length === 0}
            >
              <option value="">-- Select a Patient --</option>
              {patients.map((patient) => (
                <option key={patient.id} value={patient.username}>
                  {patient.label}
                </option>
              ))}
            </select>
          )}
          {patients.length === 0 && !isLoadingData && (
            <p className="text-yellow-400 text-xs mt-1">No registered patients found</p>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Hospital *
          </label>
          {isLoadingData ? (
            <input
              type="text"
              disabled
              className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white placeholder-slate-500"
              placeholder="Loading hospitals..."
            />
          ) : (
            <select
              value={hospitalId}
              onChange={(e) => setHospitalId(e.target.value)}
              className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white placeholder-slate-500 disabled:opacity-50"
              disabled={isUploading || hospitals.length === 0}
            >
              <option value="">-- Select a Hospital --</option>
              {hospitals.map((hospital) => (
                <option key={hospital.id} value={hospital.id}>
                  {hospital.label}
                </option>
              ))}
            </select>
          )}
          {hospitals.length === 0 && !isLoadingData && (
            <p className="text-yellow-400 text-xs mt-1">No registered hospitals found</p>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Image Type
          </label>
          <select
            value={imageType}
            onChange={(e) => setImageType(e.target.value)}
            className="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:border-transparent outline-none text-white"
            disabled={isUploading}
          >
            <option value="X-RAY">X-Ray</option>
            <option value="CT">CT Scan</option>
            <option value="MRI">MRI</option>
            <option value="ULTRASOUND">Ultrasound</option>
          </select>
        </div>
      </div>

      <div
        onDragEnter={handleDragEnter}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`relative border-2 border-dashed rounded-xl p-12 transition-all ${
          isDragging
            ? 'border-cyan-400 bg-cyan-500/10'
            : 'border-slate-700 bg-slate-900/30 hover:border-cyan-500/50'
        }`}
      >
        <input
          type="file"
          id="file-upload"
          className="hidden"
          accept="image/*"
          onChange={handleFileSelect}
          disabled={isUploading}
        />

        <label
          htmlFor="file-upload"
          className="flex flex-col items-center justify-center cursor-pointer"
        >
          <div className={`mb-4 p-4 rounded-full ${isDragging ? 'bg-cyan-500/20' : 'bg-slate-800'}`}>
            <Upload className={`w-12 h-12 ${isDragging ? 'text-cyan-400' : 'text-slate-400'}`} />
          </div>

          <h3 className="text-lg font-semibold text-white mb-2">
            {isDragging ? 'Drop your image here' : 'Drag & drop your image'}
          </h3>
          <p className="text-slate-400 mb-4">or click to browse</p>
          <p className="text-sm text-slate-500">Supports: JPG, PNG, DICOM (Max 50MB)</p>
        </label>

        {isUploading && (
          <div className="absolute inset-0 bg-slate-900/80 backdrop-blur-sm rounded-xl flex items-center justify-center">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-4 border-cyan-500 border-t-transparent mx-auto mb-4"></div>
              <p className="text-white font-medium">Uploading and processing...</p>
            </div>
          </div>
        )}
      </div>

      {uploadResult && (
        <div
          className={`flex items-start space-x-3 p-4 rounded-lg border ${
            uploadResult.success
              ? 'bg-green-500/10 border-green-500/50 text-green-400'
              : 'bg-red-500/10 border-red-500/50 text-red-400'
          }`}
        >
          {uploadResult.success ? (
            <CheckCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />
          ) : (
            <AlertCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />
          )}
          <div className="flex-1">
            <p className="font-medium">{uploadResult.message}</p>
            {uploadResult.success && uploadResult.imageId && (
              <div className="mt-2 flex items-center space-x-2 text-sm">
                <Shield className="w-4 h-4" />
                <span>Watermark applied for security</span>
              </div>
            )}
          </div>
        </div>
      )}

      <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-4">
        <h4 className="text-sm font-semibold text-blue-400 mb-2">Security Features</h4>
        <ul className="text-sm text-slate-300 space-y-1">
          <li>• All images are encrypted during upload</li>
          <li>• Digital watermarks are automatically applied</li>
          <li>• HIPAA-compliant storage and processing</li>
        </ul>
      </div>
    </div>
  );
};
