import React, { useState, useRef, useEffect, useCallback } from 'react';
import {
  Camera, Upload, RotateCcw, Check, Sparkles, ShieldAlert, AlertTriangle,
  CheckCircle2, Download, History, Eye, RefreshCw, Pill, Leaf, Cpu,
  MapPin, User, FileText, Info, XCircle, ChevronRight, ScanLine, ShieldCheck
} from 'lucide-react';
import {
  API_BASE,
  fetchDiseaseModelStatus,
  analyzePlantDisease,
  fetchDiseaseScans,
} from '../api';

interface PlantDiseaseScannerProps {
  farmers?: any[];
  defaultCrop?: string;
  defaultStage?: string;
  onScanSaved?: () => void;
}

const CROP_OPTIONS = [
  'Rice',
  'Wheat',
  'Corn (Maize)',
  'Potato',
  'Tomato',
  'Bell Pepper',
  'Grape',
  'Apple',
  'Orange (Citrus)',
  'Peach',
  'Strawberry',
  'Squash',
  'Soybean',
  'Cherry',
  'Auto-Detect',
  'Cotton (Advisory Only)',
  'Sugarcane (Advisory Only)',
  'Pulses (Advisory Only)',
  'Chilli (Advisory Only)',
];

const GROWTH_STAGES = ['Seedling', 'Sowing', 'Vegetative', 'Flowering', 'Fruiting / Grain Fill', 'Harvesting'];
const PLANT_PARTS = ['Leaf', 'Stem', 'Root', 'Fruit'];

function getSeverityMeta(severity: string) {
  switch ((severity || '').toUpperCase()) {
    case 'NONE':
      return { color: '#10b981', bg: 'rgba(16, 185, 129, 0.15)', border: 'rgba(16, 185, 129, 0.45)', pct: 10, label: 'HEALTHY (NONE)' };
    case 'LOW':
      return { color: '#22d3ee', bg: 'rgba(34, 211, 238, 0.14)', border: 'rgba(34, 211, 238, 0.45)', pct: 28, label: 'LOW' };
    case 'MODERATE':
      return { color: '#fbbf24', bg: 'rgba(245, 158, 11, 0.15)', border: 'rgba(245, 158, 11, 0.45)', pct: 55, label: 'MODERATE' };
    case 'HIGH':
      return { color: '#fb923c', bg: 'rgba(249, 115, 22, 0.16)', border: 'rgba(249, 115, 22, 0.5)', pct: 78, label: 'HIGH' };
    case 'SEVERE':
      return { color: '#f87171', bg: 'rgba(239, 68, 68, 0.18)', border: 'rgba(239, 68, 68, 0.55)', pct: 95, label: 'SEVERE' };
    default:
      return { color: '#94a3b8', bg: 'rgba(148, 163, 184, 0.14)', border: 'rgba(148, 163, 184, 0.35)', pct: 0, label: 'UNKNOWN' };
  }
}

function getHealthBadge(status: string) {
  switch ((status || '').toUpperCase()) {
    case 'HEALTHY':
      return <span className="badge badge-green" style={{ fontSize: '0.78rem', padding: '5px 12px' }}><CheckCircle2 size={14} /> HEALTHY</span>;
    case 'INFECTED':
      return <span className="badge badge-red" style={{ fontSize: '0.78rem', padding: '5px 12px' }}><AlertTriangle size={14} /> INFECTED</span>;
    case 'INVALID_IMAGE':
      return <span className="badge badge-yellow" style={{ fontSize: '0.78rem', padding: '5px 12px' }}><XCircle size={14} /> INVALID / UNRECOGNIZED</span>;
    default:
      return <span className="badge badge-orange" style={{ fontSize: '0.78rem', padding: '5px 12px' }}><Info size={14} /> UNCERTAIN — RE-SCAN</span>;
  }
}

