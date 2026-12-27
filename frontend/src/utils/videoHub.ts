export type StreamName = 'annotated' | 'raw' | 'depth' | 'bev'

const ID_TO_STREAM: Record<number, StreamName> = {
  1: 'annotated',
  2: 'raw',
  3: 'depth',
  4: 'bev',
}

type FrameListener = (bmp: ImageBitmap) => void

class MultiplexedVideoHub {
  private ws: WebSocket | null = null
  private listeners: Record<StreamName, Set<FrameListener>> = {
    annotated: new Set(),
    raw: new Set(),
    depth: new Set(),
    bev: new Set(),
  }
  private lastBitmap: Partial<Record<StreamName, ImageBitmap>> = {}
  private reconnectTimer: number | null = null
  private decoding: Record<StreamName, boolean> = {
    annotated: false,
    raw: false,
    depth: false,
    bev: false,
  }

  private ensureConnected() {
    if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
      return
    }
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const url = `${proto}//${window.location.host}/ws/video`
    const ws = new WebSocket(url)
    ws.binaryType = 'arraybuffer'
    this.ws = ws

    ws.onopen = () => {
      this.pushSubscriptions()
    }

    ws.onmessage = (ev) => {
      if (!(ev.data instanceof ArrayBuffer) || ev.data.byteLength < 4) return
      const bytes = new Uint8Array(ev.data)
      const streamName = ID_TO_STREAM[bytes[0]]
      if (!streamName) return
      const set = this.listeners[streamName]
      if (!set || set.size === 0 || this.decoding[streamName]) return

      this.decoding[streamName] = true
      const blob = new Blob([bytes.subarray(1)], { type: 'image/jpeg' })
      createImageBitmap(blob)
        .then((bmp) => {
          const prev = this.lastBitmap[streamName]
          this.lastBitmap[streamName] = bmp
          set.forEach((cb) => {
            try {
              cb(bmp)
            } catch {
              // ignore consumer draw error
            }
          })
          if (prev && prev !== bmp) {
            try {
              prev.close()
            } catch {
              // ignore
            }
          }
        })
        .catch(() => {
          // ignore decode glitch
        })
        .finally(() => {
          this.decoding[streamName] = false
        })
    }

    ws.onclose = () => {
      this.ws = null
      if (this.hasAnyListeners()) {
        if (this.reconnectTimer) window.clearTimeout(this.reconnectTimer)
        this.reconnectTimer = window.setTimeout(() => this.ensureConnected(), 700)
      }
    }

    ws.onerror = () => {
      ws.close()
    }
  }

  private hasAnyListeners(): boolean {
    return (Object.keys(this.listeners) as StreamName[]).some((k) => this.listeners[k].size > 0)
  }

  private pushSubscriptions() {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return
    const active = (Object.keys(this.listeners) as StreamName[]).filter(
      (k) => this.listeners[k].size > 0,
    )
    try {
      this.ws.send(JSON.stringify({ streams: active }))
    } catch {
      // ignore
    }
  }

  public subscribe(stream: StreamName, listener: FrameListener): () => void {
    this.listeners[stream].add(listener)
    this.ensureConnected()
    this.pushSubscriptions()

    // Immediately paint cached frame if already available
    const cached = this.lastBitmap[stream]
    if (cached) {
      try {
        listener(cached)
      } catch {
        // ignore
      }
    }

    return () => {
      this.listeners[stream].delete(listener)
      this.pushSubscriptions()
    }
  }
}

export const videoHub = new MultiplexedVideoHub()
