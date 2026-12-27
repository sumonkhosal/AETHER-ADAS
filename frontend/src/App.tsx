import React, { useCallback, useEffect, useRef, useState } from 'react'
import { Cpu, Loader2, Radio } from 'lucide-react'
import { BevLabPanel } from './components/BevLabPanel'
import { DepthLabPanel } from './components/DepthLabPanel'
import { MathXRayModal } from './components/MathXRayModal'
import { PlaybackBar } from './components/PlaybackBar'
import { TacticalWorld3D } from './components/TacticalWorld3D'
import { TelemetrySidebar } from './components/TelemetrySidebar'
import { TopBar } from './components/TopBar'
import { VideoStreamCanvas } from './components/VideoStreamCanvas'
import { ViewportCanvas } from './components/ViewportCanvas'
import type { LayoutMode, PipelineConfig, ScenarioItem, TelemetryData } from './types'
import { cockpitAudio } from './utils/audio'

export default function App() {
  const [telemetry, setTelemetry] = useState<TelemetryData | null>(null)
  const [scenarios, setScenarios] = useState<ScenarioItem[]>([])
  const [layout, setLayout] = useState<LayoutMode>('matrix')
  const [selectedEntityId, setSelectedEntityId] = useState<string | null>(null)
  const [audioEnabled, setAudioEnabled] = useState(false)
  const [mathOpen, setMathOpen] = useState(false)
  const [toast, setToast] = useState<string | null>(null)

  const fileInputRef = useRef<HTMLInputElement | null>(null)
  const audioRef = useRef(audioEnabled)
  audioRef.current = audioEnabled

  const showToast = useCallback((msg: string) => {
    setToast(msg)
    window.setTimeout(() => {
      setToast((prev) => (prev === msg ? null : prev))
    }, 3600)
  }, [])

  const fetchScenarios = useCallback(async () => {
    try {
      const res = await fetch('/api/scenarios')
      if (res.ok) {
        const data = await res.json()
        setScenarios(data.scenarios || [])
      }
    } catch {
      // ignore until backend ready
    }
  }, [])

  // WebSocket live telemetry stream with auto-reconnect
  useEffect(() => {
    let ws: WebSocket | null = null
    let closed = false
    let retryTimer: number | null = null

    const connect = () => {
      if (closed) return
      const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
      const url = `${proto}//${window.location.host}/ws/telemetry`
      ws = new WebSocket(url)
      ws.onopen = () => {
        fetchScenarios()
      }
      ws.onmessage = (ev) => {
        try {
          const data: TelemetryData = JSON.parse(ev.data)
          setTelemetry(data)
          if (audioRef.current && data.ready && data.playing) {
            const lvl = data.situation?.alert_level
            if (lvl === 'CRITICAL_AEB' || lvl === 'WARNING') {
              cockpitAudio.playAlert(lvl)
            }
          }
        } catch {
          // ignore malformed packet
        }
      }
      ws.onclose = () => {
        if (!closed) {
          retryTimer = window.setTimeout(connect, 900)
        }
      }
      ws.onerror = () => {
        ws?.close()
      }
    }

    connect()
    return () => {
      closed = true
      if (retryTimer) window.clearTimeout(retryTimer)
      ws?.close()
    }
  }, [fetchScenarios])

  const apiPost = useCallback(async (url: string, body?: unknown) => {
    const res = await fetch(url, {
      method: 'POST',
      headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    })
    return res.json()
  }, [])

  const handleUpdateConfig = useCallback(async (patch: Partial<PipelineConfig>) => {
    try {
      await fetch('/api/config', {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(patch),
      })
    } catch {
      // ignore
    }
  }, [])

  const handlePlayback = useCallback(
    async (action: string, extra?: { frame?: number; delta?: number }) => {
      await apiPost('/api/playback', { action, ...extra })
    },
    [apiPost],
  )

  const handleSelectEntity = useCallback(
    async (id: string | null) => {
      setSelectedEntityId(id)
      try {
        await apiPost('/api/entity/select', { entity_id: id })
      } catch {
        // local state already updated
      }
    },
    [apiPost],
  )

  const handleSelectScenario = useCallback(
    async (path: string) => {
      const res = await apiPost('/api/source/video', { path })
      if (res.ok) {
        setSelectedEntityId(null)
        showToast(`Loaded scenario: ${res.name}`)
        fetchScenarios()
      }
    },
    [apiPost, fetchScenarios, showToast],
  )

  const handleUploadFile = useCallback(
    async (file: File) => {
      const fd = new FormData()
      fd.append('file', file)
      showToast(`Loading ${file.name}…`)
      const res = await fetch('/api/source/upload', { method: 'POST', body: fd })
      if (res.ok) {
        const data = await res.json()
        setSelectedEntityId(null)
        showToast(`Active source: ${data.name}`)
        fetchScenarios()
      }
    },
    [fetchScenarios, showToast],
  )

  const handlePickLocalVideo = useCallback(async () => {
    if (window.pywebview?.api?.pick_video_file) {
      const picked = await window.pywebview.api.pick_video_file()
      if (picked) {
        await handleSelectScenario(picked)
      }
      return
    }
    fileInputRef.current?.click()
  }, [handleSelectScenario])

  const handleOpenWebcam = useCallback(async () => {
    const res = await apiPost('/api/source/webcam', { camera_index: 0 })
    if (res.ok) {
      showToast('Switched to Live Camera #0')
    } else {
      showToast('No webcam detected on index 0')
    }
  }, [apiPost, showToast])

  const handleToggleRecording = useCallback(async () => {
    if (telemetry?.recording) {
      const res = await apiPost('/api/recording/stop')
      const n = res.summary?.frames_written ?? 0
      showToast(`Saved AVI + MP4 streams (${n} frames) to output/`)
    } else {
      await apiPost('/api/recording/start')
      showToast('Recording Annotated, RGB|Depth & BEV (AVI + MP4)…')
    }
  }, [apiPost, showToast, telemetry?.recording])

  const handleSnapshot = useCallback(async () => {
    const res = await apiPost('/api/snapshot')
    if (res.ok) {
      showToast('Saved Annotated + Depth + BEV PNG snapshots to output/')
    }
  }, [apiPost, showToast])

  const handleExportReport = useCallback(async () => {
    const res = await apiPost('/api/export/report')
    if (res.ok) {
      showToast(`Exported telemetry CSV & JSON (${res.frames_logged} frames) to output/`)
    }
  }, [apiPost, showToast])

  const handleOpenOutputFolder = useCallback(async () => {
    if (window.pywebview?.api?.open_output_folder) {
      await window.pywebview.api.open_output_folder()
      return
    }
    await apiPost('/api/output/open')
  }, [apiPost])

  const handleLoadCustomModel = useCallback(
    async (kind: 'coco' | 'sign' | 'depth') => {
      if (window.pywebview?.api?.pick_model_file) {
        const path = await window.pywebview.api.pick_model_file(kind)
        if (!path) return
        showToast(`Loading ${kind.toUpperCase()} weights…`)
        const res = await apiPost('/api/models/load', { kind, path })
        if (res.ok) {
          showToast(`Loaded custom ${kind.toUpperCase()} weights!`)
        } else {
          showToast(`Model load failed: ${res.detail || res.error || 'error'}`)
        }
      } else {
        const p = window.prompt(`Enter full local path to custom ${kind.toUpperCase()} weight file:`)
        if (!p) return
        const res = await apiPost('/api/models/load', { kind, path: p })
        if (res.ok) showToast(`Loaded custom ${kind.toUpperCase()} weights!`)
      }
    },
    [apiPost, showToast],
  )

  // Global Keyboard Shortcuts
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return
      if (e.code === 'Space') {
        e.preventDefault()
        handlePlayback('toggle')
      } else if (e.key === 'ArrowRight') {
        handlePlayback('step', { delta: 1 })
      } else if (e.key === 'ArrowLeft') {
        handlePlayback('step', { delta: -3 })
      } else if (e.key === '1') {
        setLayout('matrix')
      } else if (e.key === '2') {
        setLayout('world3d')
      } else if (e.key === '3') {
        setLayout('wipe')
      } else if (e.key === '4') {
        setLayout('lab')
      } else if (e.key.toLowerCase() === 'm') {
        setMathOpen((v) => !v)
      } else if (e.key.toLowerCase() === 'r') {
        handleToggleRecording()
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [handlePlayback, handleToggleRecording])

  const isReady = Boolean(telemetry?.ready)

  return (
    <div className="h-screen w-screen flex flex-col bg-obsidian-950 hud-grid-bg text-slate-100 overflow-hidden">
      {/* Hidden browser fallback file input */}
      <input
        ref={fileInputRef}
        type="file"
        accept="video/*"
        className="hidden"
        onChange={(e) => {
          const f = e.target.files?.[0]
          if (f) handleUploadFile(f)
          e.target.value = ''
        }}
      />

      {/* Top Cockpit Command Bar */}
      <TopBar
        telemetry={telemetry}
        scenarios={scenarios}
        layout={layout}
        audioEnabled={audioEnabled}
        onChangeLayout={setLayout}
        onSelectScenario={handleSelectScenario}
        onPickLocalVideo={handlePickLocalVideo}
        onOpenWebcam={handleOpenWebcam}
        onToggleAudio={() => {
          const next = !audioEnabled
          setAudioEnabled(next)
          if (next) cockpitAudio.playClick()
          showToast(next ? 'Cockpit radar chimes enabled' : 'Cockpit chimes muted')
        }}
        onToggleRecording={handleToggleRecording}
        onTakeSnapshot={handleSnapshot}
        onOpenMathModal={() => setMathOpen(true)}
      />

      {/* Main Studio Body */}
      <main className="flex-1 min-h-0 p-2 flex gap-2 overflow-hidden relative">
        {!isReady ? (
          <div className="flex-1 rounded-2xl glass-panel flex flex-col items-center justify-center gap-4 p-8">
            <div className="relative">
              <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-cyan-400 to-indigo-600 flex items-center justify-center shadow-glowCyan">
                <Radio className="w-8 h-8 text-obsidian-950" />
              </div>
              <Loader2 className="w-6 h-6 text-cyan-300 animate-spin absolute -bottom-2 -right-2" />
            </div>
            <div className="text-center space-y-1">
              <h1 className="text-lg font-bold tracking-[0.18em] text-slate-100">
                AETHER ADAS PERCEPTION STUDIO
              </h1>
              <p className="text-xs font-mono text-cyan-300">
                {telemetry?.status || 'Connecting to GPU Perception Engine…'}
              </p>
              <p className="text-[11px] font-mono text-slate-500 flex items-center justify-center gap-1.5 pt-1">
                <Cpu className="w-3.5 h-3.5 text-emerald-400" />
                {telemetry?.gpu_name || 'Initializing CUDA'} · YOLOv8 + Depth Anything V2 + Kalman + BEV
              </p>
            </div>
          </div>
        ) : (
          <>
            {/* Center Multi-Viewport Stage */}
            <section className="flex-1 min-w-0 min-h-0 flex flex-col gap-2">
              {layout === 'matrix' && (
                <div className="flex-1 min-h-0 grid grid-cols-12 grid-rows-12 gap-2">
                  {/* Top-Left: Primary Annotated Perception HUD */}
                  <div className="col-span-7 row-span-7 min-h-0">
                    <ViewportCanvas
                      telemetry={telemetry}
                      selectedEntityId={selectedEntityId}
                      onSelectEntity={handleSelectEntity}
                      onUpdateConfig={handleUpdateConfig}
                      onDropVideo={handleUploadFile}
                    />
                  </div>
                  {/* Top-Right: Interactive 3D FSD Tactical World */}
                  <div className="col-span-5 row-span-7 min-h-0">
                    <TacticalWorld3D
                      telemetry={telemetry}
                      selectedEntityId={selectedEntityId}
                      onSelectEntity={handleSelectEntity}
                      compact
                    />
                  </div>
                  {/* Bottom-Left: Depth Anything V2 Lab */}
                  <div className="col-span-6 row-span-5 min-h-0">
                    <DepthLabPanel
                      telemetry={telemetry}
                      onUpdateConfig={handleUpdateConfig}
                      onResetInvert={() => apiPost('/api/depth/reset-invert')}
                    />
                  </div>
                  {/* Bottom-Right: BEV Lane X-Ray Lab */}
                  <div className="col-span-6 row-span-5 min-h-0">
                    <BevLabPanel telemetry={telemetry} onUpdateConfig={handleUpdateConfig} />
                  </div>
                </div>
              )}

              {layout === 'world3d' && (
                <div className="relative flex-1 min-h-0">
                  <TacticalWorld3D
                    telemetry={telemetry}
                    selectedEntityId={selectedEntityId}
                    onSelectEntity={handleSelectEntity}
                  />
                  {/* Floating Picture-in-Picture Live Camera Feed */}
                  <div className="absolute bottom-3 right-3 w-[320px] aspect-video rounded-xl overflow-hidden border border-cyan-400/50 shadow-2xl z-20 bg-obsidian-950">
                    <VideoStreamCanvas stream="annotated" className="w-full h-full" fit="fill" />
                    <div className="absolute top-1.5 left-1.5 px-1.5 py-0.5 rounded bg-obsidian-950/80 text-[9px] font-mono text-cyan-200 border border-cyan-500/30">
                      LIVE CAMERA PiP
                    </div>
                  </div>
                </div>
              )}

              {layout === 'wipe' && (
                <div className="flex-1 min-h-0">
                  <ViewportCanvas
                    telemetry={telemetry}
                    wipeMode
                    selectedEntityId={selectedEntityId}
                    onSelectEntity={handleSelectEntity}
                    onUpdateConfig={handleUpdateConfig}
                    onDropVideo={handleUploadFile}
                  />
                </div>
              )}

              {layout === 'lab' && (
                <div className="flex-1 min-h-0 grid grid-cols-2 gap-2">
                  <DepthLabPanel
                    telemetry={telemetry}
                    onUpdateConfig={handleUpdateConfig}
                    onResetInvert={() => apiPost('/api/depth/reset-invert')}
                  />
                  <BevLabPanel telemetry={telemetry} onUpdateConfig={handleUpdateConfig} />
                </div>
              )}
            </section>

            {/* Right Telemetry & Control Sidebar */}
            <TelemetrySidebar
              telemetry={telemetry}
              selectedEntityId={selectedEntityId}
              onSelectEntity={handleSelectEntity}
              onUpdateConfig={handleUpdateConfig}
              onResetMetrics={() => apiPost('/api/metrics/reset')}
              onExportReport={handleExportReport}
              onOpenOutputFolder={handleOpenOutputFolder}
              onLoadCustomModel={handleLoadCustomModel}
            />
          </>
        )}

        {/* Toast Notification */}
        {toast && (
          <div className="fixed bottom-16 left-1/2 -translate-x-1/2 z-50 px-4 py-2 rounded-xl bg-obsidian-900/95 border border-cyan-400/60 text-xs font-mono text-cyan-100 shadow-glowCyan backdrop-blur-md">
            {toast}
          </div>
        )}
      </main>

      {/* Bottom Playback & Event Timeline Bar */}
      <PlaybackBar
        telemetry={telemetry}
        onPlayback={handlePlayback}
        onUpdateConfig={handleUpdateConfig}
      />

      {/* Live Mathematical & Algorithmic X-Ray Modal */}
      <MathXRayModal
        open={mathOpen}
        telemetry={telemetry}
        selectedEntityId={selectedEntityId}
        onClose={() => setMathOpen(false)}
      />
    </div>
  )
}
