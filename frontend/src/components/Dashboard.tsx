import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { apiRequest, apiRequestBlob } from '../utils/api';
import { Activity, Upload, Image, BarChart3, LogOut, Menu, X, Shield, FileText, Download } from 'lucide-react';
import { ImageUpload } from './ImageUpload';
import { ImageGallery } from './ImageGallery';
import { DiagnosisPanel } from './DiagnosisPanel';

type Tab = 'overview' | 'upload' | 'gallery' | 'diagnosis';

interface ImageCardProps {
  image: {
    id: string;
    label: string;
    filename: string;
    patient_id: string;
    hospital_id: string;
    image_type: string;
    upload_date: string;
  };
}

// Image Card Component - Handles its own image loading
const OverviewImageCard = ({ image }: ImageCardProps) => {
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    const loadImage = async () => {
      try {
        setIsLoading(true);
        const imageBlob = await apiRequestBlob(`/image/${image.id}`);
        const url = URL.createObjectURL(imageBlob);
        setImageUrl(url);
        setError(false);
      } catch (err) {
        console.error('Failed to load image:', err);
        setError(true);
      } finally {
        setIsLoading(false);
      }
    };

    loadImage();
  }, [image.id]);

  return (
    <div className="bg-slate-800/50 border border-slate-700 rounded-lg overflow-hidden hover:border-cyan-500/50 cursor-pointer transition-all hover:shadow-lg hover:shadow-cyan-500/10 group">
      <div className="relative w-full h-48 bg-slate-900/50 overflow-hidden flex items-center justify-center">
        {isLoading ? (
          <div className="animate-spin rounded-full h-8 w-8 border-2 border-cyan-500 border-t-transparent"></div>
        ) : imageUrl && !error ? (
          <img
            src={imageUrl}
            alt={image.filename}
            className="w-full h-full object-contain"
          />
        ) : (
          <div className="flex flex-col items-center justify-center space-y-2 text-slate-500">
            <Image className="w-12 h-12" />
            <span className="text-xs">Failed to load</span>
          </div>
        )}
        <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
          <span className="text-white text-sm font-medium">View Image</span>
        </div>
      </div>
      <div className="p-4 space-y-2">
        <p className="text-white font-medium text-sm truncate">{image.filename}</p>
        <div className="space-y-1 text-xs text-slate-400">
          <div>Patient ID: <span className="text-cyan-400">{image.patient_id}</span></div>
          <div>Type: <span className="text-cyan-400">{image.image_type}</span></div>
          <div>Uploaded: <span className="text-cyan-400">{new Date(image.upload_date).toLocaleDateString()}</span></div>
        </div>
      </div>
    </div>
  );
};

