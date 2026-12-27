import React, { useState } from 'react'
import {
  Activity,
  AlertOctagon,
  BarChart3,
  Car,
  CheckCircle2,
  Cpu,
  Download,
  FolderOpen,
  Gauge,
  HardDrive,
  OctagonAlert,
  PersonStanding,
  RotateCcw,
  ShieldAlert,
  Sliders,
  Target,
  TrafficCone,
  Upload,
} from 'lucide-react'
import type { PipelineConfig, TelemetryData, TrackedEntity } from '../types'

interface Props {
  telemetry: TelemetryData | null
  selectedEntityId: string | null
  onSelectEntity: (id: string | null) => void
  onUpdateConfig: (patch: Partial<PipelineConfig>) => void
  onResetMetrics: () => void
  onExportReport: () => void
  onOpenOutputFolder: () => void
  onLoadCustomModel: (kind: 'coco' | 'sign' | 'depth') => void
}

type TabKey = 'entities' | 'controls' | 'analytics'

function Sparkline({
  values,
  color = '#22d3ee',
  height = 36,
}: {
  values: number[]
  color?: string
  height?: number
}) {
  if (!values || values.length < 2) {
    return (
      <div
        style={{ height }}
        className="w-full rounded bg-obsidian-950/60 border border-slate-800/70 flex items-center justify-center text-[9px] font-mono text-slate-600"
      >
        Awaiting samples…
      </div>
    )
  }
  const min = Math.min(...values)
  const max = Math.max(...values)
  const span = max - min || 1
  const pts = values
    .map((v, i) => {
      const x = (i / (values.length - 1)) * 100
      const y = 92 - ((v - min) / span) * 84
      return `${x.toFixed(1)},${y.toFixed(1)}`
    })
    .join(' ')

  return (
    <svg
      viewBox="0 0 100 100"
      preserveAspectRatio="none"
      style={{ height }}
      className="w-full rounded bg-obsidian-950/70 border border-slate-800/80"
    >
      <polyline fill="none" stroke={color} strokeWidth="2.4" points={pts} />
    </svg>
  )
}

function ToggleRow({
  label,
  checked,
  onChange,
  accent = 'cyan',
}: {
  label: string
  checked: boolean
  onChange: (v: boolean) => void
  accent?: 'cyan' | 'violet' | 'amber'
}) {
  const activeBg =
    accent === 'violet'
      ? 'bg-violet-500'
      : accent === 'amber'
      ? 'bg-amber-500'
      : 'bg-cyan-500'
  return (
    <label className="flex items-center justify-between py-1 cursor-pointer group">
      <span className="text-[11px] text-slate-300 group-hover:text-slate-100">{label}</span>
      <button
        type="button"
        onClick={() => onChange(!checked)}
        className={`w-8 h-4.5 rounded-full p-0.5 transition-colors ${
          checked ? activeBg : 'bg-slate-700'
        }`}
      >
        <div
          className={`w-3.5 h-3.5 rounded-full bg-white shadow transition-transform ${
            checked ? 'translate-x-3.5' : 'translate-x-0'
          }`}
        />
      </button>
    </label>
  )
}

function SliderRow({
  label,
  value,
  min,
  max,
  step,
  suffix = '',
  onChange,
}: {
  label: string
  value: number
  min: number
  max: number
  step: number
  suffix?: string
  onChange: (v: number) => void
}) {
  return (
    <div className="py-1">
      <div className="flex items-center justify-between text-[10px] mb-1">
        <span className="text-slate-300">{label}</span>
        <span className="font-mono text-cyan-300 tabular-nums">
          {step < 1 ? value.toFixed(2) : value}
          {suffix}
        </span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full adas-slider"
      />
    </div>
  )
}

