import React, { useState, useEffect } from 'react';
import { 
  fetchSystemStatus, fetchDistricts, fetchStates, fetchFarmers, 
  fetchAlerts, fetchSmsLogs, fetchSmsConfig, fetchMlMetrics,
  refreshWeather, runPredictions, runMonitoringCycle, loginAdmin
} from './api';
import { PROJECT_OFFICIAL_TITLE, PLATFORM_MODULES } from './constants';
import { Header } from './components/Header';
import { DashboardTab } from './components/DashboardTab';
import { FarmerRegistryTab } from './components/FarmerRegistryTab';
import { AlertsTab } from './components/AlertsTab';
import { SmsHubTab } from './components/SmsHubTab';
import { MLStudioTab } from './components/MLStudioTab';
import { CropWaterTab } from './components/CropWaterTab';
import { PlantDiseaseScanner } from './components/PlantDiseaseScanner';
import { MarketplaceTab } from './components/MarketplaceTab';
import { OutputDashboard } from './components/OutputDashboard';
import { LayoutDashboard, Users, Bell, MessageSquare, Cpu, Droplets, ShoppingCart, Eye, ScanLine, Info, LogIn, ShieldCheck } from 'lucide-react';

export function App() {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'farmers' | 'alerts' | 'sms' | 'ml' | 'output' | 'disease' | 'cropwater' | 'marketplace'>('dashboard');

  // App Data States
  const [systemStatus, setSystemStatus] = useState<any>(null);
  const [districts, setDistricts] = useState<any[]>([]);
  const [states, setStates] = useState<any[]>([]);
  const [farmers, setFarmers] = useState<any[]>([]);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [smsLogs, setSmsLogs] = useState<any[]>([]);
  const [smsConfig, setSmsConfig] = useState<any>(null);
  const [mlMetrics, setMlMetrics] = useState<any>(null);

  // Interaction States
  const [loadingAction, setLoadingAction] = useState<string | null>(null);
  const [preselectedDistrict, setPreselectedDistrict] = useState<any | null>(null);

  // About & Login Modals
  const [showAbout, setShowAbout] = useState(false);
  const [showLogin, setShowLogin] = useState(false);
  const [loginUser, setLoginUser] = useState('');
  const [loginPass, setLoginPass] = useState('');
  const [loginError, setLoginError] = useState('');
  const [loginLoading, setLoginLoading] = useState(false);
  const [loggedInUser, setLoggedInUser] = useState<string | null>(() => {
    try { return localStorage.getItem('kr_username'); } catch { return null; }
  });

  // Load all initial data
  const loadData = async () => {
    try {
      const [statusData, distData, stateData, farmerData, alertData, smsData, cfgData, mlData] = await Promise.all([
        fetchSystemStatus().catch(() => null),
        fetchDistricts().catch(() => []),
        fetchStates().catch(() => []),
        fetchFarmers().catch(() => []),
        fetchAlerts().catch(() => []),
        fetchSmsLogs().catch(() => []),
        fetchSmsConfig().catch(() => null),
        fetchMlMetrics().catch(() => null),
      ]);

      if (statusData) setSystemStatus(statusData);
      setDistricts(distData || []);
      setStates(stateData || []);
      setFarmers(farmerData || []);
      setAlerts(alertData || []);
      setSmsLogs(smsData || []);
      if (cfgData) setSmsConfig(cfgData);
      if (mlData) setMlMetrics(mlData);
    } catch (err) {
      console.error('Error loading initial data', err);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 20000); // 20s auto-sync
    return () => clearInterval(interval);
  }, []);

  // Action handlers
  const handleRefreshWeather = async () => {
    try {
      setLoadingAction('weather');
      await refreshWeather();
      await loadData();
    } catch (e: any) {
      alert('Weather sync failed: ' + e.message);
    } finally {
      setLoadingAction(null);
    }
  };

  const handleRunPredictions = async () => {
    try {
      setLoadingAction('predictions');
      await runPredictions();
      await loadData();
    } catch (e: any) {
      alert('Prediction run failed: ' + e.message);
    } finally {
      setLoadingAction(null);
    }
  };

  const handleRunCycle = async () => {
    try {
      setLoadingAction('cycle');
      const res = await runMonitoringCycle();
      await loadData();
      alert(`Monitoring Cycle Completed! ${res.alerts_generated} alerts dispatched.`);
    } catch (e: any) {
      alert('Cycle run failed: ' + e.message);
    } finally {
      setLoadingAction(null);
    }
  };

  const handleOpenAlertForDistrict = (district: any) => {
    setPreselectedDistrict(district);
    setActiveTab('alerts');
  };

  const handleAdminLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoginError('');
    setLoginLoading(true);
    try {
      const data = await loginAdmin(loginUser, loginPass);
      try {
        localStorage.setItem('kr_token', data.access_token);
        localStorage.setItem('kr_username', data.username);
      } catch {}
      setLoggedInUser(data.username);
      setShowLogin(false);
      setLoginPass('');
    } catch (err: any) {
      setLoginError(err.message || 'Invalid username or password');
    } finally {
      setLoginLoading(false);
    }
  };

  const handleLogout = () => {
    try {
      localStorage.removeItem('kr_token');
      localStorage.removeItem('kr_username');
    } catch {}
    setLoggedInUser(null);
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Header
        systemStatus={systemStatus}
        onRefreshWeather={handleRefreshWeather}
        onRunPredictions={handleRunPredictions}
        onRunCycle={handleRunCycle}
        loadingAction={loadingAction}
        onOpenAbout={() => setShowAbout(true)}
        onOpenLogin={() => setShowLogin(true)}
        loggedInUser={loggedInUser}
      />

      {/* Navigation Tabs */}
      <nav style={{
        background: 'rgba(15, 23, 42, 0.78)',
        borderBottom: '1px solid var(--border-subtle)',
        padding: '0 24px',
        display: 'flex',
        gap: '4px',
        overflowX: 'auto',
      }}>
        <button
          className={`btn ${activeTab === 'dashboard' ? 'btn-primary' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'dashboard' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('dashboard')}
        >
          <LayoutDashboard size={15} /> District Risk Matrix
        </button>

        <button
          className={`btn ${activeTab === 'farmers' ? 'btn-primary' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'farmers' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('farmers')}
        >
          <Users size={15} /> Farmer Registry ({farmers.length})
        </button>

        <button
          className={`btn ${activeTab === 'alerts' ? 'btn-primary' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'alerts' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('alerts')}
        >
          <Bell size={15} /> Early Warning Alerts ({alerts.length})
        </button>

        <button
          className={`btn ${activeTab === 'sms' ? 'btn-primary' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'sms' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('sms')}
        >
          <MessageSquare size={15} /> SMS Delivery Hub ({smsLogs.length})
        </button>

        <button
          className={`btn ${activeTab === 'disease' ? 'btn-emerald' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'disease' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('disease')}
        >
          <ScanLine size={15} color={activeTab === 'disease' ? '#fff' : '#34d399'} /> AI Plant Disease Detection
        </button>

        <button
          className={`btn ${activeTab === 'cropwater' ? 'btn-primary' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'cropwater' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('cropwater')}
        >
          <Droplets size={15} /> Crop Health &amp; Water Advisor
        </button>

        <button
          className={`btn ${activeTab === 'ml' ? 'btn-primary' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'ml' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('ml')}
        >
          <Cpu size={15} /> AI / ML Studio
        </button>

        <button
          className={`btn ${activeTab === 'output' ? 'btn-primary' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'output' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('output')}
        >
          <Eye size={15} /> Output Dashboard
        </button>

        <button
          className={`btn ${activeTab === 'marketplace' ? 'btn-primary' : 'btn-secondary'}`}
          style={{ borderRadius: '8px 8px 0 0', borderBottom: 'none', padding: '10px 15px', whiteSpace: 'nowrap', background: activeTab === 'marketplace' ? undefined : 'transparent' }}
          onClick={() => setActiveTab('marketplace')}
        >
          <ShoppingCart size={15} /> Marketplace
        </button>
      </nav>

      {/* Main Content Area */}
      <main style={{ flex: 1, padding: '20px 24px', maxWidth: '1440px', width: '100%', margin: '0 auto' }}>
        {activeTab === 'dashboard' && (
          <DashboardTab
            systemStatus={systemStatus}
            districts={districts}
            states={states}
            onOpenAlertModal={handleOpenAlertForDistrict}
          />
        )}

        {activeTab === 'farmers' && (
          <FarmerRegistryTab
            farmers={farmers}
            states={states}
            districts={districts}
            onFarmerRegistered={loadData}
          />
        )}

        {activeTab === 'alerts' && (
          <AlertsTab
            alerts={alerts}
            states={states}
            districts={districts}
            onAlertTriggered={loadData}
            preselectedDistrict={preselectedDistrict}
          />
        )}

        {activeTab === 'sms' && (
          <SmsHubTab
            smsLogs={smsLogs}
            smsConfig={smsConfig}
            onSmsSent={loadData}
          />
        )}

        {activeTab === 'disease' && (
          <PlantDiseaseScanner
            farmers={farmers}
            onScanSaved={loadData}
          />
        )}

        {activeTab === 'ml' && (
          <MLStudioTab
            mlMetrics={mlMetrics}
          />
        )}

        {activeTab === 'output' && (
          <OutputDashboard />
        )}

        {activeTab === 'cropwater' && (
          <CropWaterTab farmers={farmers} />
        )}

        {activeTab === 'marketplace' && (
          <MarketplaceTab />
        )}
      </main>

      {/* Footer */}
      <footer style={{
        borderTop: '1px solid var(--border-subtle)',
        padding: '18px 24px',
        textAlign: 'center',
        fontSize: '0.78rem',
        color: 'var(--text-dim)',
        background: 'rgba(10, 15, 29, 0.9)',
        lineHeight: 1.5,
      }}>
        <div style={{ color: '#cbd5e1', fontWeight: 600, maxWidth: '980px', margin: '0 auto 6px' }}>
          {PROJECT_OFFICIAL_TITLE}
        </div>
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
          <span>B.Tech Final Year CSE Project</span>
          <span>&bull;</span>
          <button
            onClick={() => setShowAbout(true)}
            style={{ background: 'none', border: 'none', color: '#38bdf8', cursor: 'pointer', fontSize: '0.78rem', textDecoration: 'underline' }}
          >
            About Project &amp; 9 Integrated Modules
          </button>
          <span>&bull;</span>
          <button
            onClick={() => setShowLogin(true)}
            style={{ background: 'none', border: 'none', color: '#34d399', cursor: 'pointer', fontSize: '0.78rem', textDecoration: 'underline' }}
          >
            Admin Login
          </button>
        </div>
      </footer>

      {/* About Project Modal */}
      {showAbout && (
        <div className="modal-overlay" onClick={() => setShowAbout(false)}>
          <div className="modal-content" style={{ maxWidth: '760px' }} onClick={(e) => e.stopPropagation()}>
            <div style={{ padding: '20px', borderBottom: '1px solid var(--border-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '12px' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <Info size={18} color="#38bdf8" />
                  <span style={{ fontSize: '0.72rem', fontWeight: 700, color: '#34d399', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                    About Project &bull; B.Tech Final Year Review-1
                  </span>
                </div>
                <h3 style={{ fontSize: '1.08rem', fontWeight: 800, color: '#f8fafc', lineHeight: 1.4 }}>
                  {PROJECT_OFFICIAL_TITLE}
                </h3>
              </div>
              <button className="btn btn-secondary" onClick={() => setShowAbout(false)}>✕</button>
            </div>
            <div style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
                KrishiRaksha integrates 9 independent, specialized modules designed to protect Indian farmers from extreme weather disasters, crop diseases, irrigation stress, and market volatility while sharing farmer and crop context where appropriate.
              </p>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '10px' }}>
                {PLATFORM_MODULES.map((m) => (
                  <div key={m.id} style={{ padding: '12px', borderRadius: '10px', background: 'rgba(15, 23, 42, 0.7)', border: '1px solid var(--border-subtle)' }}>
                    <div style={{ fontSize: '0.72rem', fontWeight: 700, color: '#22d3ee' }}>MODULE {m.id}</div>
                    <div style={{ fontSize: '0.85rem', fontWeight: 700, color: '#f8fafc', marginTop: '2px' }}>{m.title}</div>
                    <div style={{ fontSize: '0.74rem', color: 'var(--text-muted)', marginTop: '4px', lineHeight: 1.45 }}>{m.description}</div>
                  </div>
                ))}
              </div>
              <div style={{ padding: '12px 14px', borderRadius: '10px', background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.3)', fontSize: '0.78rem', color: '#cbd5e1', display: 'flex', gap: '8px', alignItems: 'center' }}>
                <ShieldCheck size={16} color="#34d399" style={{ flexShrink: 0 }} />
                <span>
                  All plant disease predictions use genuine pretrained ONNX neural networks (Paddy Doctor, RiceLeafBD, BD5, Dhan-Shomadhan, and PlantVillage). Treatment advisories follow ICAR/IRRI/Extension guidance with no invented dosages.
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Admin Login Modal */}
      {showLogin && (
        <div className="modal-overlay" onClick={() => setShowLogin(false)}>
          <div className="modal-content" style={{ maxWidth: '460px' }} onClick={(e) => e.stopPropagation()}>
            <div style={{ padding: '20px', borderBottom: '1px solid var(--border-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '12px' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#34d399', fontSize: '0.72rem', fontWeight: 700, textTransform: 'uppercase' }}>
                  <LogIn size={14} /> Administrator Sign In
                </div>
                <h3 style={{ fontSize: '1.05rem', fontWeight: 800, color: '#f8fafc', marginTop: '4px' }}>
                  KrishiRaksha AI Portal
                </h3>
                <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '3px', lineHeight: 1.35 }}>
                  {PROJECT_OFFICIAL_TITLE}
                </p>
              </div>
              <button className="btn btn-secondary" onClick={() => setShowLogin(false)}>✕</button>
            </div>
            <div style={{ padding: '20px' }}>
              {loggedInUser ? (
                <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', gap: '14px' }}>
                  <div className="badge badge-green" style={{ margin: '0 auto', padding: '6px 14px' }}>
                    Signed in as {loggedInUser}
                  </div>
                  <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                    Your JWT session token is stored securely in this browser.
                  </p>
                  <button className="btn btn-danger" onClick={handleLogout}>Sign Out</button>
                </div>
              ) : (
                <form onSubmit={handleAdminLogin} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                  {loginError && (
                    <div style={{ padding: '10px 12px', borderRadius: '8px', background: 'rgba(239, 68, 68, 0.16)', border: '1px solid rgba(239, 68, 68, 0.4)', color: '#fca5a5', fontSize: '0.82rem' }}>
                      {loginError}
                    </div>
                  )}
                  <div>
                    <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '5px' }}>Username</label>
                    <input type="text" required className="form-input" value={loginUser} onChange={(e) => setLoginUser(e.target.value)} placeholder="Enter admin username" />
                  </div>
                  <div>
                    <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '5px' }}>Password</label>
                    <input type="password" required className="form-input" value={loginPass} onChange={(e) => setLoginPass(e.target.value)} placeholder="Enter password" />
                  </div>
                  <button type="submit" className="btn btn-emerald" disabled={loginLoading} style={{ width: '100%', padding: '11px' }}>
                    {loginLoading ? 'Signing in...' : 'Sign In'}
                  </button>
                </form>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
