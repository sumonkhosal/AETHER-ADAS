export type LayoutMode = 'matrix' | 'world3d' | 'wipe' | 'lab'

export type BevXrayStage = 'composite' | 'raw' | 'edges' | 'hough' | 'windows' | 'poly'

export interface PipelineConfig {
  proc_w: number
  proc_h: number
  depth_input_size: number
  coco_every_n: number
  sign_every_n: number
  lane_every_n: number
  depth_every_n: number
  max_fps_cap: number
  use_fp16: boolean
  coco_conf: number
  coco_iou: number
  sign_conf: number
  sign_iou: number
  person_max_tracks: number
  vehicle_max_tracks: number
  sign_max_tracks: number
  track_iou_thr: number
  enable_depth: boolean
  depth_invert_mode: 'auto' | 'normal' | 'inverted'
  invert_warmup_frames: number
  invert_ema: number
  invert_lock: boolean
  depth_colormap: 'turbo' | 'inferno' | 'plasma' | 'viridis' | 'magma'
  enable_road_seg: boolean
  enable_road_tint: boolean
  road_tint_alpha: number
  enable_lanes: boolean
  lane_alpha: number
  lane_debug_windows: boolean
  bev_xray_stage: BevXrayStage
  bev_src_points: number[][]
  show_boxes: boolean
  show_trails: boolean
  show_feet_band: boolean
  show_perspective_grid: boolean
  show_classic_hud: boolean
  show_traffic_lights: boolean
  show_signs: boolean
  enable_classical_sign_fallback: boolean
  loop_video: boolean
  coco_model_path?: string | null
  sign_model_path?: string | null
  depth_ckpt_path?: string | null
}

export interface Agent3D {
  id: string
  numericId: number
  kind: 'person' | 'vehicle' | 'sign' | 'traffic_light'
  label: string
  x: number
  z: number
  vx: number
  vz: number
  dist: string
  side: string
  intent: string
  risk: number
  missed: number
}

export interface TrackedEntity {
  id: string
  kind: 'person' | 'vehicle' | 'sign' | 'traffic_light'
  label: string
  bbox: [number, number, number, number]
  conf: number
  side: string
  dist_grid: string
  dist_depth: string
  depth_val: number | null
  depth_hist: number[]
  intent: string
  slope: number
  risk: number
  missed: number
  age: number
  hits: number
  last_iou: number
  kalman_state: [number, number, number, number]
  kalman_cov: [number, number, number, number]
  innovation: [number, number]
  kalman_gain: [number, number]
  tl_scores?: Record<string, number>
}

export interface CriticalEvent {
  frame: number
  level: string
  score: number
  summary: string
}

export interface TelemetryData {
  ready: boolean
  status: string
  frame_seq?: number
  frame_idx?: number
  total_frames?: number
  source_mode?: string
  source_name?: string
  source_fps?: number
  playing?: boolean
  recording?: boolean
  recorded_frames?: number
  proc_size?: [number, number]
  fps?: number
  device?: string
  gpu_name?: string
  latency_ms?: {
    road: number
    depth: number
    yolo: number
    lane: number
    tracking: number
    render: number
    total: number
  }
  models?: {
    device: string
    gpu_name: string
    vram_used_mb: number
    vram_total_mb: number
    depth_model: string
    depth_backend: string
    coco_model: string
    sign_model: string
    has_custom_sign_model: boolean
  }
  situation?: {
    threat_score: number
    alert_level: 'NOMINAL' | 'ADVISORY' | 'WARNING' | 'CRITICAL_AEB'
    recommended_action: string
    reasons: string[]
    agents_3d: Agent3D[]
  }
  entities?: TrackedEntity[]
  counts?: {
    pedestrians: number
    vehicles: number
    signs: number
    traffic_lights: number
  }
  depth?: {
    p30: number
    p60: number
    invert: boolean
    invert_locked: boolean
    invert_smooth: number
    rho: number
    rho_samples: number
    rho_history: number[]
    histogram: {
      bins: number[]
      p30_pos: number
      p60_pos: number
      min: number
      max: number
    }
    relief_grid: number[][]
  }
  lanes?: {
    ok: boolean
    left_fit: number[] | null
    right_fit: number[] | null
    left_curve: number[][]
    right_curve: number[][]
    center_curve: number[][]
    lateral_offset_m: number
    curvature_radius_m: number
    hough_lines: number
    left_px: number
    right_px: number
    histogram: number[]
    H_img2bev: number[][]
    H_bev2img: number[][]
  }
  mismatch?: {
    total_compared: number
    false_close: number
    false_mid: number
    false_far: number
    details: Record<string, Record<string, number>>
    confusion: Record<string, Record<string, number>>
  }
  charts?: {
    fps: number[]
    threat: number[]
  }
  events?: CriticalEvent[]
  config?: PipelineConfig
  selected_entity_id?: string | null
}

export interface ScenarioItem {
  filename: string
  path: string
  title: string
  tag: string
  desc: string
  width: number
  height: number
  fps: number
  frames: number
  duration_s: number
  active: boolean
}

declare global {
  interface Window {
    pywebview?: {
      api?: {
        pick_video_file: () => Promise<string | null>
        pick_model_file: (kind: string) => Promise<string | null>
        open_output_folder: () => Promise<boolean>
        toggle_fullscreen: () => Promise<boolean>
      }
    }
  }
}
