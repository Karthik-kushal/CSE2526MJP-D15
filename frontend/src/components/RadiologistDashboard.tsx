import { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Activity, Image, BarChart3, LogOut, Menu, X, Shield, Microscope } from 'lucide-react';
import { ImageGallery } from './ImageGallery';
import { DiagnosisPanel } from './DiagnosisPanel';

type Tab = 'gallery' | 'diagnosis' | 'analysis';

export const RadiologistDashboard = () => {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState<Tab>('gallery');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const tabs = [
    { id: 'gallery' as Tab, label: 'All Images', icon: Image },
    { id: 'diagnosis' as Tab, label: 'AI Analysis', icon: Activity },
    { id: 'analysis' as Tab, label: 'Expert Review', icon: Microscope },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZyBmaWxsPSJub25lIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiPjxnIGZpbGw9IiMyMjIiIGZpbGwtb3BhY2l0eT0iMC4xIj48cGF0aCBkPSJNMzYgMzRjMC0yLjIxLTEuNzktNC00LTRzLTQgMS43OS00IDQgMS43OSA0IDQgNCA0LTEuNzkgNC00em0wLTEwYzAtMi4yMS0xLjc5LTQtNC00cy00IDEuNzktNCA0IDEuNzkgNCA0IDQgNC0xLjc5IDQtNHptMC0xMGMwLTIuMjEtMS43OS00LTQtNHMtNCAxLjc5LTQgNCAxLjc5IDQgNCA0IDQtMS43OSA0LTR6Ij48L3BhdGg+PC9nPjwvZz48L3N2Zz4=')] opacity-20"></div>

      {/* Navigation */}
      <nav className="relative bg-slate-800/50 backdrop-blur-xl border-b border-purple-500/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-br from-purple-500 to-pink-500 p-2 rounded-lg">
                <Microscope className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                  MediScan AI
                </h1>
                <p className="text-xs text-slate-400">Radiologist Portal</p>
              </div>
            </div>

            <div className="hidden md:flex items-center space-x-4">
              <div className="flex items-center space-x-2 bg-slate-700/50 px-4 py-2 rounded-lg border border-slate-600">
                <Shield className="w-4 h-4 text-purple-400" />
                <span className="text-slate-300 text-sm font-medium">{user?.username}</span>
                <span className="text-xs text-purple-400 uppercase bg-purple-500/10 px-2 py-1 rounded">
                  Radiologist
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
          <div className="md:hidden bg-slate-800/95 backdrop-blur-xl border-t border-purple-500/20">
            <div className="px-4 py-4 space-y-2">
              <div className="flex items-center space-x-2 bg-slate-700/50 px-4 py-2 rounded-lg border border-slate-600 mb-4">
                <Shield className="w-4 h-4 text-purple-400" />
                <span className="text-slate-300 text-sm font-medium">{user?.username}</span>
                <span className="text-xs text-purple-400 uppercase bg-purple-500/10 px-2 py-1 rounded">
                  Radiologist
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
          <h2 className="text-3xl font-bold text-white mb-2">Welcome, Dr. {user?.username}</h2>
          <p className="text-slate-400">Expert medical image analysis and diagnosis review</p>
        </div>

        {/* Tab Navigation */}
        <div className="bg-slate-800/50 backdrop-blur-xl rounded-2xl border border-purple-500/20 overflow-hidden">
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
                        ? 'text-purple-400 border-b-2 border-purple-400 bg-purple-500/5'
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
            {activeTab === 'gallery' && (
              <div>
                <h3 className="text-xl font-semibold text-white mb-4">System Image Gallery</h3>
                <p className="text-slate-400 mb-4">Review all X-rays in the system for expert analysis</p>
                <ImageGallery />
              </div>
            )}
            {activeTab === 'diagnosis' && (
              <div>
                <h3 className="text-xl font-semibold text-white mb-4">Perform AI Analysis</h3>
                <p className="text-slate-400 mb-4">Run advanced AI diagnostics and review results</p>
                <DiagnosisPanel />
              </div>
            )}
            {activeTab === 'analysis' && (
              <div className="space-y-6">
                <h3 className="text-xl font-semibold text-white">Expert Analysis & Notes</h3>
                <div className="bg-purple-500/10 border border-purple-500/30 rounded-xl p-6">
                  <div className="space-y-4">
                    <div>
                      <h4 className="text-purple-300 font-semibold mb-2">Analysis Guidelines</h4>
                      <ul className="text-slate-300 text-sm space-y-1">
                        <li>✓ Review AI diagnosis results carefully</li>
                        <li>✓ Add expert notes for complex cases</li>
                        <li>✓ Verify pattern recognition accuracy</li>
                        <li>✓ Flag false positives/negatives for model improvement</li>
                        <li>✓ Provide recommendations to referring physician</li>
                      </ul>
                    </div>
                    <div className="border-t border-purple-500/30 pt-4">
                      <h4 className="text-purple-300 font-semibold mb-2">Your Expertise</h4>
                      <p className="text-slate-300 text-sm">
                        As a radiologist, use your expertise to validate AI results and provide detailed clinical assessments. 
                        Your professional judgment is crucial for patient safety and treatment planning.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Quick Stats */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-purple-500/10 border border-purple-500/30 rounded-xl p-4">
            <h3 className="text-purple-400 font-semibold mb-2">👁️ Review</h3>
            <p className="text-slate-300 text-sm">Examine all uploaded images in the system</p>
          </div>
          <div className="bg-pink-500/10 border border-pink-500/30 rounded-xl p-4">
            <h3 className="text-pink-400 font-semibold mb-2">🔬 Analyze</h3>
            <p className="text-slate-300 text-sm">Validate AI findings with expert analysis</p>
          </div>
          <div className="bg-purple-500/10 border border-purple-500/30 rounded-xl p-4">
            <h3 className="text-purple-400 font-semibold mb-2">📝 Report</h3>
            <p className="text-slate-300 text-sm">Add comprehensive clinical assessments</p>
          </div>
        </div>
      </div>
    </div>
  );
};