function ConfidenceRing({ value, status }: { value: number; status: string }) {
  const r = 38;
  const circ = 2 * Math.PI * r;
  const offset = circ - (Math.min(Math.max(value, 0), 100) / 100) * circ;
  const color = status === 'HEALTHY' ? '#10b981' : status === 'INFECTED' ? (value >= 75 ? '#38bdf8' : '#fbbf24') : '#94a3b8';
  return (
    <div style={{ position: 'relative', width: 96, height: 96, flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <svg width={96} height={96} style={{ transform: 'rotate(-90deg)' }}>
        <circle cx={48} cy={48} r={r} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={7} />
        <circle cx={48} cy={48} r={r} fill="none" stroke={color} strokeWidth={7}
          strokeDasharray={circ} strokeDashoffset={offset} strokeLinecap="round"
          style={{ transition: 'stroke-dashoffset 0.9s cubic-bezier(0.4, 0, 0.2, 1)' }} />
      </svg>
      <div style={{ position: 'absolute', textAlign: 'center' }}>
        <div style={{ fontSize: '1.15rem', fontWeight: 800, color }}>{value.toFixed(1)}%</div>
        <div style={{ fontSize: '0.56rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Confidence</div>
      </div>
    </div>
  );
}

export const PlantDiseaseScanner: React.FC<PlantDiseaseScannerProps> = ({
  farmers = [],
  defaultCrop = 'Rice',
  defaultStage = 'Vegetative',
  onScanSaved,
}) => {
  const [modelStatus, setModelStatus] = useState<any>(null);
  const [scans, setScans] = useState<any[]>([]);
  const [loadingHistory, setLoadingHistory] = useState(false);

  // Camera & image state
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);

  const [cameraActive, setCameraActive] = useState(false);
  const [cameraError, setCameraError] = useState<string | null>(null);
  const [capturedBlob, setCapturedBlob] = useState<Blob | null>(null);
  const [capturedPreviewUrl, setCapturedPreviewUrl] = useState<string | null>(null);
  const [photoConfirmed, setPhotoConfirmed] = useState(false);
  const [photoSource, setPhotoSource] = useState<'camera' | 'upload' | null>(null);

  // Crop & plant form state
  const [cropName, setCropName] = useState(defaultCrop);
  const [growthStage, setGrowthStage] = useState(defaultStage);
  const [plantPart, setPlantPart] = useState('Leaf');
  const [symptomsNote, setSymptomsNote] = useState('');
  const [location, setLocation] = useState('');
  const [selectedFarmerId, setSelectedFarmerId] = useState<string>('');
  const [saveToHistory, setSaveToHistory] = useState(true);

  // Analysis state
  const [analyzing, setAnalyzing] = useState(false);
  const [analysisError, setAnalysisError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [result, setResult] = useState<any | null>(null);
  const [resultImageUrl, setResultImageUrl] = useState<string | null>(null);
  const [activeView, setActiveView] = useState<'scanner' | 'history'>('scanner');

  // Stop camera stream cleanly
  const stopCamera = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setCameraActive(false);
  }, []);

  const loadHistory = useCallback(async () => {
    setLoadingHistory(true);
    try {
      const data = await fetchDiseaseScans();
      setScans(data || []);
    } catch {
      // silent
    } finally {
      setLoadingHistory(false);
    }
  }, []);

  useEffect(() => {
    fetchDiseaseModelStatus().then(setModelStatus).catch(() => {});
    loadHistory();
    return () => {
      stopCamera();
    };
  }, [stopCamera, loadHistory]);

  // Attach stream to video element when camera activates
  useEffect(() => {
    if (cameraActive && videoRef.current && streamRef.current) {
      videoRef.current.srcObject = streamRef.current;
      videoRef.current.play().catch(() => {});
    }
  }, [cameraActive]);

  // Open device camera (prefers rear camera on mobile devices)
  const handleOpenCamera = async () => {
    setCameraError(null);
    setAnalysisError(null);
    setSuccessMsg(null);

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setCameraError(
        'Camera API is unavailable in this browser or context. Please ensure you are using HTTPS (or localhost) with a supported browser, or upload an existing plant photograph below.'
      );
      return;
    }

    try {
      stopCamera();
      let stream: MediaStream;
      try {
        // Prefer rear/environment camera on mobile phones
        stream = await navigator.mediaDevices.getUserMedia({
          video: {
            facingMode: { ideal: 'environment' },
            width: { ideal: 1280 },
            height: { ideal: 720 },
          },
          audio: false,
        });
      } catch {
        // Fallback for desktops with only default webcam
        stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      }
      streamRef.current = stream;
      setCapturedBlob(null);
      setCapturedPreviewUrl(null);
      setPhotoConfirmed(false);
      setCameraActive(true);
    } catch (err: any) {
      let friendly = 'Unable to access your device camera.';
      if (err?.name === 'NotAllowedError' || err?.name === 'PermissionDeniedError') {
        friendly = 'Camera permission was denied. Please allow camera access in your browser settings, or upload an existing plant photograph below.';
      } else if (err?.name === 'NotFoundError' || err?.name === 'DevicesNotFoundError') {
        friendly = 'No camera was detected on this device. Please upload an existing plant photograph below.';
      } else if (err?.name === 'NotReadableError') {
        friendly = 'Your camera is currently in use by another application. Close the other app or upload an existing photograph.';
      }
      setCameraError(friendly);
    }
  };

  // Capture photo frame from live video
  const handleCapturePhoto = () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas) return;
    const w = video.videoWidth || 640;
    const h = video.videoHeight || 480;
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.drawImage(video, 0, 0, w, h);
    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        const url = URL.createObjectURL(blob);
        setCapturedBlob(blob);
        setCapturedPreviewUrl(url);
        setPhotoSource('camera');
        setPhotoConfirmed(false);
        stopCamera();
      },
      'image/jpeg',
      0.92
    );
  };

  // Handle file upload alternative
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setCameraError(null);
    setAnalysisError(null);
    setSuccessMsg(null);
    const file = e.target.files?.[0];
    if (!file) return;
    if (!['image/jpeg', 'image/jpg', 'image/png', 'image/webp'].includes(file.type)) {
      setAnalysisError('Please select a valid JPEG, PNG, or WebP photograph.');
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setAnalysisError('Selected image exceeds the 10 MB limit. Please choose a smaller photograph.');
      return;
    }
    stopCamera();
    const url = URL.createObjectURL(file);
    setCapturedBlob(file);
    setCapturedPreviewUrl(url);
    setPhotoSource('upload');
    setPhotoConfirmed(true);
    e.target.value = '';
  };

  // Retake photo
  const handleRetake = () => {
    setCapturedBlob(null);
    setCapturedPreviewUrl(null);
    setPhotoConfirmed(false);
    setAnalysisError(null);
    if (photoSource === 'camera') {
      handleOpenCamera();
    } else if (fileInputRef.current) {
      fileInputRef.current.click();
    }
  };

  // Analyze captured/uploaded photo with backend ONNX models
  const handleAnalyze = async () => {
    if (!capturedBlob) {
      setAnalysisError('Please capture or upload a plant photograph first.');
      return;
    }
    setAnalyzing(true);
    setAnalysisError(null);
    setSuccessMsg(null);
    try {
      const fd = new FormData();
      const filename = photoSource === 'camera' ? 'captured_plant.jpg' : (capturedBlob as File).name || 'uploaded_plant.jpg';
      fd.append('image', capturedBlob, filename);
      fd.append('crop_name', cropName);
      fd.append('growth_stage', growthStage);
      fd.append('plant_part', plantPart);
      if (symptomsNote.trim()) fd.append('symptoms_note', symptomsNote.trim());
      if (location.trim()) fd.append('location', location.trim());
      if (selectedFarmerId) fd.append('farmer_id', selectedFarmerId);
      fd.append('save_to_history', saveToHistory ? 'true' : 'false');

      const data = await analyzePlantDisease(fd);
      setResult(data);
      setResultImageUrl(data.image_url ? `${API_BASE}${data.image_url}` : capturedPreviewUrl);
      if (data.is_saved) {
        setSuccessMsg(`Analysis complete & saved to history (Scan #${data.scan_id}).`);
        loadHistory();
        onScanSaved?.();
      } else {
        setSuccessMsg('AI plant disease analysis completed.');
      }
    } catch (err: any) {
      setAnalysisError(err.message || 'Disease analysis failed. Please try again.');
    } finally {
      setAnalyzing(false);
    }
  };

  // View a previous scan from history
  const handleViewSavedScan = (scan: any) => {
    setResult(scan);
    setResultImageUrl(scan.image_url ? `${API_BASE}${scan.image_url}` : null);
    setActiveView('scanner');
    setSuccessMsg(`Loaded saved scan #${scan.id} from history.`);
    setAnalysisError(null);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const sevMeta = result ? getSeverityMeta(result.severity) : null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
      {/* Hidden canvas + file input */}
      <canvas ref={canvasRef} style={{ display: 'none' }} />
      <input
        ref={fileInputRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        style={{ display: 'none' }}
        onChange={handleFileChange}
      />

      {/* Top Module Banner */}
      <div className="glass-card" style={{
        background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.14), rgba(6, 182, 212, 0.12))',
        border: '1px solid rgba(16, 185, 129, 0.35)',
        display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 16,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <div style={{
            width: 50, height: 50, borderRadius: 12,
            background: 'linear-gradient(135deg, #10b981, #0891b2)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            boxShadow: '0 6px 20px rgba(16, 185, 129, 0.35)',
          }}>
            <ScanLine size={26} color="#fff" />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
              <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: '#f8fafc', margin: 0 }}>
                AI Plant Disease Detection &amp; Crop Recovery Advisor
              </h2>
              <span className={`badge ${modelStatus?.ready ? 'badge-green' : 'badge-yellow'}`} style={{ fontSize: '0.68rem' }}>
                {modelStatus?.ready ? '3 ONNX MODELS READY' : 'INITIALIZING'}
              </span>
            </div>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: 3 }}>
              Genuine Neural-Network Inference: MobileNetV3-Large (Rice Specialist) &bull; ViT-Tiny (Rice/Wheat/Corn/Potato) &bull; MobileNetV2 (PlantVillage 38 Classes)
            </p>
          </div>
        </div>

        {/* Sub-view switcher */}
        <div style={{ display: 'flex', gap: 6, background: 'rgba(10, 15, 29, 0.65)', padding: 4, borderRadius: 10, border: '1px solid var(--border-subtle)' }}>
          <button
            className={`btn ${activeView === 'scanner' ? 'btn-emerald' : 'btn-secondary'}`}
            style={{ padding: '7px 14px', fontSize: '0.8rem', border: 'none' }}
            onClick={() => setActiveView('scanner')}
          >
            <Camera size={14} /> Camera Scanner
          </button>
          <button
            className={`btn ${activeView === 'history' ? 'btn-emerald' : 'btn-secondary'}`}
            style={{ padding: '7px 14px', fontSize: '0.8rem', border: 'none' }}
            onClick={() => { setActiveView('history'); loadHistory(); }}
          >
            <History size={14} /> Scan History ({scans.length})
          </button>
        </div>
      </div>

      {/* Notifications */}
      {successMsg && (
        <div style={{
          padding: '12px 16px', borderRadius: 10,
          background: 'rgba(16, 185, 129, 0.14)', border: '1px solid rgba(16, 185, 129, 0.4)',
          color: '#34d399', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: 8,
        }}>
          <CheckCircle2 size={16} /> {successMsg}
        </div>
      )}

      {(cameraError || analysisError) && (
        <div style={{
          padding: '12px 16px', borderRadius: 10,
          background: 'rgba(239, 68, 68, 0.14)', border: '1px solid rgba(239, 68, 68, 0.4)',
          color: '#fca5a5', fontSize: '0.85rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 10,
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <AlertTriangle size={16} style={{ flexShrink: 0 }} />
            <span>{cameraError || analysisError}</span>
          </div>
          {cameraError && (
            <button className="btn btn-secondary" style={{ fontSize: '0.78rem', padding: '5px 12px' }} onClick={() => fileInputRef.current?.click()}>
              <Upload size={14} /> Upload Image Instead
            </button>
          )}
        </div>
      )}

      {activeView === 'history' ? (
        /* ──── SCAN HISTORY VIEW ──── */
        <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
          <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <History size={18} color="#22d3ee" />
              <h3 style={{ fontSize: '1rem', fontWeight: 700, margin: 0 }}>Previous Plant Scans &amp; Treatment History</h3>
            </div>
            <button className="btn btn-secondary" style={{ fontSize: '0.78rem', padding: '5px 12px' }} onClick={loadHistory}>
              <RefreshCw size={13} /> Refresh
            </button>
          </div>

          {loadingHistory ? (
            <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)' }}>Loading scan history...</div>
          ) : scans.length === 0 ? (
            <div style={{ padding: 48, textAlign: 'center', color: 'var(--text-dim)' }}>
              <Camera size={40} style={{ opacity: 0.35, marginBottom: 12 }} />
              <p>No plant disease scans saved yet. Capture or upload a plant leaf photograph to get started.</p>
            </div>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table className="custom-table">
                <thead>
                  <tr>
                    <th>Photo</th>
                    <th>Crop / Part</th>
                    <th>Detected Disease</th>
                    <th>Status / Confidence</th>
                    <th>Severity</th>
                    <th>Farmer</th>
                    <th>Date</th>
                    <th style={{ textAlign: 'right' }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {scans.map((s) => {
                    const sm = getSeverityMeta(s.severity);
                    return (
                      <tr key={s.id}>
                        <td>
                          {s.image_url ? (
                            <img
                              src={`${API_BASE}${s.image_url}`}
                              alt={s.detected_disease}
                              style={{ width: 52, height: 52, objectFit: 'cover', borderRadius: 8, border: '1px solid var(--border-subtle)' }}
                            />
                          ) : (
                            <div style={{ width: 52, height: 52, borderRadius: 8, background: 'rgba(255,255,255,0.05)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                              <Leaf size={18} color="var(--text-dim)" />
                            </div>
                          )}
                        </td>
                        <td>
                          <div style={{ fontWeight: 700 }}>{s.crop_name}</div>
                          <div style={{ fontSize: '0.73rem', color: 'var(--text-muted)' }}>{s.growth_stage} &bull; {s.plant_part}</div>
                        </td>
                        <td>
                          <div style={{ fontWeight: 600, color: '#f8fafc', maxWidth: 220 }}>{s.detected_disease}</div>
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>{s.model_architecture}</div>
                        </td>
                        <td>
                          <div>{getHealthBadge(s.health_status)}</div>
                          <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', marginTop: 4, color: '#38bdf8' }}>
                            {Number(s.confidence).toFixed(1)}%
                          </div>
                        </td>
                        <td>
                          <span style={{
                            fontSize: '0.72rem', fontWeight: 700, padding: '3px 9px', borderRadius: 999,
                            color: sm.color, background: sm.bg, border: `1px solid ${sm.border}`,
                          }}>
                            {sm.label}
                          </span>
                        </td>
                        <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                          {s.farmer_name || 'Walk-in'}
                        </td>
                        <td style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>
                          {s.created_at ? new Date(s.created_at).toLocaleString() : '—'}
                        </td>
                        <td style={{ textAlign: 'right' }}>
                          <div style={{ display: 'flex', gap: 6, justifyContent: 'flex-end' }}>
                            <button className="btn btn-secondary" style={{ padding: '5px 10px', fontSize: '0.74rem' }} onClick={() => handleViewSavedScan(s)}>
                              <Eye size={13} /> View
                            </button>
                            <a
                              href={`${API_BASE}${s.report_url}`}
                              className="btn btn-primary"
                              style={{ padding: '5px 10px', fontSize: '0.74rem', textDecoration: 'none' }}
                              download
                            >
                              <Download size={13} /> PDF
                            </a>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      ) : (
        /* ──── MAIN SCANNER & RESULTS VIEW ──── */
        <>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: 20, alignItems: 'start' }}>
            {/* LEFT: Camera Preview & Upload Panel */}
            <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
                <h3 style={{ fontSize: '1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: 8, margin: 0, color: '#22d3ee' }}>
                  <Camera size={18} /> Step 1: Capture or Upload Plant Photo
                </h3>
                {capturedPreviewUrl && (
                  <span className="badge badge-green" style={{ fontSize: '0.68rem' }}>
                    {photoSource === 'camera' ? 'CAMERA PHOTO READY' : 'UPLOADED IMAGE READY'}
                  </span>
                )}
              </div>

              {/* Action Buttons */}
              <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                <button
                  type="button"
                  className="btn btn-emerald"
                  onClick={handleOpenCamera}
                  style={{ flex: '1 1 210px', padding: '12px 16px', fontSize: '0.92rem' }}
                >
                  📷 Open Camera – Scan Your Plant
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => fileInputRef.current?.click()}
                  style={{ flex: '1 1 160px', padding: '12px 14px', fontSize: '0.88rem' }}
                >
                  <Upload size={16} /> Upload Photo
                </button>
              </div>

              {/* Large Camera / Image Preview Viewport */}
              <div style={{
                position: 'relative',
                width: '100%',
                minHeight: 300,
                borderRadius: 12,
                overflow: 'hidden',
                background: 'rgba(5, 10, 22, 0.9)',
                border: cameraActive ? '2px solid #22d3ee' : '1px dashed rgba(148, 163, 184, 0.3)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}>
                {cameraActive ? (
                  <>
                    <video
                      ref={videoRef}
                      playsInline
                      muted
                      autoPlay
                      style={{ width: '100%', maxHeight: 420, objectFit: 'cover', display: 'block' }}
                    />
                    {/* Framing Overlay */}
                    <div style={{
                      position: 'absolute', inset: '14%',
                      border: '2px dashed rgba(34, 211, 238, 0.7)',
                      borderRadius: 16, pointerEvents: 'none',
                      boxShadow: 'inset 0 0 24px rgba(16, 185, 129, 0.12)',
                    }} />
                    <div style={{
                      position: 'absolute', bottom: 12, left: 0, right: 0,
                      display: 'flex', justifyContent: 'center', gap: 10, padding: '0 12px',
                    }}>
                      <button
                        type="button"
                        className="btn btn-emerald"
                        onClick={handleCapturePhoto}
                        style={{ padding: '10px 22px', fontSize: '0.92rem', boxShadow: '0 4px 20px rgba(0,0,0,0.6)' }}
                      >
                        <Camera size={18} /> Capture Photo
                      </button>
                      <button
                        type="button"
                        className="btn btn-danger"
                        onClick={stopCamera}
                        style={{ padding: '10px 16px' }}
                      >
                        Cancel
                      </button>
                    </div>
                  </>
                ) : capturedPreviewUrl ? (
                  <img
                    src={capturedPreviewUrl}
                    alt="Captured plant preview"
                    style={{ width: '100%', maxHeight: 420, objectFit: 'contain', display: 'block' }}
                  />
                ) : (
                  <div style={{ textAlign: 'center', padding: '36px 20px', color: 'var(--text-dim)' }}>
                    <Leaf size={46} color="#10b981" style={{ opacity: 0.45, marginBottom: 12 }} />
                    <div style={{ fontWeight: 600, color: 'var(--text-muted)', marginBottom: 6 }}>
                      No Plant Image Selected Yet
                    </div>
                    <p style={{ fontSize: '0.8rem', maxWidth: 320, margin: '0 auto', lineHeight: 1.5 }}>
                      Click <strong>Open Camera – Scan Your Plant</strong> to capture a clear, close-up photograph of an affected leaf in natural daylight, or upload an existing photo (JPEG, PNG, WebP).
                    </p>
                  </div>
                )}
              </div>

              {/* Retake / Use Photo Options after Capture */}
              {capturedPreviewUrl && !cameraActive && (
                <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                  <button type="button" className="btn btn-secondary" onClick={handleRetake} style={{ flex: 1 }}>
                    <RotateCcw size={15} /> Retake Photo
                  </button>
                  <button
                    type="button"
                    className={photoConfirmed ? 'btn btn-emerald' : 'btn btn-primary'}
                    onClick={() => setPhotoConfirmed(true)}
                    style={{ flex: 1 }}
                  >
                    <Check size={15} /> {photoConfirmed ? 'Photo Selected ✓' : 'Use Photo'}
                  </button>
                </div>
              )}

              {/* Quick photography tip */}
              <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'flex', gap: 8, alignItems: 'flex-start', background: 'rgba(15, 23, 42, 0.55)', padding: '10px 12px', borderRadius: 8, border: '1px solid var(--border-subtle)' }}>
                <Info size={14} color="#22d3ee" style={{ flexShrink: 0, marginTop: 2 }} />
                <span>
                  <strong>Best accuracy tips:</strong> Hold camera 15–25 cm from a single affected leaf, ensure bright natural daylight, keep lesions centered, and avoid blurry or dark shadows. Rear camera is automatically preferred on mobile devices.
                </span>
              </div>
            </div>

            {/* RIGHT: Crop Information & Analyze Form */}
            <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              <h3 style={{ fontSize: '1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: 8, margin: 0, color: '#34d399' }}>
                <Leaf size={18} /> Step 2: Crop &amp; Plant Information
              </h3>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 12 }}>
                <div>
                  <label style={{ display: 'block', fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 5 }}>
                    Crop Name *
                  </label>
                  <select className="form-select" value={cropName} onChange={(e) => setCropName(e.target.value)}>
                    {CROP_OPTIONS.map((c) => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 5 }}>
                    Growth Stage *
                  </label>
                  <select className="form-select" value={growthStage} onChange={(e) => setGrowthStage(e.target.value)}>
                    {GROWTH_STAGES.map((s) => <option key={s} value={s}>{s}</option>)}
                  </select>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 12 }}>
                <div>
                  <label style={{ display: 'block', fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 5 }}>
                    Affected Plant Part *
                  </label>
                  <select className="form-select" value={plantPart} onChange={(e) => setPlantPart(e.target.value)}>
                    {PLANT_PARTS.map((p) => <option key={p} value={p}>{p}</option>)}
                  </select>
                </div>

                <div>
                  <label style={{ display: 'flex', alignItems: 'center', gap: 4, fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 5 }}>
                    <User size={12} /> Link Farmer (Optional)
                  </label>
                  <select className="form-select" value={selectedFarmerId} onChange={(e) => setSelectedFarmerId(e.target.value)}>
                    <option value="">Walk-in / Unlinked</option>
                    {farmers.map((f) => (
                      <option key={f.id} value={f.id}>{f.full_name} ({f.district_name})</option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label style={{ display: 'flex', alignItems: 'center', gap: 4, fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 5 }}>
                  <MapPin size={12} /> Location (Optional)
                </label>
                <input
                  type="text"
                  className="form-input"
                  placeholder="Village, Mandal, District or State (e.g., Guntur, AP)"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 5 }}>
                  Visible Symptoms Description (Optional)
                </label>
                <textarea
                  className="form-input"
                  rows={2}
                  placeholder="e.g., Brown spindle-shaped spots spreading on lower leaves after 3 days of rain..."
                  value={symptomsNote}
                  onChange={(e) => setSymptomsNote(e.target.value)}
                  style={{ resize: 'vertical' }}
                />
              </div>

              <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.82rem', color: 'var(--text-muted)', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={saveToHistory}
                  onChange={(e) => setSaveToHistory(e.target.checked)}
                  style={{ accentColor: '#10b981', width: 16, height: 16 }}
                />
                Save scan photo &amp; analysis report to database history
              </label>

              <button
                type="button"
                className="btn btn-primary"
                onClick={handleAnalyze}
                disabled={analyzing || !capturedBlob}
                style={{
                  width: '100%', padding: '14px', fontSize: '0.98rem',
                  background: 'linear-gradient(135deg, #0891b2, #10b981)',
                  boxShadow: '0 6px 20px rgba(8, 145, 178, 0.35)',
                }}
              >
                {analyzing ? (
                  <span style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <span style={{ width: 18, height: 18, border: '2px solid #fff', borderTop: '2px solid transparent', borderRadius: '50%', animation: 'krSpin 0.8s linear infinite' }} />
                    Running ONNX Neural Network Analysis...
                  </span>
                ) : (
                  <><Sparkles size={18} /> Analyze Plant Using AI</>
                )}
              </button>
              <style>{`@keyframes krSpin { to { transform: rotate(360deg); } }`}</style>

              {/* Supported models summary box */}
              {modelStatus?.models && (
                <div style={{ padding: '12px 14px', borderRadius: 10, background: 'rgba(10, 15, 29, 0.65)', border: '1px solid var(--border-subtle)', fontSize: '0.74rem', color: 'var(--text-dim)' }}>
                  <div style={{ fontWeight: 700, color: '#22d3ee', marginBottom: 6, display: 'flex', alignItems: 'center', gap: 6 }}>
                    <Cpu size={13} /> Active Local AI Vision Models (ONNX Runtime)
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
                    {Object.entries(modelStatus.models).map(([k, m]: [string, any]) => (
                      <div key={k} style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}>
                        <span style={{ color: 'var(--text-muted)' }}>{m.name}</span>
                        <span style={{ fontFamily: 'var(--font-mono)', color: m.available ? '#34d399' : '#f87171', whiteSpace: 'nowrap' }}>
                          {m.available ? `${m.size_mb} MB ✓` : 'Missing'}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* ──── AI ANALYSIS RESULTS SECTION ──── */}
          {result && sevMeta && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 18, marginTop: 6 }}>
              {/* Transparency / Out-of-scope / Safety Warnings */}
              {result.out_of_scope_warning && (
                <div style={{ padding: '14px 18px', borderRadius: 12, background: 'rgba(245, 158, 11, 0.14)', border: '1px solid rgba(245, 158, 11, 0.45)', color: '#fbbf24', fontSize: '0.84rem', display: 'flex', gap: 10, alignItems: 'flex-start' }}>
                  <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
                  <span>{result.out_of_scope_warning}</span>
                </div>
              )}
              {result.confirmation_prompt && (
                <div style={{ padding: '14px 18px', borderRadius: 12, background: 'rgba(56, 189, 248, 0.12)', border: '1px solid rgba(56, 189, 248, 0.4)', color: '#7dd3fc', fontSize: '0.84rem', display: 'flex', gap: 10, alignItems: 'flex-start' }}>
                  <Info size={18} style={{ flexShrink: 0, marginTop: 2 }} />
                  <span>{result.confirmation_prompt}</span>
                </div>
              )}
              {result.plant_part_note && (
                <div style={{ padding: '10px 14px', borderRadius: 8, background: 'rgba(148, 163, 184, 0.1)', border: '1px solid var(--border-subtle)', color: 'var(--text-muted)', fontSize: '0.78rem' }}>
                  ℹ️ {result.plant_part_note}
                </div>
              )}

              {/* Card 1: Photo Alongside Disease Prediction */}
              <div className="glass-card" style={{ border: `1px solid ${sevMeta.border}` }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 16 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
                    <h3 style={{ fontSize: '1.15rem', fontWeight: 800, margin: 0 }}>
                      AI Disease Detection Result
                    </h3>
                    {getHealthBadge(result.health_status)}
                  </div>
                  <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                    {result.report_url && (
                      <a
                        href={`${API_BASE}${result.report_url}`}
                        className="btn btn-primary"
                        style={{ padding: '7px 14px', fontSize: '0.8rem', textDecoration: 'none' }}
                        download
                      >
                        <Download size={14} /> Download PDF Report
                      </a>
                    )}
                    <button className="btn btn-secondary" style={{ padding: '7px 14px', fontSize: '0.8rem' }} onClick={() => setActiveView('history')}>
                      <History size={14} /> View History
                    </button>
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 20, alignItems: 'start' }}>
                  {/* Analyzed Image */}
                  <div style={{ borderRadius: 12, overflow: 'hidden', background: 'rgba(5, 10, 22, 0.85)', border: '1px solid var(--border-subtle)' }}>
                    {resultImageUrl ? (
                      <img src={resultImageUrl} alt="Analyzed plant" style={{ width: '100%', maxHeight: 340, objectFit: 'contain', display: 'block' }} />
                    ) : (
                      <div style={{ padding: 48, textAlign: 'center', color: 'var(--text-dim)' }}>No preview image</div>
                    )}
                    <div style={{ padding: '8px 12px', fontSize: '0.74rem', color: 'var(--text-muted)', display: 'flex', justifyContent: 'space-between', borderTop: '1px solid var(--border-subtle)' }}>
                      <span>Crop: <strong>{result.crop_name}</strong> ({result.plant_part})</span>
                      <span>Stage: <strong>{result.growth_stage}</strong></span>
                    </div>
                  </div>

                  {/* Disease Diagnosis Details */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 16, flexWrap: 'wrap' }}>
                      <div style={{ flex: 1, minWidth: 180 }}>
                        <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                          Detected Disease / Condition
                        </div>
                        <div style={{ fontSize: '1.35rem', fontWeight: 800, color: result.is_healthy ? '#34d399' : '#f8fafc', marginTop: 2 }}>
                          {result.detected_disease}
                        </div>
                        {result.pathogen && result.pathogen !== 'Not applicable' && (
                          <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', fontStyle: 'italic', marginTop: 2 }}>
                            Pathogen / Cause: {result.pathogen}
                          </div>
                        )}
                      </div>
                      <ConfidenceRing value={Number(result.confidence || 0)} status={result.health_status} />
                    </div>

                    {/* Severity Indicator Bar */}
                    <div style={{ padding: '12px 14px', borderRadius: 10, background: sevMeta.bg, border: `1px solid ${sevMeta.border}` }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                        <span style={{ fontSize: '0.74rem', fontWeight: 700, color: sevMeta.color, textTransform: 'uppercase' }}>
                          Disease Severity Classification (Advisory)
                        </span>
                        <span style={{ fontSize: '0.82rem', fontWeight: 800, color: sevMeta.color }}>
                          {sevMeta.label}
                          {result.severity_details?.discolored_area_pct != null ? ` (~${result.severity_details.discolored_area_pct}% discolored foliage)` : ''}
                        </span>
                      </div>
                      <div style={{ height: 8, borderRadius: 4, background: 'rgba(0,0,0,0.3)', overflow: 'hidden' }}>
                        <div style={{ width: `${sevMeta.pct}%`, height: '100%', background: sevMeta.color, borderRadius: 4, transition: 'width 0.8s ease' }} />
                      </div>
                      <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: 5 }}>
                        {result.severity_details?.method || result.recovery?.severity_method || 'Estimated visually from the submitted image — verify in field.'}
                      </div>
                    </div>

                    {/* Visible Symptoms */}
                    {result.visible_symptoms?.length > 0 && (
                      <div>
                        <div style={{ fontSize: '0.74rem', fontWeight: 700, color: '#22d3ee', textTransform: 'uppercase', marginBottom: 6 }}>
                          Characteristic Visible Symptoms
                        </div>
                        <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.82rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                          {result.visible_symptoms.map((sym: string, i: number) => <li key={i}>{sym}</li>)}
                        </ul>
                      </div>
                    )}

                    {/* Top Class Probabilities */}
                    {result.top_predictions?.length > 0 && (
                      <div style={{ padding: '10px 12px', borderRadius: 8, background: 'rgba(10, 15, 29, 0.55)', border: '1px solid var(--border-subtle)' }}>
                        <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-dim)', textTransform: 'uppercase', marginBottom: 8 }}>
                          Model Output Probabilities (Softmax)
                        </div>
                        {result.top_predictions.slice(0, 4).map((p: any, i: number) => (
                          <div key={i} style={{ marginBottom: 6 }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: 2 }}>
                              <span style={{ color: i === 0 ? '#f8fafc' : 'var(--text-muted)', fontWeight: i === 0 ? 700 : 400 }}>
                                {p.display_name || p.label}
                              </span>
                              <span style={{ fontFamily: 'var(--font-mono)', color: i === 0 ? '#34d399' : 'var(--text-dim)' }}>
                                {Number(p.confidence).toFixed(2)}%
                              </span>
                            </div>
                            <div style={{ height: 5, borderRadius: 3, background: 'rgba(255,255,255,0.06)' }}>
                              <div style={{ width: `${Math.min(Number(p.confidence), 100)}%`, height: '100%', borderRadius: 3, background: i === 0 ? 'linear-gradient(90deg,#10b981,#22d3ee)' : 'rgba(148,163,184,0.4)' }} />
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Model Attribution */}
                    <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', lineHeight: 1.5 }}>
                      <strong>Model:</strong> {result.model_used} ({result.model_architecture})
                      {result.inference_time_ms != null && <> &bull; <strong>Inference:</strong> {result.inference_time_ms} ms</>}
                      {result.training_datasets && <><br /><strong>Training Data:</strong> {result.training_datasets}</>}
                    </div>
                  </div>
                </div>
              </div>

              {/* Card 2: AI-Powered Treatment & Pesticide Recommendation */}
              <div className="glass-card" style={{ border: '1px solid rgba(16, 185, 129, 0.35)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 14 }}>
                  <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: 0, display: 'flex', alignItems: 'center', gap: 8, color: '#34d399' }}>
                    <Pill size={20} /> AI-Powered Treatment &amp; Pesticide Recommendation
                  </h3>
                  <span className="badge badge-neutral" style={{ fontSize: '0.68rem' }}>
                    {result.treatment?.reference_source || 'Verified Extension Guidance'}
                  </span>
                </div>

                {/* Key Treatment Table */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 12, marginBottom: 16 }}>
                  <div style={{ padding: '12px 14px', borderRadius: 10, background: 'rgba(10, 15, 29, 0.65)', border: '1px solid var(--border-subtle)' }}>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>1. Detected Disease</div>
                    <div style={{ fontSize: '0.92rem', fontWeight: 700, color: '#f8fafc', marginTop: 3 }}>
                      {result.treatment?.detected_disease || result.detected_disease}
                    </div>
                  </div>

                  <div style={{ padding: '12px 14px', borderRadius: 10, background: 'rgba(10, 15, 29, 0.65)', border: '1px solid var(--border-subtle)' }}>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>4. Treatment Category</div>
                    <div style={{ fontSize: '0.92rem', fontWeight: 700, color: '#22d3ee', marginTop: 3 }}>
                      {result.treatment?.treatment_category || '—'}
                    </div>
                  </div>

                  <div style={{ padding: '12px 14px', borderRadius: 10, background: result.treatment?.chemical_applicable ? 'rgba(16, 185, 129, 0.1)' : 'rgba(148, 163, 184, 0.08)', border: `1px solid ${result.treatment?.chemical_applicable ? 'rgba(16, 185, 129, 0.35)' : 'var(--border-subtle)'}` }}>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>2. Recommended Pesticide / Fungicide</div>
                    <div style={{ fontSize: '0.88rem', fontWeight: 700, color: result.treatment?.chemical_applicable ? '#34d399' : '#e2e8f0', marginTop: 3 }}>
                      {result.treatment?.recommended_pesticide_or_fungicide || 'None'}
                    </div>
                  </div>

                  <div style={{ padding: '12px 14px', borderRadius: 10, background: 'rgba(10, 15, 29, 0.65)', border: '1px solid var(--border-subtle)' }}>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>3. Active Ingredient</div>
                    <div style={{ fontSize: '0.88rem', fontWeight: 700, color: '#a78bfa', marginTop: 3 }}>
                      {result.treatment?.active_ingredient || 'N/A'}
                    </div>
                  </div>
                </div>

                {/* Application Instructions */}
                <div style={{ padding: '13px 16px', borderRadius: 10, background: 'rgba(8, 145, 178, 0.1)', border: '1px solid rgba(34, 211, 238, 0.3)', marginBottom: 16 }}>
                  <div style={{ fontSize: '0.72rem', fontWeight: 700, color: '#22d3ee', textTransform: 'uppercase', marginBottom: 4 }}>
                    5. Application Instructions (Approved Product Label)
                  </div>
                  <div style={{ fontSize: '0.85rem', color: '#f1f5f9', lineHeight: 1.55 }}>
                    {result.treatment?.application_instructions}
                  </div>
                </div>

                {/* 4-Panel Structured Control Guidance */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 14 }}>
                  <div style={{ padding: '14px', borderRadius: 10, background: 'rgba(245, 158, 11, 0.08)', border: '1px solid rgba(245, 158, 11, 0.28)' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: '#fbbf24', textTransform: 'uppercase', marginBottom: 8, display: 'flex', alignItems: 'center', gap: 6 }}>
                      <ShieldAlert size={14} /> 6. Safety Precautions
                    </div>
                    <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                      {(result.treatment?.treatment_precautions || []).map((item: string, i: number) => <li key={i}>{item}</li>)}
                    </ul>
                  </div>

                  <div style={{ padding: '14px', borderRadius: 10, background: 'rgba(16, 185, 129, 0.08)', border: '1px solid rgba(16, 185, 129, 0.28)' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: '#34d399', textTransform: 'uppercase', marginBottom: 8, display: 'flex', alignItems: 'center', gap: 6 }}>
                      <Leaf size={14} /> 7. Non-Chemical Control Methods
                    </div>
                    <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                      {(result.treatment?.non_chemical_control_methods || []).map((item: string, i: number) => <li key={i}>{item}</li>)}
                    </ul>
                  </div>

                  <div style={{ padding: '14px', borderRadius: 10, background: 'rgba(56, 189, 248, 0.08)', border: '1px solid rgba(56, 189, 248, 0.28)' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: '#38bdf8', textTransform: 'uppercase', marginBottom: 8, display: 'flex', alignItems: 'center', gap: 6 }}>
                      <ShieldCheck size={14} /> 8. Prevention Measures
                    </div>
                    <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                      {(result.treatment?.prevention_measures || []).map((item: string, i: number) => <li key={i}>{item}</li>)}
                    </ul>
                  </div>

                  <div style={{ padding: '14px', borderRadius: 10, background: 'rgba(168, 85, 247, 0.08)', border: '1px solid rgba(168, 85, 247, 0.28)' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: '#c084fc', textTransform: 'uppercase', marginBottom: 8, display: 'flex', alignItems: 'center', gap: 6 }}>
                      <Eye size={14} /> 9. Follow-Up Monitoring
                    </div>
                    <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.8rem', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                      {(result.treatment?.follow_up_monitoring || []).map((item: string, i: number) => <li key={i}>{item}</li>)}
                    </ul>
                  </div>
                </div>
              </div>

              {/* Card 3: Expected Crop Recovery & Health Status */}
              <div className="glass-card" style={{ border: '1px solid rgba(34, 211, 238, 0.35)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 14 }}>
                  <h3 style={{ fontSize: '1.08rem', fontWeight: 800, margin: 0, display: 'flex', alignItems: 'center', gap: 8, color: '#22d3ee' }}>
                    <FileText size={19} /> Expected Crop Recovery &amp; Health Status
                  </h3>
                  <span className="badge badge-yellow" style={{ fontSize: '0.68rem' }}>
                    ADVISORY ESTIMATE (NOT GUARANTEED ML PREDICTION)
                  </span>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 12, marginBottom: 14 }}>
                  <div style={{ padding: '12px 14px', borderRadius: 10, background: 'rgba(10, 15, 29, 0.65)', border: '1px solid var(--border-subtle)' }}>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Current Plant Health Status</div>
                    <div style={{ marginTop: 6 }}>{getHealthBadge(result.health_status)}</div>
                  </div>
                  <div style={{ padding: '12px 14px', borderRadius: 10, background: 'rgba(10, 15, 29, 0.65)', border: '1px solid var(--border-subtle)' }}>
                    <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Detected Disease Severity</div>
                    <div style={{ fontSize: '1rem', fontWeight: 800, color: sevMeta.color, marginTop: 6 }}>
                      {sevMeta.label}
                    </div>
                  </div>
                </div>

                <div style={{ padding: '14px 16px', borderRadius: 10, background: 'rgba(10, 15, 29, 0.6)', border: '1px solid var(--border-subtle)', marginBottom: 14 }}>
                  <div style={{ fontSize: '0.72rem', fontWeight: 700, color: '#34d399', textTransform: 'uppercase', marginBottom: 4 }}>
                    Expected Recovery Outlook (Advisory)
                  </div>
                  <p style={{ fontSize: '0.85rem', color: '#f1f5f9', lineHeight: 1.55, margin: 0 }}>
                    {result.recovery?.recovery_outlook}
                  </p>
                </div>

                {result.recovery?.recovery_actions?.length > 0 && (
                  <div>
                    <div style={{ fontSize: '0.72rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: 6 }}>
                      Recommended Recovery Actions
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                      {result.recovery.recovery_actions.map((act: string, i: number) => (
                        <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '8px 12px', borderRadius: 8, background: 'rgba(15, 23, 42, 0.6)', border: '1px solid var(--border-subtle)', fontSize: '0.83rem' }}>
                          <ChevronRight size={14} color="#22d3ee" />
                          <span>{act}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <div style={{ marginTop: 14, padding: '10px 14px', borderRadius: 8, background: 'rgba(245, 158, 11, 0.08)', border: '1px solid rgba(245, 158, 11, 0.25)', fontSize: '0.75rem', color: '#fbbf24' }}>
                  <strong>Regulatory &amp; Scientific Notice:</strong> {result.recovery?.advisory_disclaimer} Always consult your local Krishi Vigyan Kendra (KVK) or certified agricultural extension officer before applying agrochemicals. No pesticide brand names, rates, or schedules are fabricated by this platform.
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default PlantDiseaseScanner;
