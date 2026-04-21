import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { LogOut, Menu, X, Shield, Users, BarChart3, FileText, Plus, Trash2, Ban, Eye, EyeOff } from 'lucide-react';
import { apiRequest } from '../utils/api';

type Tab = 'overview' | 'users' | 'audit' | 'system';
type UserFilter = 'all' | 'doctors' | 'radiologists' | 'patients';

interface User {
  user_id: string;
  username: string;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
  last_login?: string;
}

interface Stats {
  total_users: number;
  total_active_users: number;
  users_by_role: { doctors: number; radiologists: number; patients: number };
  total_images: number;
  total_diagnoses: number;
}

interface AuditLog {
  log_id: string;
  user_id: string;
  action: string;
  resource_type: string;
  resource_id: string;
  timestamp: string;
  details: any;
}

export const AdminDashboard = () => {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState<Tab>('overview');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [users, setUsers] = useState<User[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [userFilter, setUserFilter] = useState<UserFilter>('all');
  const [showAddUserModal, setShowAddUserModal] = useState(false);
  const [newUserForm, setNewUserForm] = useState({ username: '', email: '', password: '', role: 'patient' });
  const [actionLoading, setActionLoading] = useState<string | null>(null);

  const tabs = [
    { id: 'overview' as Tab, label: 'Overview', icon: BarChart3 },
    { id: 'users' as Tab, label: 'User Management', icon: Users },
    { id: 'audit' as Tab, label: 'Audit Logs', icon: FileText },
    { id: 'system' as Tab, label: 'System Status', icon: Shield },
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

  const fetchStats = async () => {
    setIsLoading(true);
    try {
      const response = await apiRequest('/admin/stats', { method: 'GET' });
      if (response.success) {
        setStats(response);
      }
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const fetchUsers = async (role?: string) => {
    setIsLoading(true);
    try {
      const url = role ? `/admin/users?role=${role}` : '/admin/users';
      const response = await apiRequest(url, { method: 'GET' });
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

  const handleFilterChange = (filter: UserFilter) => {
    setUserFilter(filter);
    if (filter === 'all') {
      fetchUsers();
    } else {
      fetchUsers(filter === 'doctors' ? 'doctor' : filter === 'radiologists' ? 'radiologist' : 'patient');
    }
  };

  const handleAddUser = async (e: React.FormEvent) => {
    e.preventDefault();
    setActionLoading('add');
    try {
      const response = await apiRequest('/admin/users/create', {
        method: 'POST',
        body: JSON.stringify({
          username: newUserForm.username,
          email: newUserForm.email,
          password: newUserForm.password,
          role: newUserForm.role,
        }),
      });
      if (response.success) {
        alert(`${newUserForm.role} "${newUserForm.username}" created successfully!`);
        setNewUserForm({ username: '', email: '', password: '', role: 'patient' });
        setShowAddUserModal(false);
        fetchUsers();
      } else {
        alert(response.message || 'Failed to create user');
      }
    } catch (err) {
      alert('Error creating user');
    } finally {
      setActionLoading(null);
    }
  };

  const handleSuspendUser = async (userId: string, username: string) => {
    if (!confirm(`Suspend user "${username}"? They will be unable to login.`)) return;
    setActionLoading(userId);
    try {
      const response = await apiRequest(`/admin/users/${userId}/suspend`, { method: 'POST' });
      if (response.success) {
        alert(response.message);
        fetchUsers();
      } else {
        alert(response.message || 'Failed to suspend user');
      }
    } catch (err) {
      alert('Error suspending user');
    } finally {
      setActionLoading(null);
    }
  };

  const handleRemoveUser = async (userId: string, username: string) => {
    if (!confirm(`Permanently remove user "${username}"? This action cannot be undone.`)) return;
    setActionLoading(userId);
    try {
      const response = await apiRequest(`/admin/users/${userId}/remove`, { method: 'POST' });
      if (response.success) {
        alert(response.message);
        fetchUsers();
      } else {
        alert(response.message || 'Failed to remove user');
      }
    } catch (err) {
      alert('Error removing user');
    } finally {
      setActionLoading(null);
    }
  };

  const getActionLabel = (action: string) => {
    const labels: Record<string, string> = {
      'LOGIN': '🔓 Login',
      'LOGOUT': '🔒 Logout',
      'UPLOAD': '📤 Upload Image',
      'DIAGNOSE': '🔬 Run Diagnosis',
      'DOWNLOAD': '📥 Download Report',
      'ACCESS': '👁️ Access Image',
      'SUSPEND_USER': '⛔ Suspend User',
      'REMOVE_USER': '🗑️ Remove User',
      'CREATE_USER': '➕ Create User',
    };
    return labels[action] || action;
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
                <span className="text-xs text-red-400 uppercase bg-red-500/10 px-2 py-1 rounded">Admin</span>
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
                <span className="text-xs text-red-400 uppercase bg-red-500/10 px-2 py-1 rounded">Admin</span>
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

          <div className="p-6">
            {activeTab === 'overview' && (
              <div className="space-y-6">
                <h3 className="text-xl font-semibold text-white">System Overview</h3>
                {isLoading ? (
                  <div className="flex items-center justify-center py-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-4 border-red-500 border-t-transparent"></div>
                  </div>
                ) : stats ? (
                  <>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <div className="bg-red-900/30 border border-red-500/30 rounded-xl p-6">
                        <div className="text-3xl font-bold text-red-400 mb-2">{stats.total_users}</div>
                        <div className="text-slate-400">Total Users</div>
                        <div className="text-xs text-slate-500 mt-3 space-y-1">
                          <div>👨‍⚕️ Doctors: {stats.users_by_role.doctors}</div>
                          <div>👨‍💻 Radiologists: {stats.users_by_role.radiologists}</div>
                          <div>👤 Patients: {stats.users_by_role.patients}</div>
                        </div>
                      </div>
                      <div className="bg-orange-900/30 border border-orange-500/30 rounded-xl p-6">
                        <div className="text-3xl font-bold text-orange-400 mb-2">{stats.total_images}</div>
                        <div className="text-slate-400">Total Images</div>
                        <p className="text-xs text-slate-500 mt-2">X-rays uploaded to the system</p>
                      </div>
                      <div className="bg-yellow-900/30 border border-yellow-500/30 rounded-xl p-6">
                        <div className="text-3xl font-bold text-yellow-400 mb-2">{stats.total_diagnoses}</div>
                        <div className="text-slate-400">Diagnoses</div>
                        <p className="text-xs text-slate-500 mt-2">AI analysis performed</p>
                      </div>
                    </div>

                    <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-6">
                      <h4 className="text-red-300 font-semibold mb-3">✓ Admin Capabilities</h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-sm text-slate-300">
                        <div>✓ Create/delete user accounts</div>
                        <div>✓ Assign user roles</div>
                        <div>✓ Suspend active accounts</div>
                        <div>✓ View audit trail</div>
                        <div>✓ Monitor all activities</div>
                        <div>✓ System statistics</div>
                      </div>
                    </div>
                  </>
                ) : null}
              </div>
            )}

            {activeTab === 'users' && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-xl font-semibold text-white">User Management</h3>
                  <button
                    onClick={() => setShowAddUserModal(true)}
                    className="flex items-center space-x-2 bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg transition-all"
                  >
                    <Plus className="w-4 h-4" />
                    <span>Add User</span>
                  </button>
                </div>

                <div className="flex space-x-2 mb-4">
                  {(['all', 'doctors', 'radiologists', 'patients'] as const).map((f) => (
                    <button
                      key={f}
                      onClick={() => handleFilterChange(f)}
                      className={`px-3 py-1 rounded text-sm transition-all ${
                        userFilter === f
                          ? 'bg-red-500 text-white'
                          : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                      }`}
                    >
                      {f.charAt(0).toUpperCase() + f.slice(1)}
                    </button>
                  ))}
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
                  <div className="space-y-3">
                    {users.map((u) => (
                      <div key={u.user_id} className="bg-slate-800/50 border border-slate-700 rounded-lg p-4 flex items-center justify-between">
                        <div className="flex-1">
                          <div className="flex items-center space-x-3">
                            <div>
                              <p className="text-white font-semibold">{u.username}</p>
                              <p className="text-xs text-slate-400">{u.email}</p>
                            </div>
                          </div>
                          <div className="flex items-center space-x-3 mt-2">
                            <span className="inline-block text-xs font-semibold px-2 py-1 rounded bg-slate-700 text-slate-300 capitalize">
                              {u.role}
                            </span>
                            <span className={`inline-block text-xs font-semibold px-2 py-1 rounded ${
                              u.is_active ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
                            }`}>
                              {u.is_active ? 'Active' : 'Suspended'}
                            </span>
                            <span className="text-xs text-slate-500">
                              {u.last_login ? new Date(u.last_login).toLocaleDateString() : 'Never logged in'}
                            </span>
                          </div>
                        </div>
                        <div className="flex space-x-2">
                          {u.is_active && (
                            <button
                              onClick={() => handleSuspendUser(u.user_id, u.username)}
                              disabled={actionLoading === u.user_id}
                              className="flex items-center space-x-1 bg-yellow-500/20 hover:bg-yellow-500/30 text-yellow-400 px-3 py-1 rounded text-sm transition-all"
                              title="Suspend user"
                            >
                              <Ban className="w-4 h-4" />
                              <span>Suspend</span>
                            </button>
                          )}
                          <button
                            onClick={() => handleRemoveUser(u.user_id, u.username)}
                            disabled={actionLoading === u.user_id}
                            className="flex items-center space-x-1 bg-red-500/20 hover:bg-red-500/30 text-red-400 px-3 py-1 rounded text-sm transition-all"
                            title="Remove user"
                          >
                            <Trash2 className="w-4 h-4" />
                            <span>Remove</span>
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {activeTab === 'audit' && (
              <div className="space-y-4">
                <h3 className="text-xl font-semibold text-white">Audit Trail - All Activities</h3>
                <p className="text-slate-400 text-sm">Login/Logout events, diagnoses, uploads, and user management actions</p>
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
                  <div className="space-y-2">
                    {auditLogs.slice(0, 50).map((log) => (
                      <div key={log.log_id} className="bg-slate-800/50 border border-slate-700 rounded-lg p-3 hover:border-red-500/30 transition-all">
                        <div className="grid grid-cols-1 md:grid-cols-6 gap-2 text-sm">
                          <div className="md:col-span-1">
                            <p className="text-xs text-slate-500">User</p>
                            <p className="text-cyan-400 font-mono text-xs truncate">{log.user_id}</p>
                          </div>
                          <div className="md:col-span-1">
                            <p className="text-xs text-slate-500">Action</p>
                            <p className="text-white font-semibold text-xs">{getActionLabel(log.action)}</p>
                          </div>
                          <div className="md:col-span-1">
                            <p className="text-xs text-slate-500">Type</p>
                            <p className="text-slate-300 text-xs capitalize">{log.resource_type}</p>
                          </div>
                          <div className="md:col-span-1">
                            <p className="text-xs text-slate-500">Resource</p>
                            <p className="text-slate-300 text-xs truncate font-mono">{log.resource_id || 'N/A'}</p>
                          </div>
                          <div className="md:col-span-2">
                            <p className="text-xs text-slate-500">Timestamp</p>
                            <p className="text-slate-300 text-xs">{new Date(log.timestamp).toLocaleString()}</p>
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
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="bg-green-900/20 border border-green-500/30 rounded-xl p-6">
                    <div className="text-2xl font-bold text-green-400 mb-2">✓ Online</div>
                    <div className="text-slate-400">API Status</div>
                    <p className="text-xs text-slate-500 mt-2">All services operational</p>
                  </div>
                  <div className="bg-blue-900/20 border border-blue-500/30 rounded-xl p-6">
                    <div className="text-2xl font-bold text-blue-400 mb-2">Ready</div>
                    <div className="text-slate-400">Database</div>
                    <p className="text-xs text-slate-500 mt-2">Connection stable</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Add User Modal */}
      {showAddUserModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-slate-800 border border-red-500/30 rounded-2xl p-8 max-w-md w-full">
            <h3 className="text-2xl font-bold text-white mb-6">Add New User</h3>
            <form onSubmit={handleAddUser} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">Username</label>
                <input
                  type="text"
                  value={newUserForm.username}
                  onChange={(e) => setNewUserForm({ ...newUserForm, username: e.target.value })}
                  className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:ring-2 focus:ring-red-500 outline-none"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">Email</label>
                <input
                  type="email"
                  value={newUserForm.email}
                  onChange={(e) => setNewUserForm({ ...newUserForm, email: e.target.value })}
                  className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:ring-2 focus:ring-red-500 outline-none"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">Password</label>
                <input
                  type="password"
                  value={newUserForm.password}
                  onChange={(e) => setNewUserForm({ ...newUserForm, password: e.target.value })}
                  className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:ring-2 focus:ring-red-500 outline-none"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">Role</label>
                <select
                  value={newUserForm.role}
                  onChange={(e) => setNewUserForm({ ...newUserForm, role: e.target.value })}
                  className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:ring-2 focus:ring-red-500 outline-none"
                >
                  <option value="patient">Patient</option>
                  <option value="doctor">Doctor</option>
                  <option value="radiologist">Radiologist</option>
                </select>
              </div>
              <div className="flex space-x-2 pt-4">
                <button
                  type="submit"
                  disabled={actionLoading === 'add'}
                  className="flex-1 bg-red-500 hover:bg-red-600 text-white font-semibold py-2 rounded-lg transition-all disabled:opacity-50"
                >
                  {actionLoading === 'add' ? 'Creating...' : 'Create User'}
                </button>
                <button
                  type="button"
                  onClick={() => setShowAddUserModal(false)}
                  className="flex-1 bg-slate-700 hover:bg-slate-600 text-white font-semibold py-2 rounded-lg transition-all"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
