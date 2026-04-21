import { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Activity, Upload, Image, BarChart3, LogOut, Menu, X, Shield } from 'lucide-react';
import { ImageUpload } from './ImageUpload';
import { ImageGallery } from './ImageGallery';
import { DiagnosisPanel } from './DiagnosisPanel';

type Tab = 'overview' | 'upload' | 'gallery' | 'diagnosis';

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

const OverviewTab = ({ role }: { role: string }) => {
  const stats = [
    { label: 'Total Images', value: '0', color: 'from-cyan-500 to-blue-500' },
    { label: 'Diagnoses', value: '0', color: 'from-blue-500 to-purple-500' },
    { label: 'Accuracy', value: '0%', color: 'from-green-500 to-emerald-500' },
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
