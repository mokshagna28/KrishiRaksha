import React from 'react';
import { CloudRain, Cpu, Database, MessageSquare, RefreshCw, Zap, ShieldAlert, Droplets, ScanLine, Info, LogIn } from 'lucide-react';
import { PROJECT_OFFICIAL_TITLE } from '../constants';

interface HeaderProps {
  systemStatus: any;
  onRefreshWeather: () => void;
  onRunPredictions: () => void;
  onRunCycle: () => void;
  loadingAction: string | null;
  onOpenAbout: () => void;
  onOpenLogin: () => void;
  loggedInUser: string | null;
}

export const Header: React.FC<HeaderProps> = ({
  systemStatus,
  onRefreshWeather,
  onRunPredictions,
  onRunCycle,
  loadingAction,
  onOpenAbout,
  onOpenLogin,
  loggedInUser,
}) => {
  const getBadgeClass = (status: string) => {
    if (status === 'CONNECTED' || status === 'READY') return 'badge-green';
    if (status === 'AWAITING_FIRST_SYNC' || status === 'TRAINED') return 'badge-yellow';
    return 'badge-orange';
  };

  const isSmsLive = systemStatus?.sms_mode === 'live';

  return (
    <header style={{
      background: 'rgba(10, 15, 29, 0.96)',
      borderBottom: '1px solid var(--border-subtle)',
      padding: '14px 24px',
      position: 'sticky',
      top: 0,
      zIndex: 100,
      backdropFilter: 'blur(16px)',
    }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '14px' }}>
        {/* Brand & Official Project Title */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px', maxWidth: '640px', flex: '1 1 360px' }}>
          <div style={{
            background: 'linear-gradient(135deg, #0284c7, #10b981)',
            padding: '10px',
            borderRadius: '12px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 0 20px rgba(16, 185, 129, 0.35)',
            flexShrink: 0,
          }}>
            <ShieldAlert size={26} color="#ffffff" />
          </div>
          <div style={{ minWidth: 0 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
              <h1 style={{ fontSize: '1.25rem', fontWeight: 800, letterSpacing: '-0.02em', color: '#fff', lineHeight: 1.2 }}>
                KrishiRaksha AI
              </h1>
              <span className="badge badge-green" style={{ fontSize: '0.65rem' }}>
                SMART AGRICULTURE PLATFORM
              </span>
            </div>
            <p style={{ fontSize: '0.73rem', color: 'var(--text-muted)', lineHeight: 1.35, marginTop: '2px' }}>
              {PROJECT_OFFICIAL_TITLE}
            </p>
          </div>
        </div>

        {/* Live System Health Indicators */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
          <div className="glass-card" style={{ padding: '5px 10px', display: 'flex', alignItems: 'center', gap: '5px' }}>
            <CloudRain size={13} color="#38bdf8" />
            <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Weather:</span>
            <span className={`badge ${getBadgeClass(systemStatus?.weather_api || 'DISCONNECTED')}`} style={{ fontSize: '0.62rem', padding: '2px 7px' }}>
              {systemStatus?.weather_api || 'IDLE'}
            </span>
          </div>

          <div className="glass-card" style={{ padding: '5px 10px', display: 'flex', alignItems: 'center', gap: '5px' }}>
            <Cpu size={13} color="#a855f7" />
            <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Flood ML:</span>
            <span className={`badge ${getBadgeClass(systemStatus?.ml_model || 'READY')}`} style={{ fontSize: '0.62rem', padding: '2px 7px' }}>
              {systemStatus?.ml_model || 'READY'}
            </span>
          </div>

          <div className="glass-card" style={{ padding: '5px 10px', display: 'flex', alignItems: 'center', gap: '5px' }}
               title="AI Plant Disease Detection (ONNX Vision Models)">
            <ScanLine size={13} color="#10b981" />
            <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Disease AI:</span>
            <span className={`badge ${getBadgeClass(systemStatus?.plant_disease_ml || 'READY')}`} style={{ fontSize: '0.62rem', padding: '2px 7px' }}>
              {systemStatus?.plant_disease_ml || 'READY'}
            </span>
          </div>

          <div className="glass-card" style={{ padding: '5px 10px', display: 'flex', alignItems: 'center', gap: '5px' }}>
            <Database size={13} color="#10b981" />
            <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>DB:</span>
            <span className={`badge ${getBadgeClass(systemStatus?.database || 'CONNECTED')}`} style={{ fontSize: '0.62rem', padding: '2px 7px' }}>
              {systemStatus?.database || 'OK'}
            </span>
          </div>

          <div className="glass-card" style={{ padding: '5px 10px', display: 'flex', alignItems: 'center', gap: '5px' }}
               title={isSmsLive ? "MSG91 Live Gateway Active" : "MSG91 Test/Demo Mode Active (Configurable in .env)"}>
            <MessageSquare size={13} color="#f59e0b" />
            <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>SMS:</span>
            <span className={`badge ${isSmsLive ? 'badge-green' : 'badge-yellow'}`} style={{ fontSize: '0.62rem', padding: '2px 7px' }}>
              {isSmsLive ? 'LIVE' : 'DEMO'}
            </span>
          </div>

          <div className="glass-card" style={{ padding: '5px 10px', display: 'flex', alignItems: 'center', gap: '5px' }}
               title="Crop Water Intelligence ML Module">
            <Droplets size={13} color="#06b6d4" />
            <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Water:</span>
            <span className={`badge ${getBadgeClass(systemStatus?.crop_water_ml || 'NOT_TRAINED')}`} style={{ fontSize: '0.62rem', padding: '2px 7px' }}>
              {systemStatus?.crop_water_ml || 'IDLE'}
            </span>
          </div>
        </div>

        {/* Direct Operation Trigger Buttons */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
          <button
            className="btn btn-secondary"
            style={{ padding: '7px 11px', fontSize: '0.78rem' }}
            onClick={onOpenAbout}
            title="About KrishiRaksha Project & Modules"
          >
            <Info size={14} color="#38bdf8" /> About
          </button>

          <button
            className="btn btn-secondary"
            style={{ padding: '7px 11px', fontSize: '0.78rem' }}
            onClick={onOpenLogin}
            title="Admin Portal Login"
          >
            <LogIn size={14} color="#10b981" /> {loggedInUser ? loggedInUser : 'Login'}
          </button>

          <button
            className="btn btn-secondary"
            style={{ padding: '7px 11px', fontSize: '0.78rem' }}
            onClick={onRefreshWeather}
            disabled={loadingAction !== null}
            title="Fetch live radar/weather from IMD/Open-Meteo"
          >
            <CloudRain size={14} />
            {loadingAction === 'weather' ? 'Syncing...' : 'Sync Weather'}
          </button>

          <button
            className="btn btn-secondary"
            style={{ padding: '7px 11px', fontSize: '0.78rem' }}
            onClick={onRunPredictions}
            disabled={loadingAction !== null}
            title="Run ML heavy rain inference for all districts"
          >
            <Zap size={14} color="#38bdf8" />
            {loadingAction === 'predictions' ? 'Predicting...' : 'Run ML'}
          </button>

          <button
            className="btn btn-primary"
            style={{ padding: '7px 12px', fontSize: '0.78rem' }}
            onClick={onRunCycle}
            disabled={loadingAction !== null}
            title="Perform Full Automated Loop: Weather -> Predict -> Assess -> Alert"
          >
            <RefreshCw size={14} className={loadingAction === 'cycle' ? 'pulse-badge' : ''} />
            {loadingAction === 'cycle' ? 'Running...' : 'Run Full Cycle'}
          </button>
        </div>
      </div>
    </header>
  );
};
