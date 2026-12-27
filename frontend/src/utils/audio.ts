// Synthesized automotive cockpit chimes using Web Audio API (zero external asset deps)

class CockpitAudioEngine {
  private ctx: AudioContext | null = null
  private lastAlertTime = 0

  private ensureContext(): AudioContext | null {
    try {
      if (!this.ctx) {
        const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext
        this.ctx = new AudioCtx()
      }
      if (this.ctx.state === 'suspended') {
        this.ctx.resume()
      }
      return this.ctx
    } catch {
      return null
    }
  }

  public playAlert(level: 'WARNING' | 'CRITICAL_AEB') {
    const nowMs = performance.now()
    const cooldown = level === 'CRITICAL_AEB' ? 900 : 2200
    if (nowMs - this.lastAlertTime < cooldown) return
    this.lastAlertTime = nowMs

    const ctx = this.ensureContext()
    if (!ctx) return

    const now = ctx.currentTime
    if (level === 'CRITICAL_AEB') {
      // Twin crisp high-urgency automotive FCW/AEB chime
      ;[0, 0.14, 0.28].forEach((offset) => {
        const osc = ctx.createOscillator()
        const gain = ctx.createGain()
        osc.type = 'triangle'
        osc.frequency.setValueAtTime(1180, now + offset)
        osc.frequency.exponentialRampToValueAtTime(880, now + offset + 0.09)
        gain.gain.setValueAtTime(0.001, now + offset)
        gain.gain.exponentialRampToValueAtTime(0.11, now + offset + 0.015)
        gain.gain.exponentialRampToValueAtTime(0.001, now + offset + 0.11)
        osc.connect(gain)
        gain.connect(ctx.destination)
        osc.start(now + offset)
        osc.stop(now + offset + 0.12)
      })
    } else {
      // Subtle amber proximity chime
      const osc = ctx.createOscillator()
      const gain = ctx.createGain()
      osc.type = 'sine'
      osc.frequency.setValueAtTime(740, now)
      gain.gain.setValueAtTime(0.001, now)
      gain.gain.exponentialRampToValueAtTime(0.06, now + 0.02)
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.18)
      osc.connect(gain)
      gain.connect(ctx.destination)
      osc.start(now)
      osc.stop(now + 0.2)
    }
  }

  public playClick() {
    const ctx = this.ensureContext()
    if (!ctx) return
    const now = ctx.currentTime
    const osc = ctx.createOscillator()
    const gain = ctx.createGain()
    osc.type = 'sine'
    osc.frequency.setValueAtTime(520, now)
    gain.gain.setValueAtTime(0.03, now)
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.05)
    osc.connect(gain)
    gain.connect(ctx.destination)
    osc.start(now)
    osc.stop(now + 0.06)
  }
}

export const cockpitAudio = new CockpitAudioEngine()
