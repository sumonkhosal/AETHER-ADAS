import React, { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { Box, Camera, Compass, Eye, Layers, Sparkles } from 'lucide-react'
import type { Agent3D, TelemetryData } from '../types'

interface Props {
  telemetry: TelemetryData | null
  selectedEntityId: string | null
  onSelectEntity: (id: string | null) => void
  compact?: boolean
}

type CamPreset = 'chase' | 'radar' | 'cockpit' | 'iso'

interface ProjectedBadge {
  id: string
  label: string
  sub: string
  x: number
  y: number
  risk: number
  kind: Agent3D['kind']
  selected: boolean
}

const CAM_PRESETS: Record<
  CamPreset,
  { yaw: number; pitch: number; dist: number; targetZ: number; targetY: number; label: string }
> = {
  chase: { yaw: 0, pitch: 0.34, dist: 14.5, targetZ: 9.5, targetY: 0.6, label: 'Chase' },
  radar: { yaw: 0, pitch: 1.46, dist: 27.0, targetZ: 14.0, targetY: 0.0, label: 'Radar' },
  cockpit: { yaw: 0, pitch: 0.14, dist: 5.5, targetZ: 13.0, targetY: 1.35, label: 'Cockpit' },
  iso: { yaw: 0.56, pitch: 0.52, dist: 21.0, targetZ: 11.0, targetY: 0.4, label: 'Isometric' },
}

function buildEgoCar(): {
  group: THREE.Group
  brakeMat: THREE.MeshBasicMaterial
  corridorMat: THREE.MeshBasicMaterial
} {
  const group = new THREE.Group()

  // Main sculpted lower body
  const bodyGeo = new THREE.BoxGeometry(1.92, 0.58, 4.35)
  const bodyMat = new THREE.MeshStandardMaterial({
    color: 0x0f172a,
    metalness: 0.78,
    roughness: 0.24,
    emissive: 0x082f49,
    emissiveIntensity: 0.25,
  })
  const body = new THREE.Mesh(bodyGeo, bodyMat)
  body.position.set(0, 0.52, 0)
  group.add(body)

  // Glowing cyan trim wireframe around ego chassis
  const edges = new THREE.EdgesGeometry(bodyGeo)
  const edgeMat = new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.65 })
  const wire = new THREE.LineSegments(edges, edgeMat)
  wire.position.copy(body.position)
  group.add(wire)

  // Aerodynamic glass cabin
  const cabinGeo = new THREE.BoxGeometry(1.56, 0.5, 2.2)
  const cabinMat = new THREE.MeshStandardMaterial({
    color: 0x1e293b,
    metalness: 0.9,
    roughness: 0.12,
    transparent: true,
    opacity: 0.88,
  })
  const cabin = new THREE.Mesh(cabinGeo, cabinMat)
  cabin.position.set(0, 1.0, -0.18)
  group.add(cabin)

  const cabinWire = new THREE.LineSegments(
    new THREE.EdgesGeometry(cabinGeo),
    new THREE.LineBasicMaterial({ color: 0x67e8f9, transparent: true, opacity: 0.45 }),
  )
  cabinWire.position.copy(cabin.position)
  group.add(cabinWire)

  // Roof LiDAR / sensor puck
  const lidar = new THREE.Mesh(
    new THREE.CylinderGeometry(0.18, 0.22, 0.14, 16),
    new THREE.MeshBasicMaterial({ color: 0x22d3ee }),
  )
  lidar.position.set(0, 1.32, 0.15)
  group.add(lidar)

  // Front DRL light bar
  const drl = new THREE.Mesh(
    new THREE.BoxGeometry(1.74, 0.08, 0.08),
    new THREE.MeshBasicMaterial({ color: 0x67e8f9 }),
  )
  drl.position.set(0, 0.62, 2.18)
  group.add(drl)

  // Dynamic brake tail-light bar (flares crimson on AEB / Warning)
  const brakeMat = new THREE.MeshBasicMaterial({ color: 0xef4444 })
  const brakeBar = new THREE.Mesh(new THREE.BoxGeometry(1.76, 0.11, 0.08), brakeMat)
  brakeBar.position.set(0, 0.64, -2.18)
  group.add(brakeBar)

  // Wheels
  const wheelGeo = new THREE.CylinderGeometry(0.32, 0.32, 0.22, 16)
  wheelGeo.rotateZ(Math.PI / 2)
  const wheelMat = new THREE.MeshStandardMaterial({ color: 0x020617, roughness: 0.7 })
  ;[
    [-0.95, 0.32, 1.32],
    [0.95, 0.32, 1.32],
    [-0.95, 0.32, -1.32],
    [0.95, 0.32, -1.32],
  ].forEach(([wx, wy, wz]) => {
    const w = new THREE.Mesh(wheelGeo, wheelMat)
    w.position.set(wx, wy, wz)
    group.add(w)
  })

  // Volumetric headlight beams
  const beamGeo = new THREE.ConeGeometry(2.6, 13.5, 24, 1, true)
  beamGeo.rotateX(-Math.PI / 2)
  const beamMat = new THREE.MeshBasicMaterial({
    color: 0x38bdf8,
    transparent: true,
    opacity: 0.06,
    side: THREE.DoubleSide,
    depthWrite: false,
  })
  const beamL = new THREE.Mesh(beamGeo, beamMat)
  beamL.position.set(-0.68, 0.45, 8.8)
  const beamR = beamL.clone()
  beamR.position.x = 0.68
  group.add(beamL, beamR)

  // Dynamic Ego Safety Corridor Ribbon ahead of vehicle
  const corridorGeo = new THREE.PlaneGeometry(2.55, 16.0)
  corridorGeo.rotateX(-Math.PI / 2)
  const corridorMat = new THREE.MeshBasicMaterial({
    color: 0x10b981,
    transparent: true,
    opacity: 0.14,
    side: THREE.DoubleSide,
    depthWrite: false,
  })
  const corridor = new THREE.Mesh(corridorGeo, corridorMat)
  corridor.position.set(0, 0.03, 10.3)
  group.add(corridor)

  return { group, brakeMat, corridorMat }
}

