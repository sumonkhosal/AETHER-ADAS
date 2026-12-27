import React, { useEffect, useRef } from 'react'
import { type StreamName, videoHub } from '../utils/videoHub'

interface Props {
  stream: StreamName
  className?: string
  fit?: 'fill' | 'contain'
}

export const VideoStreamCanvas: React.FC<Props> = ({
  stream,
  className = 'w-full h-full',
  fit = 'fill',
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null)

  useEffect(() => {
    const unsub = videoHub.subscribe(stream, (bmp) => {
      const canvas = canvasRef.current
      if (!canvas) return
      if (canvas.width !== bmp.width || canvas.height !== bmp.height) {
        canvas.width = bmp.width
        canvas.height = bmp.height
      }
      const ctx = canvas.getContext('2d')
      if (!ctx) return
      ctx.drawImage(bmp, 0, 0, canvas.width, canvas.height)
    })
    return unsub
  }, [stream])

  return (
    <canvas
      ref={canvasRef}
      className={`${className} ${fit === 'contain' ? 'object-contain' : 'object-fill'} block`}
    />
  )
}
