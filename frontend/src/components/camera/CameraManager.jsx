
import { useCallback, useEffect, useState } from 'react'
import CameraCard from './CameraCard'
import AddCameraModal from './AddCameraModal'
import './CameraManager.css'

const MAX_CAMERAS_PER_USER = 5

export default function CameraManager({ onBack }) {
  const [cameras, setCameras] = useState([])
  const [availableDevices, setAvailableDevices] = useState([])
  const [showAddModal, setShowAddModal] = useState(false)
  const [discovering, setDiscovering] = useState(false)
  const [error, setError] = useState('')

  const connectedCount = cameras.filter(
    camera => camera.status === 'connected'
  ).length

  const refreshDevices = useCallback(async () => {
    if (!navigator.mediaDevices?.enumerateDevices) {
      setError(
        'Brauzeringiz kamera qurilmalarini aniqlashni qo‘llab-quvvatlamaydi.'
      )
      return
    }

    try {
      const devices = await navigator.mediaDevices.enumerateDevices()

      const videoDevices = devices
        .filter(device => device.kind === 'videoinput')
        .map((device, index) => ({
          deviceId: device.deviceId,
          label: device.label || `Camera ${index + 1}`
        }))

      setAvailableDevices(videoDevices)
      setError('')
    } catch {
      setError('Kameralarni aniqlashda xatolik yuz berdi.')
    }
  }, [])

  const discoverCameras = async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      setError(
        'Kamera uchun HTTPS yoki localhost talab qilinadi.'
      )
      return
    }

    setDiscovering(true)
    setError('')

    let temporaryStream = null

    try {
      // Brauzerdan kamera ruxsatini olish
      temporaryStream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: false
      })

      // Faqat ruxsat olish uchun ochilgan oqimni to'xtatamiz
      temporaryStream.getTracks().forEach(track => track.stop())
      temporaryStream = null

      await refreshDevices()

    } catch (error) {
      if (error.name === 'NotAllowedError') {
        setError('Kamera ishlatish uchun ruxsat bering.')
      } else if (error.name === 'NotFoundError') {
        setError('Qurilmada kamera topilmadi.')
      } else {
        setError('Kameraga ulanishda xatolik yuz berdi.')
      }
    } finally {
      temporaryStream?.getTracks().forEach(track => track.stop())
      setDiscovering(false)
    }
  }

  useEffect(() => {
    refreshDevices()
  }, [refreshDevices])

  const addCamera = cameraData => {
    if (cameras.length >= MAX_CAMERAS_PER_USER) {
      setError(
        `Hozircha maksimal ${MAX_CAMERAS_PER_USER} ta kamera ulash mumkin.`
      )
      return
    }

    const id = window.crypto?.randomUUID?.() || String(Date.now())

    const newCamera = {
      ...cameraData,
      id,
      status: cameraData.type === 'ip'
        ? 'backend_required'
        : 'disconnected'
    }

    setCameras(current => [...current, newCamera])
    setShowAddModal(false)
    setError('')
  }

  const removeCamera = cameraId => {
    setCameras(current =>
      current.filter(camera => camera.id !== cameraId)
    )
  }

  const updateCameraStatus = (cameraId, status) => {
    setCameras(current =>
      current.map(camera =>
        camera.id === cameraId
          ? { ...camera, status }
          : camera
      )
    )
  }

  return (
    <section className="camera-manager">

      <header className="camera-manager-header">
        <div>
          <button
            type="button"
            className="camera-back-button"
            onClick={onBack}
          >
            ← Back to Integrations
          </button>

          <h1>AI Camera System</h1>

          <p>
            Manage your cameras and monitor connected devices.
          </p>
        </div>

        <button
          type="button"
          className="camera-add-button"
          onClick={() => setShowAddModal(true)}
          disabled={cameras.length >= MAX_CAMERAS_PER_USER}
        >
          + Add Camera
        </button>
      </header>

      {error && (
        <div className="camera-manager-error">
          {error}
        </div>
      )}

      <div className="camera-stat-grid">

        <article className="camera-stat-card">
          <span>Total Cameras</span>
          <strong>{cameras.length}</strong>
        </article>

        <article className="camera-stat-card">
          <span>Active Cameras</span>
          <strong>{connectedCount}</strong>
        </article>

        <article className="camera-stat-card">
          <span>Detected Local Cameras</span>
          <strong>{availableDevices.length}</strong>
        </article>

        <article className="camera-stat-card">
          <span>Camera Limit</span>
          <strong>{MAX_CAMERAS_PER_USER}</strong>
        </article>

      </div>

      <div className="camera-section-header">
        <div>
          <h2>Your Cameras</h2>
          <p>
            Connect and manage USB, mobile and IP cameras.
          </p>
        </div>

        <button
          type="button"
          className="camera-discover-button"
          onClick={discoverCameras}
          disabled={discovering}
        >
          {discovering ? 'Detecting...' : 'Detect Cameras'}
        </button>
      </div>

      {cameras.length === 0 ? (

        <div className="camera-empty-state">
          <div className="camera-empty-icon">📷</div>

          <h3>No cameras connected</h3>

          <p>
            Add your first USB, phone or IP camera to get started.
          </p>

          <button
            type="button"
            onClick={() => setShowAddModal(true)}
          >
            Add Your First Camera
          </button>
        </div>

      ) : (

        <div className="camera-grid">

          {cameras.map(camera => (
            <CameraCard
              key={camera.id}
              camera={camera}
              onRemove={removeCamera}
              onStatusChange={updateCameraStatus}
            />
          ))}

        </div>

      )}

      {showAddModal && (
        <AddCameraModal
          availableDevices={availableDevices}
          onDiscover={discoverCameras}
          onClose={() => setShowAddModal(false)}
          onAdd={addCamera}
          canAdd={cameras.length < MAX_CAMERAS_PER_USER}
        />
      )}

    </section>
  )
}
