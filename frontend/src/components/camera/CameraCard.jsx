
import { useEffect, useRef, useState } from 'react'
import './CameraCard.css'

export default function CameraCard({
  camera,
  onRemove,
  onStatusChange
}) {
  const videoRef = useRef(null)
  const streamRef = useRef(null)

  const [isStreaming, setIsStreaming] = useState(false)
  const [error, setError] = useState('')

  const isLocalCamera = camera.type === 'local'

  const startCamera = async () => {
    if (!isLocalCamera) {
      setError(
        'IP kamera uchun backend va media server ulanishi kerak.'
      )
      return
    }

    if (!navigator.mediaDevices?.getUserMedia) {
      setError('Brauzer kamera ulanishini qo‘llab-quvvatlamaydi.')
      return
    }

    try {
      setError('')

      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          deviceId: {
            exact: camera.deviceId
          },
          width: { ideal: 1280 },
          height: { ideal: 720 }
        },
        audio: false
      })

      streamRef.current = stream

      if (videoRef.current) {
        videoRef.current.srcObject = stream
        await videoRef.current.play()
      }

      setIsStreaming(true)
      onStatusChange?.(camera.id, 'connected')

    } catch (error) {
      if (error.name === 'NotAllowedError') {
        setError('Kameradan foydalanishga ruxsat berilmadi.')
      } else if (error.name === 'NotFoundError') {
        setError('Tanlangan kamera topilmadi.')
      } else if (error.name === 'NotReadableError') {
        setError('Kamera boshqa dastur tomonidan ishlatilmoqda.')
      } else {
        setError('Kamerani ishga tushirishda xatolik yuz berdi.')
      }

      onStatusChange?.(camera.id, 'disconnected')
    }
  }

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => {
        track.stop()
      })

      streamRef.current = null
    }

    if (videoRef.current) {
      videoRef.current.srcObject = null
    }

    setIsStreaming(false)
    onStatusChange?.(camera.id, 'disconnected')
  }

  useEffect(() => {
    return () => {
      streamRef.current?.getTracks().forEach(track => {
        track.stop()
      })
    }
  }, [])

  const handleRemove = () => {
    stopCamera()
    onRemove(camera.id)
  }

  return (
    <article className="camera-card">

      <div className="camera-card-header">

        <div>
          <span className="camera-card-type">
            {isLocalCamera ? 'LOCAL CAMERA' : 'IP CAMERA'}
          </span>

          <h3>{camera.name}</h3>
        </div>

        <span
          className={`camera-status ${
            isStreaming ? 'online' : 'offline'
          }`}
        >
          {isStreaming ? 'Connected' : 'Offline'}
        </span>

      </div>

      <div className="camera-video-container">

        {isLocalCamera ? (
          <>
            <video
              ref={videoRef}
              className={`camera-card-video ${
                isStreaming ? 'visible' : ''
              }`}
              autoPlay
              playsInline
              muted
            />

            {!isStreaming && (
              <div className="camera-video-placeholder">
                <span>📷</span>
                <p>Camera is not active</p>
              </div>
            )}
          </>
        ) : (
          <div className="camera-video-placeholder">
            <span>🌐</span>
            <p>IP stream requires backend connection</p>
          </div>
        )}

      </div>

      {error && (
        <div className="camera-card-error">
          {error}
        </div>
      )}

      <div className="camera-card-info">
        <span>
          {isLocalCamera
            ? 'USB / Phone device'
            : 'Network camera'}
        </span>

        <span>
          {isStreaming ? 'Live preview' : 'Not streaming'}
        </span>
      </div>

      <div className="camera-card-actions">

        {isLocalCamera ? (
          isStreaming ? (
            <button
              type="button"
              className="camera-stop-button"
              onClick={stopCamera}
            >
              Stop Camera
            </button>
          ) : (
            <button
              type="button"
              className="camera-connect-button"
              onClick={startCamera}
            >
              Connect Camera
            </button>
          )
        ) : (
          <button
            type="button"
            className="camera-disabled-button"
            disabled
          >
            Backend Required
          </button>
        )}

        <button
          type="button"
          className="camera-remove-button"
          onClick={handleRemove}
        >
          Remove
        </button>

      </div>

    </article>
  )
}
