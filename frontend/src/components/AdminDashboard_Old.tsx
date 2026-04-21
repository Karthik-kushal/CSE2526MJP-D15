import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { LogOut, Menu, X, Shield, Users, BarChart3, FileText, AlertCircle } from 'lucide-react';
import { apiRequest } from '../utils/api';

type Tab = 'overview' | 'users' | 'audit' | 'system';

interface User {
  user_id: string;
  username: string;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
  last_login?: string;
}

interface AuditLog {
  log_id: string;
  user_id: string;
  action: string;
  resource: string;
  status: string;
  timestamp: string;
}

export const AdminDashboard = () => {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState<Tab>('overview');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [users, setUsers] = useState<User[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [stats, setStats] = useState({ totalUsers: 0, totalImages: 0, totalDiagnoses: 0 });
  const [isLoading, setIsLoading] = useState(false);

  const tabs = [
    { id: 'overview' as Tab, label: 'Overview', icon: BarChart3 },
    { id: 'users' as Tab, label: 'User Management', icon: Users },
    { id: 'audit' as Tab, label: 'Audit Logs', icon: FileText },
    { id: 'system' as Tab, label: 'System Status', icon: AlertCircle },
  ];

  useEffect(() => {
    if (activeTab === 'users') {
      fetchUsers();
    } else if (activeTab === 'audit') {
      fetchAuditLogs();
    } else if (activeTab === 'overview') {
      fetchStats();
    }
  }, [activeTab]);

  const fetchUsers = async () => {
    setIsLoading(true);
    try {
      const response = await apiRequest('/admin/users', { method: 'GET' });
      if (response.success && Array.isArray(response.users)) {
        setUsers(response.users);
      }
    } catch (err) {
      console.error('Failed to fetch users:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const fetchAuditLogs = async () => {
    setIsLoading(true);
    try {
      const response = await apiRequest('/audit-log', { method: 'GET' });
      if (response.success && Array.isArray(response.logs)) {
        setAuditLogs(response.logs);
      }
    } catch (err) {
      console.error('Failed to fetch audit logs:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const fetchStats = async () => {
    setIsLoading(true);
    try {
      const response = await apiRequest('/admin/stats', { method: 'GET' });
      if (response.success) {
        setStats({
          totalUsers: response.total_users || 0,
          totalImages: response.total_images || 0,
          totalDiagnoses: response.total_diagnoses || 0,
        });
      }
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-red-900 to-slate-900">
      <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZyBmaWxsPSJub25lIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiPjxnIGZpbGw9IiMyMjIiIGZpbGwtb3BhY2l0eT0iMC4xIj48cGF0aCBkPSJNMzYgMzRjMC0yLjIxLTEuNzktNC00LTRzLTQgMS43OS00IDQgMS43OSA0IDQgNCA0LTEuNzkgNC00em0wLTEwYzAtMi4yMS0xLjc5LTQtNC00cy00IDEuNzktNCA0IDEuNzkgNCA0IDQgNC0xLjc5IDQtNHptMC0xMGMwLTIuMjEtMS43OS00LTQtNHMtNCAxLjc5LTQgNCAxLjc5IDQgNCA0IDQtMS43OSA0LTR6Ij48L3BhdGg+PC9nPjwvZz48L3N2Zz4=')] opacity-20"></div>

      {/* Navigation */}
      <nav className="relative bg-slate-800/50 backdrop-blur-xl border-b border-red-500/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-br from-red-500 to-orange-500 p-2 rounded-lg">
                <Shield className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold bg-gradient-to-r from-red-400 to-orange-400 bg-clip-text text-transparent">
                  MediScan AI
                </h1>
                <p className="text-xs text-slate-400">Admin Console</p>
              </div>
            </div>

            <div className="hidden md:flex items-center space-x-4">
              <div className="flex items-center space-x-2 bg-slate-700/50 px-4 py-2 rounded-lg border border-slate-600">
                <Shield className="w-4 h-4 text-red-400" />
                <span className="text-slate-300 text-sm font-medium">{user?.username}</span>
                <span className="text-xs text-red-400 uppercase bg-red-500/10 px-2 py-1 rounded">
                  Admin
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
          <div className="md:hidden bg-slate-800/95 backdrop-blur-xl border-t border-red-500/20">
            <div className="px-4 py-4 space-y-2">
              <div className="flex items-center space-x-2 bg-slate-700/50 px-4 py-2 rounded-lg border border-slate-600 mb-4">
                <Shield className="w-4 h-4 text-red-400" />
                <span className="text-slate-300 text-sm font-medium">{user?.username}</span>
                <span className="text-xs text-red-400 uppercase bg-red-500/10 px-2 py-1 rounded">
                  Admin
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
          <h2 className="text-3xl font-bold text-white mb-2">System Administration</h2>
          <p className="text-slate-400">Manage users, monitor system activity, and configure settings</p>
        </div>

        {/* Tab Navigation */}
        <div className="bg-slate-800/50 backdrop-blur-xl rounded-2xl border border-red-500/20 overflow-hidden">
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
                        ? 'text-red-400 border-b-2 border-red-400 bg-red-500/5'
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
            {activeTab === 'overview' && (
              <div className="space-y-6">
                <h3 className="text-xl font-semibold text-white">System Overview</h3>
                {isLoading ? (
                  <div className="flex items-center justify-center py-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-4 border-red-500 border-t-transparent"></div>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="bg-red-900/30 border border-red-500/30 rounded-xl p-6">
                      <div className="text-3xl font-bold text-red-400 mb-2">{stats.totalUsers}</div>
                      <div className="text-slate-400">Total Users</div>
                      <p className="text-xs text-slate-500 mt-2">Active and inactive accounts</p>
                    </div>
                    <div className="bg-orange-900/30 border border-orange-500/30 rounded-xl p-6">
                      <div className="text-3xl font-bold text-orange-400 mb-2">{stats.totalImages}</div>
                      <div className="text-slate-400">Total Images</div>
                      <p className="text-xs text-slate-500 mt-2">X-rays in the system</p>
                    </div>
                    <div className="bg-yellow-900/30 border border-yellow-500/30 rounded-xl p-6">
                      <div className="text-3xl font-bold text-yellow-400 mb-2">{stats.totalDiagnoses}</div>
                      <div className="text-slate-400">Diagnoses</div>
                      <p className="text-xs text-slate-500 mt-2">AI analysis performed</p>
                    </div>
                  </div>
                )}

                <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-6">
                  <h4 className="text-red-300 font-semibold mb-3">Admin Privileges</h4>
                  <ul className="space-y-2 text-slate-300 text-sm">
                    <li>✓ Create and manage user accounts</li>
                    <li>✓ Assign roles (Doctor, Radiologist, Patient, Admin)</li>
                    <li>✓ View complete audit trail</li>
                    <li>✓ Monitor system activity and logs</li>
                    <li>✓ Reset user passwords</li>
                    <li>✓ Deactivate user accounts</li>
                    <li>✓ Access system statistics</li>
                    <li>✓ View all images and diagnoses</li>
                  </ul>
                </div>
              </div>
            )}

            {activeTab === 'users' && (
              <div className="space-y-4">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-xl font-semibold text-white">User Management</h3>
                  <button className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg transition-all">
                    + Add User
                  </button>
                </div>

                {isLoading ? (
                  <div className="flex items-center justify-center py-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-4 border-red-500 border-t-transparent"></div>
                  </div>
                ) : users.length === 0 ? (
                  <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 text-center">
                    <Users className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                    <p className="text-slate-400">No users found</p>
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="border-b border-slate-700">
                        <tr>
                          <th className="text-left py-3 px-4 text-slate-400 font-semibold">Username</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-semibold">Email</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-semibold">Role</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-semibold">Status</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-semibold">Last Login</th>
                          <th className="text-left py-3 px-4 text-slate-400 font-semibold">Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {users.map((u) => (
                          <tr key={u.user_id} className="border-b border-slate-700/50 hover:bg-slate-700/30 transition-all">
                            <td className="py-3 px-4 text-white font-medium">{u.username}</td>
                            <td className="py-3 px-4 text-slate-400 text-xs">{u.email}</td>
                            <td className="py-3 px-4">
                              <span className="inline-block text-xs font-semibold px-2 py-1 rounded bg-slate-700 text-slate-300 capitalize">
                                {u.role}
                              </span>
                            </td>
                            <td className="py-3 px-4">
                              <span className={`inline-block text-xs font-semibold px-2 py-1 rounded ${
                                u.is_active ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
                              }`}>
                                {u.is_active ? 'Active' : 'Inactive'}
                              </span>
                            </td>
                            <td className="py-3 px-4 text-slate-400 text-xs">
                              {u.last_login ? new Date(u.last_login).toLocaleDateString() : 'Never'}
                            </td>
                            <td className="py-3 px-4">
                              <button className="text-blue-400 hover:text-blue-300 transition-all">Edit</button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            )}

            {activeTab === 'audit' && (
              <div className="space-y-4">
                <h3 className="text-xl font-semibold text-white">Audit Trail</h3>
                {isLoading ? (
                  <div className="flex items-center justify-center py-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-4 border-red-500 border-t-transparent"></div>
                  </div>
                ) : auditLogs.length === 0 ? (
                  <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-8 text-center">
                    <FileText className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                    <p className="text-slate-400">No audit logs found</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {auditLogs.slice(0, 20).map((log) => (
                      <div key={log.log_id} className="bg-slate-800/50 border border-slate-700 rounded-lg p-4">
                        <div className="grid grid-cols-1 md:grid-cols-5 gap-2 text-sm">
                          <div>
                            <p className="text-xs text-slate-400">User</p>
                            <p className="text-white font-medium">{log.user_id}</p>
                          </div>
                          <div>
                            <p className="text-xs text-slate-400">Action</p>
                            <p className="text-white">{log.action}</p>
                          </div>
                          <div>
                            <p className="text-xs text-slate-400">Resource</p>
                            <p className="text-white">{log.resource}</p>
                          </div>
                          <div>
                            <p className="text-xs text-slate-400">Status</p>
                            <p className={`font-semibold ${log.status === 'SUCCESS' ? 'text-green-400' : 'text-red-400'}`}>
                              {log.status}
                            </p>
                          </div>
                          <div>
                            <p className="text-xs text-slate-400">Time</p>
                            <p className="text-slate-300">{new Date(log.timestamp).toLocaleString()}</p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {activeTab === 'system' && (
              <div className="space-y-6">
                <h3 className="text-xl font-semibold text-white">System Status</h3>
                <div className="space-y-4">
                  <div className="bg-green-500/10 border border-green-500/30 rounded-xl p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="text-green-400 font-semibold">Backend API</h4>
                        <p className="text-slate-400 text-sm">FastAPI Server</p>
                      </div>
                      <div className="text-center">
                        <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse mx-auto mb-1"></div>
                        <p className="text-xs text-green-400">Operational</p>
                      </div>
                    </div>
                  </div>
                  <div className="bg-green-500/10 border border-green-500/30 rounded-xl p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="text-green-400 font-semibold">Database</h4>
                        <p className="text-slate-400 text-sm">SQLite Storage</p>
                      </div>
                      <div className="text-center">
                        <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse mx-auto mb-1"></div>
                        <p className="text-xs text-green-400">Connected</p>
                      </div>
                    </div>
                  </div>
                  <div className="bg-green-500/10 border border-green-500/30 rounded-xl p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="text-green-400 font-semibold">AI Model</h4>
                        <p className="text-slate-400 text-sm">TensorFlow 2.14.0</p>
                      </div>
                      <div className="text-center">
                        <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse mx-auto mb-1"></div>
                        <p className="text-xs text-green-400">Loaded</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
