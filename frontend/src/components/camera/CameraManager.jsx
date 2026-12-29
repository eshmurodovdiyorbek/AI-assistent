import { useEffect, useState } from 'react'
import cameraService from '../../services/cameraService'
import './CameraManager.css'

export default function CameraManager({ onBack }) {
  const [cameras, setCameras] = useState([])
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [name, setName] = useState('')
  const [cameraType, setCameraType] = useState('usb')
  const [selectedCamera, setSelectedCamera] = useState('')
  const [activeStreams, setActiveStreams] = useState({})
  const [image, setImage] = useState(null)

  const load = async () => {
    try {
      const [cameraList, eventList] = await Promise.all([
        cameraService.getAll(),
        cameraService.getAllEvents(),
      ])
      setCameras(cameraList)
      setEvents(eventList)
      setSelectedCamera((current) => current || cameraList[0]?.id || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let active = true
    const loadInitial = async () => {
      try {
        const [cameraList, eventList] = await Promise.all([cameraService.getAll(), cameraService.getAllEvents()])
        if (!active) return
        setCameras(cameraList)
        setEvents(eventList)
        setSelectedCamera(cameraList[0]?.id || '')
      } catch (err) {
        if (active) setError(err.message)
      } finally {
        if (active) setLoading(false)
      }
    }
    loadInitial()
    return () => { active = false }
  }, [])

  const addCamera = async (event) => {
    event.preventDefault()
    if (!name.trim()) return
    setBusy(true); setError(''); setNotice('')
    try {
      const camera = await cameraService.create({ name: name.trim(), camera_type: cameraType })
      setCameras((current) => [...current, camera])
      setSelectedCamera(camera.id)
      setName('')
      setNotice('Camera was registered in your account.')
    } catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }

  const removeCamera = async (id) => {
    if (!window.confirm('Remove this camera?')) return
    setBusy(true); setError('')
    try {
      await cameraService.remove(id)
      setCameras((current) => current.filter((item) => item.id !== id))
      if (selectedCamera === id) setSelectedCamera('')
      setNotice('Camera removed.')
      const nextEvents = await cameraService.getAllEvents()
      setEvents(nextEvents)
    } catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }

  const toggleStream = async (camera) => {
    setBusy(true); setError(''); setNotice('')
    try {
      const isActive = Boolean(activeStreams[camera.id])
      const stream = isActive
        ? await cameraService.stopStream(camera.id)
        : await cameraService.startStream(camera.id)
      setActiveStreams((current) => ({ ...current, [camera.id]: !isActive }))
      setNotice(`Stream session status: ${stream.status}.`)
      await load()
    } catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }

  const analyzeImage = async (event) => {
    event.preventDefault()
    if (!selectedCamera || !image) return
    setBusy(true); setError(''); setNotice('')
    try {
      const result = await cameraService.analyze(selectedCamera, image)
      setNotice(result ? `Analysis completed: ${result.description}` : 'Image analyzed. No camera event was detected.')
      setImage(null)
      event.target.reset()
      setEvents(await cameraService.getAllEvents())
    } catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }

  return (
    <section className="camera-manager">
      <header className="camera-manager-header">
        <div><button type="button" className="camera-back-button" onClick={onBack}>← Back to Integrations</button><h1>AI Camera System</h1><p>Register cameras, manage stream sessions, and analyze uploaded frames.</p></div>
        <button type="button" className="camera-add-button" onClick={load} disabled={busy}>↻ Refresh</button>
      </header>
      {error && <div className="camera-manager-error">{error}</div>}
      {notice && <div className="camera-manager-notice">{notice}</div>}

      <div className="camera-stat-grid">
        <article className="camera-stat-card"><span>Registered cameras</span><strong>{cameras.length}</strong></article>
        <article className="camera-stat-card"><span>Connected status</span><strong>{cameras.filter((camera) => camera.status === 'connected').length}</strong></article>
        <article className="camera-stat-card"><span>Detected events</span><strong>{events.length}</strong></article>
        <article className="camera-stat-card"><span>Camera limit</span><strong>5</strong></article>
      </div>

      <div className="camera-api-grid">
        <section className="camera-panel-card">
          <div className="camera-section-header"><div><h2>Register a camera</h2><p>Add a camera to your backend account.</p></div></div>
          <form className="camera-api-form" onSubmit={addCamera}>
            <label>Camera name<input value={name} onChange={(e) => setName(e.target.value)} minLength={2} maxLength={120} placeholder="Office camera" required /></label>
            <label>Camera type<select value={cameraType} onChange={(e) => setCameraType(e.target.value)}><option value="usb">USB</option><option value="phone">Phone</option><option value="ip">IP camera</option></select></label>
            <button className="camera-add-button" type="submit" disabled={busy}>Add camera +</button>
          </form>
          <div className="camera-api-note">Registering a camera saves its configuration. The current backend creates stream sessions, but it does not yet provide a live WebRTC/RTSP video player.</div>
        </section>

        <section className="camera-panel-card">
          <div className="camera-section-header"><div><h2>Analyze an image</h2><p>Upload a frame for the backend OpenCV analyzer.</p></div></div>
          <form className="camera-api-form" onSubmit={analyzeImage}>
            <label>Camera<select value={selectedCamera} onChange={(e) => setSelectedCamera(e.target.value)} required><option value="">Select camera</option>{cameras.map((camera) => <option value={camera.id} key={camera.id}>{camera.name}</option>)}</select></label>
            <label>Image<input type="file" accept="image/jpeg,image/png,image/webp" onChange={(e) => setImage(e.target.files?.[0] || null)} required /></label>
            <button className="camera-add-button" type="submit" disabled={busy || !selectedCamera || !image}>Analyze image</button>
          </form>
        </section>
      </div>

      <div className="camera-section-header camera-list-heading"><div><h2>Your cameras</h2><p>These records are loaded from your FastAPI backend.</p></div><span className="camera-count">{cameras.length} / 5</span></div>
      {loading ? <div className="camera-empty-state">Loading cameras...</div> : cameras.length === 0 ? <div className="camera-empty-state"><div className="camera-empty-icon">📷</div><h3>No cameras registered</h3><p>Add your first USB, phone, or IP camera above.</p></div> : <div className="camera-grid">{cameras.map((camera) => <article className="camera-card" key={camera.id}>
        <div className="camera-card-top"><span className="camera-card-icon">◉</span><span className={`camera-status ${camera.status}`}>{camera.status}</span></div>
        <h3>{camera.name}</h3><p>{camera.camera_type.toUpperCase()} camera</p><small>Created {new Date(camera.created_at).toLocaleString()}</small>
        <div className="camera-card-actions"><button type="button" className="camera-action-button" disabled={busy} onClick={() => toggleStream(camera)}>{activeStreams[camera.id] ? 'Stop stream session' : 'Start stream session'}</button><button type="button" className="camera-remove-button" disabled={busy} onClick={() => removeCamera(camera.id)}>Remove</button></div>
      </article>)}</div>}

      <section className="camera-panel-card camera-events-panel"><div className="camera-section-header"><div><h2>Recent camera events</h2><p>Events returned by the backend analyzer.</p></div></div>
        {events.length === 0 ? <div className="camera-empty-state compact">No camera events detected yet.</div> : <div className="camera-event-list">{events.slice(0, 12).map((item) => <article className="camera-event-row" key={item.id}><span className="camera-event-icon">⌁</span><div><strong>{item.event_type}</strong><p>{item.description}</p><small>{new Date(item.detected_at).toLocaleString()} {item.confidence == null ? '' : `· confidence ${Math.round(item.confidence * 100)}%`}</small></div></article>)}</div>}
      </section>
    </section>
  )
}