function createAgentMesh(agent: Agent3D, isSelected: boolean): THREE.Group {
  const g = new THREE.Group()
  const isCrit = agent.risk >= 72
  const isWarn = agent.risk >= 48

  if (agent.kind === 'person') {
    const col = isCrit ? 0xf43f5e : isWarn ? 0xfbbf24 : 0x38bdf8
    const body = new THREE.Mesh(
      new THREE.CapsuleGeometry(0.28, 0.85, 6, 12),
      new THREE.MeshStandardMaterial({
        color: col,
        emissive: col,
        emissiveIntensity: isCrit ? 0.65 : 0.3,
        roughness: 0.3,
      }),
    )
    body.position.y = 0.82
    g.add(body)

    const head = new THREE.Mesh(
      new THREE.SphereGeometry(0.2, 12, 12),
      new THREE.MeshStandardMaterial({
        color: 0xe2e8f0,
        emissive: col,
        emissiveIntensity: 0.35,
      }),
    )
    head.position.y = 1.62
    g.add(head)

    // Ground danger halo ring
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.55, isCrit ? 1.15 : 0.78, 28),
      new THREE.MeshBasicMaterial({
        color: col,
        transparent: true,
        opacity: isCrit ? 0.72 : 0.4,
        side: THREE.DoubleSide,
        depthWrite: false,
      }),
    )
    ring.rotation.x = -Math.PI / 2
    ring.position.y = 0.04
    ring.name = 'pulseRing'
    g.add(ring)
  } else if (agent.kind === 'vehicle') {
    const lab = agent.label.toLowerCase()
    let dims: [number, number, number] = [1.9, 1.45, 4.3]
    if (lab === 'bus') dims = [2.55, 3.05, 9.6]
    else if (lab === 'truck') dims = [2.45, 2.75, 7.2]
    else if (lab === 'motorcycle' || lab === 'bicycle') dims = [0.85, 1.25, 2.1]

    const col = isCrit
      ? 0xf43f5e
      : agent.intent === 'APPROACHING'
      ? 0xf59e0b
      : isSelected
      ? 0x22d3ee
      : 0x34d399

    const boxGeo = new THREE.BoxGeometry(dims[0], dims[1], dims[2])
    const boxMat = new THREE.MeshStandardMaterial({
      color: col,
      transparent: true,
      opacity: 0.24,
      emissive: col,
      emissiveIntensity: 0.25,
      roughness: 0.2,
      metalness: 0.4,
    })
    const mesh = new THREE.Mesh(boxGeo, boxMat)
    mesh.position.y = dims[1] / 2 + 0.08
    g.add(mesh)

    const wire = new THREE.LineSegments(
      new THREE.EdgesGeometry(boxGeo),
      new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: 0.95 }),
    )
    wire.position.copy(mesh.position)
    g.add(wire)

    // Base shadow footprint
    const pad = new THREE.Mesh(
      new THREE.PlaneGeometry(dims[0] + 0.35, dims[2] + 0.35),
      new THREE.MeshBasicMaterial({
        color: col,
        transparent: true,
        opacity: 0.16,
        side: THREE.DoubleSide,
        depthWrite: false,
      }),
    )
    pad.rotation.x = -Math.PI / 2
    pad.position.y = 0.03
    g.add(pad)
  } else if (agent.kind === 'traffic_light') {
    const st = agent.label.toUpperCase()
    const col = st === 'RED' ? 0xf43f5e : st === 'YELLOW' ? 0xfbbf24 : st === 'GREEN' ? 0x22c55e : 0x94a3b8
    const pole = new THREE.Mesh(
      new THREE.CylinderGeometry(0.08, 0.1, 4.6, 8),
      new THREE.MeshStandardMaterial({ color: 0x334155 }),
    )
    pole.position.y = 2.3
    g.add(pole)

    const box = new THREE.Mesh(
      new THREE.BoxGeometry(0.55, 1.35, 0.42),
      new THREE.MeshStandardMaterial({ color: 0x0f172a }),
    )
    box.position.y = 4.6
    g.add(box)

    const orb = new THREE.Mesh(
      new THREE.SphereGeometry(0.24, 14, 14),
      new THREE.MeshBasicMaterial({ color: col }),
    )
    orb.position.set(0, st === 'RED' ? 4.95 : st === 'GREEN' ? 4.25 : 4.6, -0.22)
    g.add(orb)
  } else {
    // Traffic Sign
    const isDanger = agent.label.includes('STOP') || agent.label.includes('NO ENTRY')
    const col = isDanger ? 0xf43f5e : 0x38bdf8
    const pole = new THREE.Mesh(
      new THREE.CylinderGeometry(0.06, 0.06, 2.8, 8),
      new THREE.MeshStandardMaterial({ color: 0x475569 }),
    )
    pole.position.y = 1.4
    g.add(pole)

    const plate = new THREE.Mesh(
      new THREE.CylinderGeometry(0.46, 0.46, 0.08, isDanger ? 8 : 4),
      new THREE.MeshBasicMaterial({ color: col }),
    )
    plate.rotation.x = Math.PI / 2
    plate.position.y = 2.95
    g.add(plate)
  }

  // Kalman velocity & predicted trajectory arrow
  const speed = Math.hypot(agent.vx, agent.vz)
  if ((agent.kind === 'person' || agent.kind === 'vehicle') && speed > 0.35) {
    const dir = new THREE.Vector3(agent.vx, 0, agent.vz).normalize()
    const len = Math.min(6.5, Math.max(1.4, speed * 0.9))
    const arrowCol = isCrit ? 0xf43f5e : 0x22d3ee
    const arrow = new THREE.ArrowHelper(dir, new THREE.Vector3(0, 0.32, 0), len, arrowCol, 0.65, 0.42)
    g.add(arrow)
  }

  // Selected target beacon ring
  if (isSelected) {
    const selRing = new THREE.Mesh(
      new THREE.RingGeometry(1.5, 1.72, 32),
      new THREE.MeshBasicMaterial({
        color: 0xffffff,
        transparent: true,
        opacity: 0.9,
        side: THREE.DoubleSide,
      }),
    )
    selRing.rotation.x = -Math.PI / 2
    selRing.position.y = 0.08
    g.add(selRing)
  }

  return g
}