export const Dashboard = () => {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState<Tab>('overview');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const tabs = [
    { id: 'overview' as Tab, label: 'Overview', icon: BarChart3, roles: ['doctor', 'radiologist', 'admin', 'patient'] },
    { id: 'upload' as Tab, label: 'Upload Image', icon: Upload, roles: ['doctor', 'radiologist', 'admin'] },
    { id: 'gallery' as Tab, label: 'Image Gallery', icon: Image, roles: ['doctor', 'radiologist', 'admin', 'patient'] },
    { id: 'diagnosis' as Tab, label: 'AI Diagnosis', icon: Activity, roles: ['doctor', 'radiologist', 'admin'] },
  ];

  const availableTabs = tabs.filter(tab => tab.roles.includes(user?.role || ''));

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900">
      <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZyBmaWxsPSJub25lIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiPjxnIGZpbGw9IiMyMjIiIGZpbGwtb3BhY2l0eT0iMC4xIj48cGF0aCBkPSJNMzYgMzRjMC0yLjIxLTEuNzktNC00LTRzLTQgMS43OS00IDQgMS43OSA0IDQgNCA0LTEuNzkgNC00em0wLTEwYzAtMi4yMS0xLjc5LTQtNC00cy00IDEuNzktNCA0IDEuNzkgNCA0IDQgNC0xLjc5IDQtNHptMC0xMGMwLTIuMjEtMS43OS00LTQtNHMtNCAxLjc5LTQgNCAxLjc5IDQgNCA0IDQtMS43OSA0LTR6Ij48L3BhdGg+PC9nPjwvZz48L3N2Zz4=')] opacity-20"></div>

      <nav className="relative bg-slate-800/50 backdrop-blur-xl border-b border-cyan-500/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-br from-cyan-500 to-blue-500 p-2 rounded-lg">
                <Activity className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">
                  MediScan AI
                </h1>
                <p className="text-xs text-slate-400">Medical Imaging Platform</p>
              </div>
            </div>

            <div className="hidden md:flex items-center space-x-4">
              <div className="flex items-center space-x-2 bg-slate-700/50 px-4 py-2 rounded-lg border border-slate-600">
                <Shield className="w-4 h-4 text-cyan-400" />
                <span className="text-slate-300 text-sm font-medium">{user?.username}</span>
                <span className="text-xs text-cyan-400 uppercase bg-cyan-500/10 px-2 py-1 rounded">
                  {user?.role}
                </span>
              </div>
              <button
                onClick={logout}
                className="flex items-center space-x-2 bg-red-500/10 hover:bg-red-500/20 text-red-400 px-4 py-2 rounded-lg transition-all border border-red-500/30"
              >
                <LogOut className="w-4 h-4" />
                <span className="text-sm font-medium">Logout</span>
              </button>
            </div>

            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="md:hidden text-slate-300 hover:text-white"
            >
              {isMobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>

        {isMobileMenuOpen && (
          <div className="md:hidden bg-slate-800/95 backdrop-blur-xl border-t border-cyan-500/20">
            <div className="px-4 py-4 space-y-2">
              <div className="flex items-center space-x-2 bg-slate-700/50 px-4 py-2 rounded-lg border border-slate-600 mb-4">
                <Shield className="w-4 h-4 text-cyan-400" />
                <span className="text-slate-300 text-sm font-medium">{user?.username}</span>
                <span className="text-xs text-cyan-400 uppercase bg-cyan-500/10 px-2 py-1 rounded">
                  {user?.role}
                </span>
              </div>
              <button
                onClick={logout}
                className="w-full flex items-center space-x-2 bg-red-500/10 hover:bg-red-500/20 text-red-400 px-4 py-2 rounded-lg transition-all border border-red-500/30"
              >
                <LogOut className="w-4 h-4" />
                <span className="text-sm font-medium">Logout</span>
              </button>
            </div>
          </div>
        )}
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-slate-800/50 backdrop-blur-xl rounded-2xl border border-cyan-500/20 overflow-hidden">
          <div className="border-b border-slate-700/50">
            <div className="flex overflow-x-auto">
              {availableTabs.map((tab) => {
                const Icon = tab.icon;
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex items-center space-x-2 px-6 py-4 font-medium transition-all whitespace-nowrap ${
                      activeTab === tab.id
                        ? 'text-cyan-400 border-b-2 border-cyan-400 bg-cyan-500/5'
                        : 'text-slate-400 hover:text-slate-300 hover:bg-slate-700/30'
                    }`}
                  >
                    <Icon className="w-5 h-5" />
                    <span>{tab.label}</span>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="p-6">
            {activeTab === 'overview' && <OverviewTab role={user?.role || 'patient'} />}
            {activeTab === 'upload' && <ImageUpload />}
            {activeTab === 'gallery' && <ImageGallery />}
            {activeTab === 'diagnosis' && <DiagnosisPanel />}
          </div>
        </div>
      </div>
    </div>
  );
};

interface Image {
  id: string;
  label: string;
  filename: string;
  patient_id: string;
  hospital_id: string;
  image_type: string;
  upload_date: string;
}

const OverviewTab = ({ role }: { role: string }) => {
  const [imageCount, setImageCount] = useState('0');
  const [diagnosisCount, setDiagnosisCount] = useState('0');
  const [accuracy, setAccuracy] = useState('—');
  const [statsError, setStatsError] = useState<string | null>(null);
  const [doctorImages, setDoctorImages] = useState<Image[]>([]);
  const [diagnoses, setDiagnoses] = useState<any[]>([]);
  const [imagesLoading, setImagesLoading] = useState(false);

  useEffect(() => {
    // Fetch image count, diagnosis stats, doctor's images, and reports
    const fetchStats = async () => {
      try {
        setImagesLoading(true);
        const response = await apiRequest('/images', {
          method: 'GET',
        });
        
        if (response && Array.isArray(response)) {
          setImageCount(response.length.toString());
        }

        // Fetch diagnosis stats
        try {
          const diagnosisResponse = await apiRequest('/diagnoses/stats', {
            method: 'GET',
          });
          
          if (diagnosisResponse && diagnosisResponse.success) {
            setDiagnosisCount(diagnosisResponse.diagnosis_count.toString());
            setAccuracy(`${diagnosisResponse.average_accuracy}%`);
          }
        } catch (err) {
          console.error('Failed to fetch diagnosis stats:', err);
        }

        // Fetch doctor's uploaded images
        const imagesResponse = await apiRequest('/my-images', {
          method: 'GET',
        });

        if (imagesResponse && imagesResponse.images && Array.isArray(imagesResponse.images)) {
          setDoctorImages(imagesResponse.images);
        }

        // Fetch user's diagnoses
        try {
          const diagnosesResponse = await apiRequest('/my-diagnoses', {
            method: 'GET',
          });
          
          if (diagnosesResponse && diagnosesResponse.success && diagnosesResponse.diagnoses) {
            setDiagnoses(diagnosesResponse.diagnoses);
          }
        } catch (err) {
          console.error('Failed to fetch diagnoses:', err);
        }
      } catch (err) {
        console.error('Failed to fetch data:', err);
        setStatsError('Unable to load stats');
      } finally {
        setImagesLoading(false);
      }
    };
    
    fetchStats();
  }, []);

  const stats = [
    { label: 'Total Images', value: imageCount, color: 'from-cyan-500 to-blue-500' },
    { label: 'Diagnoses', value: diagnosisCount, color: 'from-blue-500 to-purple-500' },
    { label: 'Accuracy', value: accuracy, color: 'from-green-500 to-emerald-500' },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white mb-2">Welcome to MediScan AI</h2>
        <p className="text-slate-400">
          {role === 'admin' && 'Manage medical imaging system and user access'}
          {role === 'doctor' && 'Upload and analyze medical images with AI assistance'}
          {role === 'radiologist' && 'Advanced medical image analysis and diagnosis'}
          {role === 'patient' && 'View your medical imaging records and results'}
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {statsError && (
          <div className="col-span-full text-amber-400 text-sm bg-amber-500/10 border border-amber-500/30 rounded-lg p-3 mb-2">
            {statsError}
          </div>
        )}
        {stats.map((stat, index) => (
          <div
            key={index}
            className="bg-slate-900/50 border border-slate-700 rounded-xl p-6 hover:border-cyan-500/50 transition-all"
          >
            <div className={`text-3xl font-bold mb-2 bg-gradient-to-r ${stat.color} bg-clip-text text-transparent`}>
              {stat.value}
            </div>
            <div className="text-slate-400 text-sm">{stat.label}</div>
          </div>
        ))}
      </div>

      {/* Your Uploaded Images Section */}
      {(role === 'doctor' || role === 'radiologist' || role === 'admin') && (
        <div>
          <h3 className="text-xl font-semibold text-white mb-4">Your Uploaded Images</h3>
          {imagesLoading ? (
            <div className="flex items-center justify-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-4 border-cyan-500 border-t-transparent"></div>
              <p className="text-slate-400 ml-3">Loading images...</p>
            </div>
          ) : doctorImages.length === 0 ? (
            <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 text-center">
              <Image className="w-12 h-12 text-slate-600 mx-auto mb-3" />
              <p className="text-slate-400">No images uploaded yet. Start by uploading a medical image.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {doctorImages.map((image) => (
                <OverviewImageCard key={image.id} image={image} />
              ))}
            </div>
          )}
        </div>
      )}

      {/* Diagnosis History Section */}
      {(role === 'doctor' || role === 'radiologist' || role === 'admin') && (
        <div>
          <h3 className="text-xl font-semibold text-white mb-4">Diagnosis History</h3>
          {diagnoses.length === 0 ? (
            <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 text-center">
              <Activity className="w-12 h-12 text-slate-600 mx-auto mb-3" />
              <p className="text-slate-400">No diagnoses made yet. Run an AI diagnosis to see results here.</p>
            </div>
          ) : (
            <div className="grid gap-4">
              {diagnoses.map((diag: any) => (
                <div
                  key={diag.diagnosis_id}
                  className="bg-slate-800/50 border border-slate-700 rounded-lg p-4 hover:border-cyan-500/50 transition-all"
                >
                  <div className="grid grid-cols-1 md:grid-cols-4 gap-4 items-start">
                    <div>
                      <p className="text-xs text-slate-400 mb-1">Patient Name</p>
                      <p className="text-white font-medium">{diag.patient_name || diag.patient_id}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-400 mb-1">Diagnosis</p>
                      <div className="flex items-center space-x-2">
                        <span className={`inline-block text-sm font-bold px-3 py-1 rounded ${
                          diag.diagnosis_result === 'NORMAL' 
                            ? 'bg-green-500/20 text-green-400' 
                            : 'bg-orange-500/20 text-orange-400'
                        }`}>
                          {diag.diagnosis_result}
                        </span>
                      </div>
                    </div>
                    <div>
                      <p className="text-xs text-slate-400 mb-1">Confidence</p>
                      <div className="flex items-center space-x-2">
                        <div className="w-full bg-slate-700 rounded-full h-2 max-w-xs">
                          <div
                            className={`h-full rounded-full transition-all ${
                              diag.confidence >= 0.8 ? 'bg-green-500' : diag.confidence >= 0.6 ? 'bg-yellow-500' : 'bg-orange-500'
                            }`}
                            style={{ width: `${diag.confidence * 100}%` }}
                          />
                        </div>
                        <span className="text-white font-medium text-sm whitespace-nowrap">{(diag.confidence * 100).toFixed(1)}%</span>
                      </div>
                    </div>
                    <div>
                      <p className="text-xs text-slate-400 mb-1">Date</p>
                      <p className="text-white text-sm">{new Date(diag.performed_at).toLocaleDateString()}</p>
                    </div>
                  </div>
                  {diag.notes && (
                    <div className="mt-3 pt-3 border-t border-slate-700">
                      <p className="text-xs text-slate-400 mb-1">Notes</p>
                      <p className="text-slate-300 text-sm">{diag.notes}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="bg-gradient-to-r from-cyan-500/10 to-blue-500/10 border border-cyan-500/30 rounded-xl p-6">
        <h3 className="text-lg font-semibold text-cyan-400 mb-2">Getting Started</h3>
        <ul className="space-y-2 text-slate-300">
          {(role === 'doctor' || role === 'radiologist' || role === 'admin') && (
            <>
              <li>1. Upload medical images using the Upload tab</li>
              <li>2. Run AI diagnosis on uploaded images</li>
              <li>3. View results and confidence scores</li>
              <li>4. Verify watermarks for image authenticity</li>
            </>
          )}
          {role === 'patient' && (
            <>
              <li>1. View your medical imaging records in the Gallery</li>
              <li>2. Check diagnosis results and reports</li>
              <li>3. Contact your healthcare provider for questions</li>
            </>
          )}
        </ul>
      </div>
    </div>
  );
};