export const TelemetrySidebar: React.FC<Props> = ({
  telemetry,
  selectedEntityId,
  onSelectEntity,
  onUpdateConfig,
  onResetMetrics,
  onExportReport,
  onOpenOutputFolder,
  onLoadCustomModel,
}) => {
  const [tab, setTab] = useState<TabKey>('entities')

  const sit = telemetry?.situation
  const alertLevel = sit?.alert_level || 'NOMINAL'
  const threat = sit?.threat_score ?? 0
  const entities = telemetry?.entities || []
  const cfg = telemetry?.config
  const counts = telemetry?.counts

  const selectedEntity: TrackedEntity | undefined = entities.find(
    (e) => e.id === selectedEntityId,
  )

  const alertColors: Record<string, { box: string; bar: string; badge: string }> = {
    CRITICAL_AEB: {
      box: 'border-rose-500/70 bg-rose-950/40',
      bar: 'from-rose-500 to-red-400',
      badge: 'bg-rose-600 text-white',
    },
    WARNING: {
      box: 'border-amber-500/60 bg-amber-950/35',
      bar: 'from-amber-500 to-orange-400',
      badge: 'bg-amber-500 text-obsidian-950',
    },
    ADVISORY: {
      box: 'border-sky-500/50 bg-sky-950/30',
      bar: 'from-sky-400 to-cyan-400',
      badge: 'bg-sky-500/30 text-sky-200 border border-sky-400/40',
    },
    NOMINAL: {
      box: 'border-emerald-500/35 bg-emerald-950/20',
      bar: 'from-emerald-500 to-cyan-400',
      badge: 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40',
    },
  }
  const ac = alertColors[alertLevel] || alertColors.NOMINAL

  return (
    <aside className="w-[332px] xl:w-[360px] shrink-0 h-full flex flex-col gap-2 overflow-hidden select-none">
      {/* Pinned Situational Threat & AEB Card */}
      <div className={`rounded-xl glass-panel p-3 border transition-colors ${ac.box}`}>
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-1.5">
            {alertLevel === 'CRITICAL_AEB' ? (
              <AlertOctagon className="w-4 h-4 text-rose-400 animate-pulse" />
            ) : alertLevel === 'WARNING' ? (
              <ShieldAlert className="w-4 h-4 text-amber-400" />
            ) : (
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            )}
            <span className="text-[11px] font-semibold tracking-wider uppercase text-slate-200">
              Situation Threat
            </span>
          </div>
          <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold ${ac.badge}`}>
            {alertLevel.replace('_', ' ')}
          </span>
        </div>

        <div className="mt-2 flex items-end justify-between">
          <div className="text-2xl font-mono font-bold tabular-nums leading-none text-slate-100">
            {threat.toFixed(0)}
            <span className="text-xs text-slate-400 font-normal ml-0.5">/100</span>
          </div>
          <div className="text-[10px] font-mono text-right text-slate-300 max-w-[200px] truncate">
            {sit?.recommended_action || 'Initializing sensors…'}
          </div>
        </div>

        {/* Threat progress bar */}
        <div className="mt-2 h-2 w-full rounded-full bg-obsidian-950/80 overflow-hidden border border-slate-800">
          <div
            className={`h-full bg-gradient-to-r ${ac.bar} transition-all duration-150`}
            style={{ width: `${Math.max(4, Math.min(100, threat))}%` }}
          />
        </div>

        {/* Active Risk Reasons (fixed height prevents layout shift on tab bar below) */}
        <div className="mt-2 h-[44px] flex flex-col justify-center gap-1 overflow-hidden">
          {sit?.reasons && sit.reasons.length > 0 ? (
            sit.reasons.slice(0, 2).map((r, i) => (
              <div
                key={i}
                className="text-[10px] font-mono px-2 py-0.5 rounded bg-obsidian-950/75 border border-slate-800/90 text-slate-200 truncate"
                title={r}
              >
                {r}
              </div>
            ))
          ) : (
            <div className="text-[10px] font-mono px-2 py-0.5 rounded bg-obsidian-950/50 border border-slate-800/60 text-slate-500">
              No active collision hazards in ego corridor
            </div>
          )}
        </div>

        {/* Quick Class Counters */}
        <div className="mt-2.5 grid grid-cols-4 gap-1.5 font-mono text-center">
          {[
            { label: 'PED', val: counts?.pedestrians ?? 0, cls: 'text-amber-300' },
            { label: 'VEH', val: counts?.vehicles ?? 0, cls: 'text-emerald-300' },
            { label: 'SIGN', val: counts?.signs ?? 0, cls: 'text-sky-300' },
            { label: 'TL', val: counts?.traffic_lights ?? 0, cls: 'text-rose-300' },
          ].map((c) => (
            <div
              key={c.label}
              className="rounded-lg bg-obsidian-950/75 border border-slate-800/80 py-1"
            >
              <div className={`text-sm font-bold tabular-nums leading-tight ${c.cls}`}>{c.val}</div>
              <div className="text-[9px] text-slate-500">{c.label}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Tabbed Studio Inspector */}
      <div className="flex-1 min-h-0 rounded-xl glass-panel flex flex-col overflow-hidden">
        {/* Tab Strip */}
        <div className="grid grid-cols-3 border-b border-slate-800/85 bg-obsidian-950/70 p-1 gap-1 shrink-0 relative z-20">
          {(
            [
              ['entities', 'Entities', Target],
              ['controls', 'Controls', Sliders],
              ['analytics', 'Analytics', BarChart3],
            ] as const
          ).map(([k, lab, Icon]) => (
            <button
              key={k}
              type="button"
              onClick={() => setTab(k)}
              className={`py-1.5 rounded-lg text-[11px] font-medium flex items-center justify-center gap-1.5 transition-all cursor-pointer ${
                tab === k
                  ? 'bg-cyan-500/20 text-cyan-200 border border-cyan-400/40'
                  : 'text-slate-400 hover:text-slate-200 border border-transparent'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{lab}</span>
            </button>
          ))}
        </div>

        {/* Tab Body */}
        <div className="flex-1 min-h-0 overflow-y-auto p-2.5 space-y-2.5">
          {/* TAB 1: TRACKED ENTITIES & KALMAN INSPECTOR */}
          {tab === 'entities' && (
            <>
              {selectedEntity && (
                <div className="rounded-xl bg-cyan-950/35 border border-cyan-400/50 p-2.5 space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-1.5">
                      <Target className="w-3.5 h-3.5 text-cyan-300" />
                      <span className="text-xs font-bold text-cyan-100">
                        Kalman Lock: {selectedEntity.id} ({selectedEntity.label})
                      </span>
                    </div>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation()
                        onSelectEntity(null)
                      }}
                      className="px-1.5 py-0.5 rounded bg-slate-800/80 hover:bg-slate-700 text-[10px] font-mono text-slate-300 hover:text-white cursor-pointer"
                    >
                      UNLOCK
                    </button>
                  </div>

                  <div className="grid grid-cols-2 gap-1.5 font-mono text-[10px]">
                    <div className="p-1.5 rounded bg-obsidian-950/80 border border-slate-800">
                      <div className="text-[9px] text-slate-500">STATE x_k [cx, cy]</div>
                      <div className="text-cyan-200">
                        {selectedEntity.kalman_state[0].toFixed(1)},{' '}
                        {selectedEntity.kalman_state[1].toFixed(1)}
                      </div>
                    </div>
                    <div className="p-1.5 rounded bg-obsidian-950/80 border border-slate-800">
                      <div className="text-[9px] text-slate-500">VELOCITY [vx, vy]</div>
                      <div className="text-emerald-300">
                        {selectedEntity.kalman_state[2].toFixed(2)},{' '}
                        {selectedEntity.kalman_state[3].toFixed(2)} px/f
                      </div>
                    </div>
                    <div className="p-1.5 rounded bg-obsidian-950/80 border border-slate-800">
                      <div className="text-[9px] text-slate-500">INNOVATION y_k</div>
                      <div className="text-amber-300">
                        {selectedEntity.innovation[0].toFixed(1)},{' '}
                        {selectedEntity.innovation[1].toFixed(1)}
                      </div>
                    </div>
                    <div className="p-1.5 rounded bg-obsidian-950/80 border border-slate-800">
                      <div className="text-[9px] text-slate-500">IoU · GAIN · AGE</div>
                      <div className="text-slate-200">
                        {selectedEntity.last_iou.toFixed(2)} · K={selectedEntity.kalman_gain[0].toFixed(2)} ·{' '}
                        {selectedEntity.age}f
                      </div>
                    </div>
                  </div>

                  {selectedEntity.depth_hist.length >= 2 && (
                    <div>
                      <div className="flex items-center justify-between text-[9px] font-mono text-slate-400 mb-1">
                        <span>FEET-BAND DEPTH HISTORY</span>
                        <span className="text-violet-300">
                          d={selectedEntity.depth_val?.toFixed(2) ?? 'N/A'} · slope=
                          {selectedEntity.slope.toFixed(3)}
                        </span>
                      </div>
                      <Sparkline values={selectedEntity.depth_hist} color="#a78bfa" height={34} />
                    </div>
                  )}
                </div>
              )}

              {entities.length === 0 ? (
                <div className="py-10 text-center text-xs text-slate-500 font-mono">
                  No active tracks in current frame
                </div>
              ) : (
                <div className="space-y-1.5">
                  {entities.map((ent) => {
                    const isSel = ent.id === selectedEntityId
                    const Icon =
                      ent.kind === 'person'
                        ? PersonStanding
                        : ent.kind === 'vehicle'
                        ? Car
                        : ent.kind === 'sign'
                        ? OctagonAlert
                        : TrafficCone
                    const riskCol =
                      ent.risk >= 72
                        ? 'text-rose-400'
                        : ent.risk >= 48
                        ? 'text-amber-300'
                        : 'text-emerald-300'
                    return (
                      <button
                        key={ent.id}
                        onClick={() => onSelectEntity(isSel ? null : ent.id)}
                        className={`w-full text-left p-2 rounded-lg border transition-all ${
                          isSel
                            ? 'bg-cyan-500/15 border-cyan-400/60'
                            : 'bg-obsidian-900/75 border-slate-800/90 hover:border-slate-600'
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <div className="flex items-center gap-1.5 min-w-0">
                            <Icon className={`w-3.5 h-3.5 shrink-0 ${riskCol}`} />
                            <span className="text-xs font-semibold text-slate-100 truncate">
                              {ent.id} · {ent.label}
                            </span>
                          </div>
                          <span className={`text-[10px] font-mono font-bold tabular-nums ${riskCol}`}>
                            {Math.round(ent.risk)}%
                          </span>
                        </div>

                        <div className="mt-1 flex flex-wrap items-center gap-1 font-mono text-[9px]">
                          <span className="px-1.5 py-0.5 rounded bg-slate-800 text-cyan-300">
                            {ent.intent}
                          </span>
                          <span className="px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">
                            {ent.side}
                          </span>
                          <span className="px-1.5 py-0.5 rounded bg-violet-500/20 text-violet-200 border border-violet-500/30">
                            D:{ent.dist_depth}
                          </span>
                          {ent.kind === 'person' && (
                            <span
                              className={`px-1.5 py-0.5 rounded border ${
                                ent.dist_grid === ent.dist_depth
                                  ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                                  : 'bg-rose-500/15 text-rose-300 border-rose-500/30'
                              }`}
                            >
                              G:{ent.dist_grid}
                            </span>
                          )}
                          <span className="ml-auto text-slate-500">m={ent.missed}</span>
                        </div>
                      </button>
                    )
                  })}
                </div>
              )}
            </>
          )}

          {/* TAB 2: LIVE CONTROLS, MODELS & EXPORTS */}
          {tab === 'controls' && cfg && (
            <div className="space-y-3">
              {/* Perception Layer Toggles */}
              <div className="rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5">
                <div className="text-[10px] font-mono uppercase tracking-wider text-cyan-300 mb-1.5">
                  Perception Layers
                </div>
                <ToggleRow
                  label="Depth Anything V2 Field"
                  checked={cfg.enable_depth}
                  accent="violet"
                  onChange={(v) => onUpdateConfig({ enable_depth: v })}
                />
                <ToggleRow
                  label="BEV Lane Polynomial Fit"
                  checked={cfg.enable_lanes}
                  onChange={(v) => onUpdateConfig({ enable_lanes: v })}
                />
                <ToggleRow
                  label="Road Segmentation Mask & Tint"
                  checked={cfg.enable_road_tint}
                  onChange={(v) => onUpdateConfig({ enable_road_tint: v })}
                />
                <ToggleRow
                  label="Kalman Motion Trails + Forecast"
                  checked={cfg.show_trails}
                  onChange={(v) => onUpdateConfig({ show_trails: v })}
                />
                <ToggleRow
                  label="Feet-Band 35% Depth Strip"
                  checked={cfg.show_feet_band}
                  accent="amber"
                  onChange={(v) => onUpdateConfig({ show_feet_band: v })}
                />
                <ToggleRow
                  label="Perspective Grid (FAR/MID/CLOSE)"
                  checked={cfg.show_perspective_grid}
                  onChange={(v) => onUpdateConfig({ show_perspective_grid: v })}
                />
                <ToggleRow
                  label="BEV Sliding Windows Overlay"
                  checked={cfg.lane_debug_windows}
                  onChange={(v) => onUpdateConfig({ lane_debug_windows: v })}
                />
                <ToggleRow
                  label="Original Transparent Classic HUD"
                  checked={cfg.show_classic_hud}
                  onChange={(v) => onUpdateConfig({ show_classic_hud: v })}
                />
                <ToggleRow
                  label="Hybrid HSV Roadside Sign Detector"
                  checked={cfg.enable_classical_sign_fallback}
                  accent="amber"
                  onChange={(v) => onUpdateConfig({ enable_classical_sign_fallback: v })}
                />
              </div>

              {/* Hyperparameter Sliders */}
              <div className="rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-1">
                <div className="text-[10px] font-mono uppercase tracking-wider text-cyan-300 mb-1">
                  Pipeline Tuning
                </div>
                <SliderRow
                  label="YOLOv8 Confidence"
                  value={cfg.coco_conf}
                  min={0.15}
                  max={0.85}
                  step={0.02}
                  onChange={(v) => onUpdateConfig({ coco_conf: v })}
                />
                <SliderRow
                  label="Lane Overlay Alpha"
                  value={cfg.lane_alpha}
                  min={0.1}
                  max={0.95}
                  step={0.05}
                  onChange={(v) => onUpdateConfig({ lane_alpha: v })}
                />
                <SliderRow
                  label="Road Non-Road Tint"
                  value={cfg.road_tint_alpha}
                  min={0.0}
                  max={0.7}
                  step={0.05}
                  onChange={(v) => onUpdateConfig({ road_tint_alpha: v })}
                />
                <SliderRow
                  label="Depth Input Size (px)"
                  value={cfg.depth_input_size}
                  min={168}
                  max={448}
                  step={28}
                  suffix="px"
                  onChange={(v) => onUpdateConfig({ depth_input_size: v })}
                />
                <SliderRow
                  label="Target FPS Cap (0=Max)"
                  value={cfg.max_fps_cap}
                  min={0}
                  max={60}
                  step={5}
                  suffix=" fps"
                  onChange={(v) => onUpdateConfig({ max_fps_cap: v })}
                />

                <div className="pt-1.5">
                  <div className="text-[10px] text-slate-300 mb-1">Depth Sign Convention</div>
                  <div className="grid grid-cols-3 gap-1">
                    {(['auto', 'inverted', 'normal'] as const).map((mode) => (
                      <button
                        key={mode}
                        onClick={() => onUpdateConfig({ depth_invert_mode: mode })}
                        className={`py-1 rounded text-[10px] font-mono uppercase border ${
                          cfg.depth_invert_mode === mode
                            ? 'bg-violet-500/25 border-violet-400/60 text-violet-100'
                            : 'bg-obsidian-950 border-slate-800 text-slate-400'
                        }`}
                      >
                        {mode}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Models & Hardware */}
              <div className="rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-mono uppercase tracking-wider text-emerald-300 flex items-center gap-1">
                    <Cpu className="w-3 h-3" /> Active GPU Models
                  </span>
                  {telemetry?.models && telemetry.models.vram_total_mb > 0 && (
                    <span className="text-[9px] font-mono text-slate-400">
                      VRAM {telemetry.models.vram_used_mb.toFixed(0)} /{' '}
                      {telemetry.models.vram_total_mb.toFixed(0)} MB
                    </span>
                  )}
                </div>

                <div className="space-y-1.5 text-[10px] font-mono">
                  <div className="flex items-center justify-between gap-2 p-1.5 rounded bg-obsidian-950/75 border border-slate-800">
                    <span className="truncate text-slate-200" title={telemetry?.models?.coco_model}>
                      {telemetry?.models?.coco_model}
                    </span>
                    <button
                      onClick={() => onLoadCustomModel('coco')}
                      className="px-1.5 py-0.5 rounded bg-slate-800 hover:bg-cyan-500/25 text-cyan-300 shrink-0 flex items-center gap-1"
                    >
                      <Upload className="w-2.5 h-2.5" /> .pt
                    </button>
                  </div>
                  <div className="flex items-center justify-between gap-2 p-1.5 rounded bg-obsidian-950/75 border border-slate-800">
                    <span className="truncate text-slate-200" title={telemetry?.models?.depth_model}>
                      {telemetry?.models?.depth_model}
                    </span>
                    <button
                      onClick={() => onLoadCustomModel('depth')}
                      className="px-1.5 py-0.5 rounded bg-slate-800 hover:bg-violet-500/25 text-violet-300 shrink-0 flex items-center gap-1"
                    >
                      <Upload className="w-2.5 h-2.5" /> .pth
                    </button>
                  </div>
                  <div className="flex items-center justify-between gap-2 p-1.5 rounded bg-obsidian-950/75 border border-slate-800">
                    <span className="truncate text-slate-200" title={telemetry?.models?.sign_model}>
                      {telemetry?.models?.sign_model}
                    </span>
                    <button
                      onClick={() => onLoadCustomModel('sign')}
                      className="px-1.5 py-0.5 rounded bg-slate-800 hover:bg-amber-500/25 text-amber-300 shrink-0 flex items-center gap-1"
                    >
                      <Upload className="w-2.5 h-2.5" /> .pt
                    </button>
                  </div>
                </div>
              </div>

              {/* Export Suite */}
              <div className="rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-1.5">
                <div className="text-[10px] font-mono uppercase tracking-wider text-cyan-300 flex items-center gap-1">
                  <HardDrive className="w-3 h-3" /> Export Suite
                </div>
                <div className="grid grid-cols-2 gap-1.5">
                  <button
                    onClick={onExportReport}
                    className="py-1.5 px-2 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/40 text-[11px] font-medium text-cyan-100 flex items-center justify-center gap-1.5"
                  >
                    <Download className="w-3.5 h-3.5" />
                    CSV + JSON
                  </button>
                  <button
                    onClick={onOpenOutputFolder}
                    className="py-1.5 px-2 rounded-lg bg-obsidian-950 hover:bg-obsidian-800 border border-slate-700 text-[11px] font-medium text-slate-200 flex items-center justify-center gap-1.5"
                  >
                    <FolderOpen className="w-3.5 h-3.5 text-amber-300" />
                    Open output/
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* TAB 3: GRID VS DEPTH VALIDATION & LATENCY PROFILER */}
          {tab === 'analytics' && (
            <div className="space-y-3">
              {/* 3x3 Grid vs Depth Confusion Matrix */}
              <div className="rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-mono uppercase tracking-wider text-cyan-300">
                    Grid vs. Depth Validation
                  </span>
                  <button
                    onClick={onResetMetrics}
                    className="text-[9px] font-mono text-slate-400 hover:text-cyan-300 flex items-center gap-1"
                  >
                    <RotateCcw className="w-2.5 h-2.5" /> Reset
                  </button>
                </div>

                {telemetry?.mismatch && (
                  <>
                    <div className="grid grid-cols-4 gap-1 text-[9px] font-mono text-center mb-2">
                      <div className="text-slate-500 flex items-center justify-center">G \ D</div>
                      <div className="text-rose-300 font-semibold">CLOSE</div>
                      <div className="text-amber-300 font-semibold">MID</div>
                      <div className="text-cyan-300 font-semibold">FAR</div>
                      {(['CLOSE', 'MID', 'FAR'] as const).map((row) => (
                        <React.Fragment key={row}>
                          <div className="text-slate-400 font-semibold flex items-center justify-center">
                            {row}
                          </div>
                          {(['CLOSE', 'MID', 'FAR'] as const).map((col) => {
                            const val = telemetry.mismatch?.confusion?.[row]?.[col] ?? 0
                            const diag = row === col
                            return (
                              <div
                                key={col}
                                className={`py-1.5 rounded border tabular-nums ${
                                  diag
                                    ? 'bg-emerald-500/20 border-emerald-500/40 text-emerald-200 font-bold'
                                    : val > 0
                                    ? 'bg-rose-500/15 border-rose-500/35 text-rose-200'
                                    : 'bg-obsidian-950/70 border-slate-800 text-slate-500'
                                }`}
                              >
                                {val}
                              </div>
                            )
                          })}
                        </React.Fragment>
                      ))}
                    </div>
                    <div className="flex items-center justify-between text-[10px] font-mono text-slate-400 border-t border-slate-800 pt-1.5">
                      <span>Compared: {telemetry.mismatch.total_compared}</span>
                      <span>
                        False C/M/F: {telemetry.mismatch.false_close}/
                        {telemetry.mismatch.false_mid}/{telemetry.mismatch.false_far}
                      </span>
                    </div>
                  </>
                )}
              </div>

              {/* Stage Latency Waterfall */}
              {telemetry?.latency_ms && (
                <div className="rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-mono uppercase tracking-wider text-cyan-300 flex items-center gap-1">
                      <Gauge className="w-3 h-3" /> GPU Pipeline Latency
                    </span>
                    <span className="text-[10px] font-mono text-emerald-300 font-bold">
                      {telemetry.latency_ms.total.toFixed(1)} ms
                    </span>
                  </div>
                  {(
                    [
                      ['Road Seg (HSV)', telemetry.latency_ms.road, 'bg-sky-400'],
                      ['Depth Anything V2', telemetry.latency_ms.depth, 'bg-violet-400'],
                      ['YOLOv8 CUDA', telemetry.latency_ms.yolo, 'bg-emerald-400'],
                      ['BEV + Hough + Fit', telemetry.latency_ms.lane, 'bg-cyan-400'],
                      ['Kalman + Reason', telemetry.latency_ms.tracking, 'bg-amber-400'],
                      ['HUD Render', telemetry.latency_ms.render, 'bg-pink-400'],
                    ] as const
                  ).map(([name, ms, barCol]) => {
                    const pct = Math.min(
                      100,
                      (ms / Math.max(1, telemetry.latency_ms!.total)) * 100,
                    )
                    return (
                      <div key={name} className="space-y-0.5">
                        <div className="flex justify-between text-[10px] font-mono">
                          <span className="text-slate-300">{name}</span>
                          <span className="text-slate-400 tabular-nums">{ms.toFixed(1)} ms</span>
                        </div>
                        <div className="h-1.5 rounded-full bg-obsidian-950 overflow-hidden">
                          <div className={`h-full ${barCol}`} style={{ width: `${pct}%` }} />
                        </div>
                      </div>
                    )
                  })}
                </div>
              )}

              {/* Real-Time Sparklines */}
              <div className="rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-2">
                <div>
                  <div className="flex justify-between text-[10px] font-mono text-slate-400 mb-1">
                    <span className="flex items-center gap-1">
                      <Activity className="w-3 h-3 text-rose-400" /> Threat Score Timeline
                    </span>
                    <span className="text-rose-300">{threat.toFixed(0)}%</span>
                  </div>
                  <Sparkline values={telemetry?.charts?.threat || []} color="#f43f5e" height={42} />
                </div>

                <div>
                  <div className="flex justify-between text-[10px] font-mono text-slate-400 mb-1">
                    <span>Pipeline Throughput (FPS)</span>
                    <span className="text-cyan-300">{(telemetry?.fps ?? 0).toFixed(1)} FPS</span>
                  </div>
                  <Sparkline values={telemetry?.charts?.fps || []} color="#22d3ee" height={38} />
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </aside>
  )
}