export const TacticalWorld3D: React.FC<Props> = ({
  telemetry,
  selectedEntityId,
  onSelectEntity,
  compact = false,
}) => {
  const mountRef = useRef<HTMLDivElement | null>(null)
  const telemetryRef = useRef<TelemetryData | null>(telemetry)
  const selectedRef = useRef<string | null>(selectedEntityId)
  const [camPreset, setCamPreset] = useState<CamPreset>('chase')
  const [showDepthMesh, setShowDepthMesh] = useState(true)
  const [showLabels, setShowLabels] = useState(true)
  const [badges, setBadges] = useState<ProjectedBadge[]>([])

  const showDepthMeshRef = useRef(showDepthMesh)
  const showLabelsRef = useRef(showLabels)

  // Camera orbit state
  const camStateRef = useRef({
    yaw: CAM_PRESETS.chase.yaw,
    pitch: CAM_PRESETS.chase.pitch,
    dist: CAM_PRESETS.chase.dist,
    targetZ: CAM_PRESETS.chase.targetZ,
    targetY: CAM_PRESETS.chase.targetY,
    desiredYaw: CAM_PRESETS.chase.yaw,
    desiredPitch: CAM_PRESETS.chase.pitch,
    desiredDist: CAM_PRESETS.chase.dist,
    desiredTargetZ: CAM_PRESETS.chase.targetZ,
    desiredTargetY: CAM_PRESETS.chase.targetY,
    dragging: false,
    lastX: 0,
    lastY: 0,
  })

  useEffect(() => {
    telemetryRef.current = telemetry
  }, [telemetry])

  useEffect(() => {
    selectedRef.current = selectedEntityId
  }, [selectedEntityId])

  useEffect(() => {
    showDepthMeshRef.current = showDepthMesh
  }, [showDepthMesh])

  useEffect(() => {
    showLabelsRef.current = showLabels
  }, [showLabels])

  const applyPreset = (p: CamPreset) => {
    setCamPreset(p)
    const cfg = CAM_PRESETS[p]
    camStateRef.current.desiredYaw = cfg.yaw
    camStateRef.current.desiredPitch = cfg.pitch
    camStateRef.current.desiredDist = cfg.dist
    camStateRef.current.desiredTargetZ = cfg.targetZ
    camStateRef.current.desiredTargetY = cfg.targetY
  }

  useEffect(() => {
    const container = mountRef.current
    if (!container) return

    const scene = new THREE.Scene()
    scene.background = new THREE.Color(0x04070f)
    scene.fog = new THREE.FogExp2(0x04070f, 0.017)

    const camera = new THREE.PerspectiveCamera(
      52,
      Math.max(1, container.clientWidth) / Math.max(1, container.clientHeight),
      0.2,
      160,
    )

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' })
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
    renderer.setSize(container.clientWidth, container.clientHeight)
    container.appendChild(renderer.domElement)

    // Lighting
    const amb = new THREE.AmbientLight(0x94a3b8, 0.85)
    const dir = new THREE.DirectionalLight(0x38bdf8, 1.35)
    dir.position.set(10, 24, 6)
    const rim = new THREE.DirectionalLight(0xa855f7, 0.65)
    rim.position.set(-14, 12, -10)
    scene.add(amb, dir, rim)

    // Ground plane + tactical grid + radar distance arcs
    const grid = new THREE.GridHelper(90, 45, 0x164e63, 0x0f172a)
    grid.position.set(0, 0, 22)
    scene.add(grid)

    // Distance rings at 10m, 20m, 30m
    ;[10, 20, 30].forEach((r) => {
      const arcPts: THREE.Vector3[] = []
      for (let a = -Math.PI * 0.42; a <= Math.PI * 0.42; a += 0.08) {
        arcPts.push(new THREE.Vector3(Math.sin(a) * r, 0.02, Math.cos(a) * r))
      }
      const arcGeo = new THREE.BufferGeometry().setFromPoints(arcPts)
      const arcLine = new THREE.Line(
        arcGeo,
        new THREE.LineBasicMaterial({ color: 0x1e3a5f, transparent: true, opacity: 0.65 }),
      )
      scene.add(arcLine)
    })

    // Animated road motion dashes
    const dashGroup = new THREE.Group()
    const dashGeo = new THREE.PlaneGeometry(0.14, 1.8)
    dashGeo.rotateX(-Math.PI / 2)
    const dashMat = new THREE.MeshBasicMaterial({
      color: 0x334155,
      transparent: true,
      opacity: 0.65,
      side: THREE.DoubleSide,
    })
    for (let z = 0; z < 46; z += 4.6) {
      const d1 = new THREE.Mesh(dashGeo, dashMat)
      d1.position.set(-3.7, 0.015, z)
      const d2 = new THREE.Mesh(dashGeo, dashMat)
      d2.position.set(3.7, 0.015, z)
      dashGroup.add(d1, d2)
    }
    scene.add(dashGroup)

    // Ego Vehicle
    const { group: egoCar, brakeMat, corridorMat } = buildEgoCar()
    scene.add(egoCar)

    // Dynamic Lane Ribbons Group (updated from live BEV polynomials!)
    const laneGroup = new THREE.Group()
    scene.add(laneGroup)

    // Dynamic Agents Group
    const agentsGroup = new THREE.Group()
    scene.add(agentsGroup)

    // Holographic Live Depth Anything V2 3D Terrain Mesh (28 x 16 grid!)
    const cols = 28
    const rows = 16
    const depthGeo = new THREE.PlaneGeometry(24, 34, cols - 1, rows - 1)
    depthGeo.rotateX(-Math.PI / 2)
    const depthMat = new THREE.MeshBasicMaterial({
      color: 0x8b5cf6,
      wireframe: true,
      transparent: true,
      opacity: 0.22,
      depthWrite: false,
    })
    const depthMesh = new THREE.Mesh(depthGeo, depthMat)
    depthMesh.position.set(0, 0.05, 22)
    scene.add(depthMesh)

    // Smooth agent position interpolation cache
    const smoothPos = new Map<string, { x: number; z: number }>()
    let lastBuiltKey = ''
    let lastFrameSeq = -1
    let badgeTick = 0

    // Pointer orbit interactions
    const onPointerDown = (e: PointerEvent) => {
      camStateRef.current.dragging = true
      camStateRef.current.lastX = e.clientX
      camStateRef.current.lastY = e.clientY
    }
    const onPointerMove = (e: PointerEvent) => {
      if (!camStateRef.current.dragging) return
      const dx = e.clientX - camStateRef.current.lastX
      const dy = e.clientY - camStateRef.current.lastY
      camStateRef.current.lastX = e.clientX
      camStateRef.current.lastY = e.clientY
      camStateRef.current.desiredYaw = THREE.MathUtils.clamp(
        camStateRef.current.desiredYaw - dx * 0.006,
        -1.5,
        1.5,
      )
      camStateRef.current.desiredPitch = THREE.MathUtils.clamp(
        camStateRef.current.desiredPitch + dy * 0.005,
        0.1,
        1.48,
      )
    }
    const onPointerUp = () => {
      camStateRef.current.dragging = false
    }
    const onWheel = (e: WheelEvent) => {
      e.preventDefault()
      camStateRef.current.desiredDist = THREE.MathUtils.clamp(
        camStateRef.current.desiredDist + e.deltaY * 0.012,
        6,
        38,
      )
    }

    const dom = renderer.domElement
    dom.addEventListener('pointerdown', onPointerDown)
    window.addEventListener('pointermove', onPointerMove)
    window.addEventListener('pointerup', onPointerUp)
    dom.addEventListener('wheel', onWheel, { passive: false })

    const resizeObserver = new ResizeObserver(() => {
      if (!container) return
      const w = Math.max(1, container.clientWidth)
      const h = Math.max(1, container.clientHeight)
      camera.aspect = w / h
      camera.updateProjectionMatrix()
      renderer.setSize(w, h)
    })
    resizeObserver.observe(container)

    let rafId = 0
    const clock = new THREE.Clock()

    const rebuildLaneMesh = (tel: TelemetryData) => {
      while (laneGroup.children.length > 0) {
        const ch = laneGroup.children.pop()!
        if ((ch as THREE.Mesh).geometry) (ch as THREE.Mesh).geometry.dispose()
      }
      const lanes = tel.lanes
      if (!lanes || !lanes.ok || lanes.left_curve.length < 4 || lanes.right_curve.length < 4) {
        // Subtle default straight reference rails
        const lPts = [new THREE.Vector3(-1.85, 0.04, 1.5), new THREE.Vector3(-1.85, 0.04, 34)]
        const rPts = [new THREE.Vector3(1.85, 0.04, 1.5), new THREE.Vector3(1.85, 0.04, 34)]
        laneGroup.add(
          new THREE.Line(
            new THREE.BufferGeometry().setFromPoints(lPts),
            new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.3 }),
          ),
          new THREE.Line(
            new THREE.BufferGeometry().setFromPoints(rPts),
            new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.3 }),
          ),
        )
        return
      }

      // Map normalized BEV coordinates [x in 0..1, y in 0..1 (1=bottom/near, 0=top/far)] to 3D meters
      const to3D = ([xn, yn]: number[]) => {
        const xM = (xn - 0.5) * 7.2
        const zM = 2.0 + (1.0 - yn) * 32.0
        return new THREE.Vector3(xM, 0.06, zM)
      }

      const leftPts = lanes.left_curve.map(to3D)
      const rightPts = lanes.right_curve.map(to3D)
      const centerPts = lanes.center_curve.map(to3D)

      // Filled translucent lane corridor strip
      const verts: number[] = []
      const n = Math.min(leftPts.length, rightPts.length)
      for (let i = 0; i < n - 1; i++) {
        const l0 = leftPts[i]
        const r0 = rightPts[i]
        const l1 = leftPts[i + 1]
        const r1 = rightPts[i + 1]
        verts.push(l0.x, 0.04, l0.z, r0.x, 0.04, r0.z, l1.x, 0.04, l1.z)
        verts.push(r0.x, 0.04, r0.z, r1.x, 0.04, r1.z, l1.x, 0.04, l1.z)
      }
      const stripGeo = new THREE.BufferGeometry()
      stripGeo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3))
      const alert = tel.situation?.alert_level
      const laneFillColor =
        alert === 'CRITICAL_AEB' ? 0xf43f5e : alert === 'WARNING' ? 0xf59e0b : 0x06b6d4
      laneGroup.add(
        new THREE.Mesh(
          stripGeo,
          new THREE.MeshBasicMaterial({
            color: laneFillColor,
            transparent: true,
            opacity: 0.16,
            side: THREE.DoubleSide,
            depthWrite: false,
          }),
        ),
      )

      // Glowing Left, Right, and Center polynomial curves
      laneGroup.add(
        new THREE.Line(
          new THREE.BufferGeometry().setFromPoints(leftPts),
          new THREE.LineBasicMaterial({ color: 0x38bdf8 }),
        ),
        new THREE.Line(
          new THREE.BufferGeometry().setFromPoints(rightPts),
          new THREE.LineBasicMaterial({ color: 0x818cf8 }),
        ),
        new THREE.Line(
          new THREE.BufferGeometry().setFromPoints(centerPts),
          new THREE.LineBasicMaterial({ color: 0x34d399, transparent: true, opacity: 0.85 }),
        ),
      )
    }

    const animate = () => {
      rafId = requestAnimationFrame(animate)
      const dt = Math.min(0.05, clock.getDelta())
      const t = clock.elapsedTime
      const tel = telemetryRef.current

      // Smooth camera interpolation
      const cs = camStateRef.current
      cs.yaw += (cs.desiredYaw - cs.yaw) * 0.1
      cs.pitch += (cs.desiredPitch - cs.pitch) * 0.1
      cs.dist += (cs.desiredDist - cs.dist) * 0.1
      cs.targetZ += (cs.desiredTargetZ - cs.targetZ) * 0.1
      cs.targetY += (cs.desiredTargetY - cs.targetY) * 0.1

      const camX = Math.sin(cs.yaw) * Math.cos(cs.pitch) * cs.dist
      const camY = Math.max(0.8, Math.sin(cs.pitch) * cs.dist)
      const camZ = cs.targetZ - Math.cos(cs.yaw) * Math.cos(cs.pitch) * cs.dist
      camera.position.set(camX, camY, camZ)
      camera.lookAt(0, cs.targetY, cs.targetZ + 4.0)

      // Animate scrolling dashes when playing
      if (tel?.playing) {
        dashGroup.children.forEach((c) => {
          c.position.z -= dt * 11.5
          if (c.position.z < -2) c.position.z += 46
        })
      }

      // Ego alert visuals
      const alertLevel = tel?.situation?.alert_level || 'NOMINAL'
      if (alertLevel === 'CRITICAL_AEB') {
        const flash = 0.5 + 0.5 * Math.sin(t * 16)
        brakeMat.color.setHex(flash > 0.35 ? 0xff1e42 : 0x991b1b)
        corridorMat.color.setHex(0xf43f5e)
        corridorMat.opacity = 0.22 + 0.16 * flash
      } else if (alertLevel === 'WARNING') {
        brakeMat.color.setHex(0xf59e0b)
        corridorMat.color.setHex(0xfbbf24)
        corridorMat.opacity = 0.2
      } else if (alertLevel === 'ADVISORY') {
        brakeMat.color.setHex(0x991b1b)
        corridorMat.color.setHex(0x38bdf8)
        corridorMat.opacity = 0.15
      } else {
        brakeMat.color.setHex(0x7f1d1d)
        corridorMat.color.setHex(0x10b981)
        corridorMat.opacity = 0.13
      }

      // Update depth relief terrain mesh
      depthMesh.visible = showDepthMeshRef.current && Boolean(tel?.depth?.relief_grid?.length)
      if (depthMesh.visible && tel?.depth?.relief_grid) {
        const gridData = tel.depth.relief_grid
        const pos = depthGeo.attributes.position as THREE.BufferAttribute
        const gRows = gridData.length
        const gCols = gridData[0]?.length || 0
        if (gRows === rows && gCols === cols) {
          for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
              const idx = r * cols + c
              const val = gridData[rows - 1 - r][c]
              // Subtle holographic elevation relief for closer obstacles
              pos.setY(idx, Math.max(0, (val - 0.38) * 3.8))
            }
          }
          pos.needsUpdate = true
        }
      }

      // Sync lanes & agents when new frame arrives
      if (tel && tel.ready && tel.frame_seq !== lastFrameSeq) {
        lastFrameSeq = tel.frame_seq ?? -1
        rebuildLaneMesh(tel)

        const agents = tel.situation?.agents_3d || []
        const key =
          agents.map((a) => `${a.id}:${a.label}:${a.intent}:${Math.round(a.risk / 15)}`).join('|') +
          `|sel:${selectedRef.current || ''}`

        if (key !== lastBuiltKey) {
          lastBuiltKey = key
          while (agentsGroup.children.length > 0) {
            agentsGroup.remove(agentsGroup.children[0])
          }
          for (const ag of agents) {
            const m = createAgentMesh(ag, selectedRef.current === ag.id)
            m.userData = { agent: ag }
            const prev = smoothPos.get(ag.id) || { x: ag.x, z: ag.z }
            m.position.set(prev.x, 0, prev.z)
            agentsGroup.add(m)
          }
        } else {
          // Update metadata for interpolation
          const byId = new Map(agents.map((a) => [a.id, a]))
          agentsGroup.children.forEach((child) => {
            const oldAg = child.userData.agent as Agent3D | undefined
            if (oldAg && byId.has(oldAg.id)) {
              child.userData.agent = byId.get(oldAg.id)
            }
          })
        }
      }

      // Smoothly lerp 3D agent positions & pulse warning rings
      const projected: ProjectedBadge[] = []
      const w = container.clientWidth
      const h = container.clientHeight

      agentsGroup.children.forEach((child) => {
        const ag = child.userData.agent as Agent3D | undefined
        if (!ag) return
        const prev = smoothPos.get(ag.id) || { x: ag.x, z: ag.z }
        prev.x += (ag.x - prev.x) * 0.24
        prev.z += (ag.z - prev.z) * 0.24
        smoothPos.set(ag.id, prev)
        child.position.set(prev.x, 0, prev.z)

        const ring = child.getObjectByName('pulseRing')
        if (ring && ag.risk >= 50) {
          const s = 1.0 + 0.22 * Math.sin(t * 9)
          ring.scale.set(s, s, 1)
        }

        if (showLabelsRef.current) {
          const anchor = new THREE.Vector3(
            prev.x,
            ag.kind === 'traffic_light' ? 5.6 : ag.kind === 'sign' ? 3.8 : ag.kind === 'person' ? 2.2 : 2.5,
            prev.z,
          )
          anchor.project(camera)
          if (anchor.z < 1 && anchor.z > -1) {
            const sx = (anchor.x * 0.5 + 0.5) * w
            const sy = (-anchor.y * 0.5 + 0.5) * h
            if (sx > 24 && sx < w - 24 && sy > 24 && sy < h - 24) {
              projected.push({
                id: ag.id,
                label:
                  ag.kind === 'person'
                    ? `${ag.id} · ${ag.intent !== 'UNKNOWN' ? ag.intent : ag.dist}`
                    : ag.kind === 'vehicle'
                    ? `${ag.id} ${ag.label.toUpperCase()}`
                    : `${ag.id} · ${ag.label}`,
                sub: `${ag.z.toFixed(1)}m · ${ag.dist}`,
                x: sx,
                y: sy,
                risk: ag.risk,
                kind: ag.kind,
                selected: selectedRef.current === ag.id,
              })
            }
          }
        }
      })

      badgeTick++
      if (badgeTick % 3 === 0) {
        // Screen-space de-overlap: prioritize selected & highest-risk agents
        projected.sort((a, b) => Number(b.selected) - Number(a.selected) || b.risk - a.risk)
        const placed: ProjectedBadge[] = []
        for (const cand of projected) {
          const collides = placed.some(
            (p) => Math.abs(p.x - cand.x) < 88 && Math.abs(p.y - cand.y) < 26,
          )
          if (!collides && placed.length < 9) {
            placed.push(cand)
          }
        }
        setBadges(placed)
      }

      renderer.render(scene, camera)
    }

    animate()

    return () => {
      cancelAnimationFrame(rafId)
      resizeObserver.disconnect()
      dom.removeEventListener('pointerdown', onPointerDown)
      window.removeEventListener('pointermove', onPointerMove)
      window.removeEventListener('pointerup', onPointerUp)
      dom.removeEventListener('wheel', onWheel)
      renderer.dispose()
      if (dom.parentElement === container) {
        container.removeChild(dom)
      }
    }
  }, [])

  return (
    <div className="relative w-full h-full overflow-hidden rounded-xl glass-panel select-none">
      {/* WebGL Canvas Mount */}
      <div ref={mountRef} className="w-full h-full cursor-grab active:cursor-grabbing" />

      {/* Projected crisp 3D agent callout pills */}
      {showLabels && (
        <div className="pointer-events-none absolute inset-0 overflow-hidden">
          {badges.map((b) => {
            const ringCls =
              b.risk >= 72
                ? 'border-rose-400/80 bg-rose-950/85 text-rose-100 shadow-glowRed'
                : b.risk >= 48
                ? 'border-amber-400/80 bg-amber-950/80 text-amber-100'
                : b.selected
                ? 'border-white bg-cyan-950/90 text-white'
                : 'border-cyan-400/40 bg-obsidian-950/80 text-cyan-100'
            return (
              <button
                key={b.id}
                onClick={(e) => {
                  e.stopPropagation()
                  onSelectEntity(b.selected ? null : b.id)
                }}
                style={{ left: `${b.x}px`, top: `${b.y}px` }}
                className={`pointer-events-auto absolute -translate-x-1/2 -translate-y-full px-1.5 py-0.5 rounded border text-[10px] font-mono leading-tight backdrop-blur-md transition-colors ${ringCls}`}
              >
                <div className="font-semibold whitespace-nowrap">{b.label}</div>
                {!compact && <div className="text-[9px] opacity-75">{b.sub}</div>}
              </button>
            )
          })}
        </div>
      )}

      {/* Top Overlay Toolbar (non-overlapping flex layout) */}
      <div className="absolute top-2 left-2 right-2 flex items-center justify-between gap-2 pointer-events-none z-10">
        <div className="flex items-center gap-1.5 min-w-0">
          <div className="px-2 py-1 rounded-lg bg-obsidian-950/85 border border-cyan-500/30 backdrop-blur-md flex items-center gap-1.5 shrink-0">
            <Box className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
            <span className="text-[10px] font-semibold tracking-wider text-cyan-100 uppercase whitespace-nowrap">
              {compact ? '3D World' : '3D Tactical World'}
            </span>
          </div>
          {!compact && telemetry?.lanes?.ok && (
            <div className="px-2 py-1 rounded-lg bg-obsidian-950/75 border border-emerald-500/30 text-[10px] font-mono text-emerald-300 backdrop-blur-md whitespace-nowrap">
              OFFSET {telemetry.lanes.lateral_offset_m >= 0 ? '+' : ''}
              {telemetry.lanes.lateral_offset_m.toFixed(2)}m · R=
              {telemetry.lanes.curvature_radius_m > 2500
                ? 'STRAIGHT'
                : `${Math.round(telemetry.lanes.curvature_radius_m)}m`}
            </div>
          )}
        </div>

        <div className="flex items-center gap-1 pointer-events-auto shrink-0">
          <div className="flex items-center bg-obsidian-950/85 border border-slate-700/60 rounded-lg p-0.5 backdrop-blur-md">
            {(Object.keys(CAM_PRESETS) as CamPreset[]).map((key) => (
              <button
                key={key}
                type="button"
                onClick={() => applyPreset(key)}
                className={`px-1.5 py-0.5 rounded text-[10px] font-medium transition-all ${
                  camPreset === key
                    ? 'bg-cyan-500/25 text-cyan-200 border border-cyan-400/40'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                {compact && key === 'iso' ? 'Iso' : CAM_PRESETS[key].label}
              </button>
            ))}
          </div>

          <button
            type="button"
            onClick={() => setShowDepthMesh((v) => !v)}
            title="Toggle live Depth Anything V2 3D holographic relief mesh"
            className={`px-2 py-1 rounded-lg border text-[10px] font-medium flex items-center gap-1 backdrop-blur-md transition-all ${
              showDepthMesh
                ? 'bg-violet-500/25 border-violet-400/50 text-violet-200'
                : 'bg-obsidian-950/80 border-slate-700/60 text-slate-400 hover:text-slate-200'
            }`}
          >
            <Sparkles className="w-3 h-3" />
            <span>{compact ? 'Mesh' : 'Depth Mesh'}</span>
          </button>

          <button
            type="button"
            onClick={() => setShowLabels((v) => !v)}
            title="Toggle 3D floating labels"
            className={`p-1 rounded-lg border backdrop-blur-md transition-all ${
              showLabels
                ? 'bg-cyan-500/20 border-cyan-400/40 text-cyan-200'
                : 'bg-obsidian-950/80 border-slate-700/60 text-slate-400'
            }`}
          >
            <Eye className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Bottom Interactive Hint + Compact Lane Telemetry */}
      <div className="absolute bottom-2 left-2 right-2 flex items-center justify-between gap-2 pointer-events-none">
        <div className="flex items-center gap-1.5 text-[10px] font-mono text-slate-400/85 bg-obsidian-950/75 px-2 py-0.5 rounded border border-slate-800/70 truncate">
          <Compass className="w-3 h-3 text-cyan-400 shrink-0" />
          <span className="truncate">Drag orbit · Scroll zoom · Click badge to lock</span>
        </div>
        {compact && telemetry?.lanes?.ok && (
          <div className="px-2 py-0.5 rounded bg-obsidian-950/80 border border-emerald-500/30 text-[9px] font-mono text-emerald-300 shrink-0">
            OFF {telemetry.lanes.lateral_offset_m >= 0 ? '+' : ''}
            {telemetry.lanes.lateral_offset_m.toFixed(2)}m
          </div>
        )}
      </div>
    </div>
  )
}
