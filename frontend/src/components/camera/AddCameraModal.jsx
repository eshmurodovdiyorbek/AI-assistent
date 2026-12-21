
import { useEffect, useState } from 'react'
import './AddCameraModal.css'

export default function AddCameraModal({
  availableDevices,
  onDiscover,
  onClose,
  onAdd,
  canAdd
}) {
  const [cameraType, setCameraType] = useState('local')
  const [selectedDevice, setSelectedDevice] = useState('')
  const [cameraName, setCameraName] = useState('')
  const [streamUrl, setStreamUrl] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    if (availableDevices.length > 0) {
      setSelectedDevice(availableDevices[0].deviceId)
    }
  }, [availableDevices])

  const handleSubmit = event => {
    event.preventDefault()
    setError('')

    if (!canAdd) {
      setError('Kamera ulash limiti tugagan.')
      return
    }

    if (!cameraName.trim()) {
      setError('Kamera nomini kiriting.')
      return
    }

    if (cameraType === 'local') {
      const device = availableDevices.find(
        item => item.deviceId === selectedDevice
      )

      if (!device) {
        setError('Avval mavjud kamerani aniqlang va tanlang.')
        return
      }

      onAdd({
        type: 'local',
        name: cameraName.trim(),
        deviceId: device.deviceId
      })

      return
    }

    const cleanUrl = streamUrl.trim()

    if (
      !cleanUrl.startsWith('rtsp://') &&
      !cleanUrl.startsWith('rtsps://')
    ) {
      setError(
        'IP kamera manzili rtsp:// yoki rtsps:// bilan boshlanishi kerak.'
      )
      return
    }

    onAdd({
      type: 'ip',
      name: cameraName.trim(),
      streamUrl: cleanUrl
    })
  }

  return (
    <div
      className="add-camera-overlay"
      onMouseDown={event => {
        if (event.target === event.currentTarget) {
          onClose()
        }
      }}
    >

      <section
        className="add-camera-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="add-camera-title"
      >

        <div className="add-camera-header">
          <div>
            <span>CAMERA MANAGEMENT</span>
            <h2 id="add-camera-title">Add New Camera</h2>
          </div>

          <button
            type="button"
            className="add-camera-close"
            onClick={onClose}
            aria-label="Close"
          >
            ×
          </button>
        </div>

        <div className="camera-type-selector">

          <button
            type="button"
            className={cameraType === 'local' ? 'selected' : ''}
            onClick={() => {
              setCameraType('local')
              setError('')
            }}
          >
            📷 Local Camera
          </button>

          <button
            type="button"
            className={cameraType === 'ip' ? 'selected' : ''}
            onClick={() => {
              setCameraType('ip')
              setError('')
            }}
          >
            🌐 IP Camera
          </button>

        </div>

        <form onSubmit={handleSubmit}>

          <label htmlFor="camera-name">
            Camera Name
          </label>

          <input
            id="camera-name"
            value={cameraName}
            onChange={event => setCameraName(event.target.value)}
            placeholder="Example: Office Camera"
            maxLength={80}
          />

          {cameraType === 'local' ? (

            <>
              <label htmlFor="camera-device">
                Available Devices
              </label>

              <select
                id="camera-device"
                value={selectedDevice}
                onChange={event => setSelectedDevice(event.target.value)}
              >
                <option value="">Select a camera</option>

                {availableDevices.map((device, index) => (
                  <option
                    key={device.deviceId || index}
                    value={device.deviceId}
                  >
                    {device.label || `Camera ${index + 1}`}
                  </option>
                ))}

              </select>

              <button
                type="button"
                className="camera-refresh-devices"
                onClick={onDiscover}
              >
                ↻ Detect Available Cameras
              </button>

              {availableDevices.length === 0 && (
                <p className="camera-modal-hint">
                  Kameralarni ko‘rish uchun avval Detect Cameras
                  tugmasi orqali brauzer ruxsatini bering.
                </p>
              )}

            </>

          ) : (

            <>
              <label htmlFor="camera-stream-url">
                RTSP Stream URL
              </label>

              <input
                id="camera-stream-url"
                value={streamUrl}
                onChange={event => setStreamUrl(event.target.value)}
                placeholder="rtsp://192.168.1.100:554/stream1"
              />

              <p className="camera-modal-hint">
                IP Camera jonli oqimi backend va media server
                qo‘shilgandan keyin ishlaydi. Hozircha faqat
                kamera ma’lumotini kiritamiz. Login va parolni
                bu maydonga yozmang.
              </p>
            </>

          )}

          {error && (
            <div className="add-camera-error">
              {error}
            </div>
          )}

          <div className="add-camera-actions">

            <button
              type="button"
              className="add-camera-cancel"
              onClick={onClose}
            >
              Cancel
            </button>

            <button
              type="submit"
              className="add-camera-submit"
              disabled={!canAdd}
            >
              Add Camera
            </button>

          </div>

        </form>

      </section>
    </div>
  )
}
