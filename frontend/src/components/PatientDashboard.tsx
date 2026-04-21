import { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Upload, Image, Heart, LogOut, Menu, X, Shield } from 'lucide-react';
import { ImageUpload } from './ImageUpload';
import { ImageGallery } from './ImageGallery';

type Tab = 'upload' | 'gallery';

export const PatientDashboard = () => {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState<Tab>('upload');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const tabs = [
    { id: 'upload' as Tab, label: 'Upload Image', icon: Upload },
    { id: 'gallery' as Tab, label: 'My Images', icon: Image },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900">
      <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZyBmaWxsPSJub25lIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiPjxnIGZpbGw9IiMyMjIiIGZpbGwtb3BhY2l0eT0iMC4xIj48cGF0aCBkPSJNMzYgMzRjMC0yLjIxLTEuNzktNC00LTRzLTQgMS43OS00IDQgMS43OSA0IDQgNCA0LTEuNzkgNC00em0wLTEwYzAtMi4yMS0xLjc5LTQtNC00cy00IDEuNzktNCA0IDEuNzkgNCA0IDQgNC0xLjc5IDQtNHptMC0xMGMwLTIuMjEtMS43OS00LTQtNHMtNCAxLjc5LTQgNCAxLjc5IDQgNCA0IDQtMS43OSA0LTR6Ij48L3BhdGg+PC9nPjwvZz48L3N2Zz4=')] opacity-20"></div>

      {/* Navigation */}
      <nav className="relative bg-slate-800/50 backdrop-blur-xl border-b border-cyan-500/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-br from-cyan-500 to-blue-500 p-2 rounded-lg">
                <Heart className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">
                  MediScan AI
                </h1>
                <p className="text-xs text-slate-400">Patient Portal</p>
              </div>
            </div>

            <div className="hidden md:flex items-center space-x-4">
              <div className="flex items-center space-x-2 bg-slate-700/50 px-4 py-2 rounded-lg border border-slate-600">
                <Shield className="w-4 h-4 text-cyan-400" />
                <span className="text-slate-300 text-sm font-medium">{user?.username}</span>
                <span className="text-xs text-cyan-400 uppercase bg-cyan-500/10 px-2 py-1 rounded">
                  Patient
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
                  Patient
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

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-white mb-2">Welcome, {user?.username}</h2>
          <p className="text-slate-400">Upload and analyze your medical X-rays with AI assistance</p>
        </div>

        {/* Tab Navigation */}
        <div className="bg-slate-800/50 backdrop-blur-xl rounded-2xl border border-cyan-500/20 overflow-hidden">
          <div className="border-b border-slate-700/50">
            <div className="flex overflow-x-auto">
              {tabs.map((tab) => {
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

          {/* Tab Content */}
          <div className="p-6">
            {activeTab === 'upload' && (
              <div>
                <h3 className="text-xl font-semibold text-white mb-4">Upload Your X-Ray</h3>
                <p className="text-slate-400 mb-4">Upload your chest X-ray images for AI analysis</p>
                <ImageUpload /></p>
                <ImageUpload />
              </div>
            )}
            {activeTab === 'gallery' && (
              <div>
                <h3 className="text-xl font-semibold text-white mb-4">My X-Rays</h3>
                <p className="text-slate-400 mb-4">View all your uploaded X-ray images</p>
                <ImageGallery
            )}
          </div>
        </div>

        {/* Quick Stats */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-cyan-500/10 border border-cyan-500/30 rounded-xl p-4">
            <h3 className="text-cyan-400 font-semibold mb-2">📤 Upload</h3>
            <p className="text-slate-300 text-sm">Upload your chest X-rays for analysis</p>
          </div>
          <div className="bg-blue-500/10 border border-blue-500/30 rounded-xl p-4">
            <h3 className="text-blue-400 font-semibold mb-2">🔍 Review</h3>
            <p className="text-slate-300 text-sm">View your uploaded X-ray images anytime</p>
          </div>2 gap-4">
          <div className="bg-cyan-500/10 border border-cyan-500/30 rounded-xl p-4">
            <h3 className="text-cyan-400 font-semibold mb-2">📤 Upload</h3>
            <p className="text-slate-300 text-sm">Upload your chest X-rays</p>
          </div>
          <div className="bg-blue-500/10 border border-blue-500/30 rounded-xl p-4">
            <h3 className="text-blue-400 font-semibold mb-2">🔍 Review</h3>
            <p className="text-slate-300 text-sm">View your uploaded X-ray images anytimed should not be used for self-diagnosis. 
            Always consult with a qualified healthcare professional for medical advice and diagnosis.
          </p>
        </div>
      </div>
    </div>
  );
};
