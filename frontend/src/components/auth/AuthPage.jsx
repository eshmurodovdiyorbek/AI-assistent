import { useState } from 'react'
import { useAuth } from '../../context/AuthContext'
import './AuthPage.css'

const emptyForm = {
  full_name: '',
  date_of_birth: '',
  phone: '',
  email: '',
  password: '',
}

export default function AuthPage() {
  const { login, register, verifyPhone, resendOtp, authError } = useAuth()
  const [mode, setMode] = useState('login')
  const [step, setStep] = useState('form')
  const [form, setForm] = useState(emptyForm)
  const [otp, setOtp] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const setField = (event) => {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
  }

  const switchMode = (nextMode) => {
    setMode(nextMode)
    setStep('form')
    setError('')
    setNotice('')
    setOtp('')
  }

  const submitLogin = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      await login(form.phone, form.password)
    } catch (err) {
      setError(err.message || 'Tizimga kirib bo‘lmadi.')
    } finally {
      setBusy(false)
    }
  }

  const submitRegister = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const result = await register(form)
      setStep('verify')
      setNotice(result?.message || 'Ro‘yxatdan o‘tish muvaffaqiyatli. Telefonni tasdiqlang.')
    } catch (err) {
      setError(err.message || 'Ro‘yxatdan o‘tishda xatolik.')
      if (err.status === 503) {
        // Backend userni SMS yuborishdan oldin bazaga saqlaydi.
        // SMS service ishlamaganda ham OTP ekraniga o'tib, keyin kodni qayta so'rash mumkin.
        setStep('verify')
        setNotice('Akkaunt yaratildi, ammo SMS xizmati hozir ishlamayapti. Eskiz sozlangandan keyin “Resend verification code” orqali kod so‘rang.')
      }
    } finally {
      setBusy(false)
    }
  }

  const submitOtp = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      const result = await verifyPhone(form.phone, otp)
      setStep('form')
      setMode('login')
      setForm((current) => ({ ...current, password: '' }))
      setOtp('')
      setNotice(result?.message || 'Telefon raqami tasdiqlandi. Endi tizimga kiring.')
    } catch (err) {
      setError(err.message || 'Kod tasdiqlanmadi.')
    } finally {
      setBusy(false)
    }
  }

  const sendAgain = async () => {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const result = await resendOtp(form.phone)
      setNotice(result?.message || 'Yangi kod yuborish so‘rovi qabul qilindi.')
    } catch (err) {
      setError(err.message || 'Kodni qayta yuborib bo‘lmadi.')
    } finally {
      setBusy(false)
    }
  }

  const today = new Date().toISOString().slice(0, 10)

  return (
    <main className="auth-page">
      <section className="auth-shell">
        <aside className="auth-brand-panel">
          <div className="auth-brand"><span className="auth-brand-icon">✦</span><span>Diyorbek AI</span></div>
          <div className="auth-brand-content">
            <span className="auth-eyebrow">YOUR PERSONAL AI ASSISTANT</span>
            <h1>One assistant.<br />Endless possibilities.</h1>
            <p>Organize your day, manage your tasks, connect your tools, and get things done with your personal AI assistant.</p>
            <div className="auth-feature"><span>✦</span><div><strong>Intelligent assistance</strong><small>Your personal AI workspace.</small></div></div>
            <div className="auth-feature"><span>◈</span><div><strong>Connected services</strong><small>Your tools in one place.</small></div></div>
            <div className="auth-feature"><span>⌁</span><div><strong>Voice and text</strong><small>Talk or type naturally.</small></div></div>
          </div>
          <div className="auth-brand-footer">© 2026 Diyorbek AI</div>
        </aside>

        <section className="auth-form-panel">
          <div className="auth-mobile-brand"><span className="auth-brand-icon">✦</span>Diyorbek AI</div>
          <div className="auth-form-wrapper">
            {step === 'verify' ? (
              <>
                <div className="auth-form-heading"><span className="auth-icon-circle">✉</span><h2>Verify your phone</h2><p>Enter the 6-digit code sent to {form.phone}.</p></div>
                {notice && <div className="auth-notice">{notice}</div>}
                {(error || authError) && <div className="auth-error">{error || authError}</div>}
                <form onSubmit={submitOtp}>
                  <label htmlFor="otp">Verification code</label>
                  <input id="otp" name="otp" type="text" inputMode="numeric" autoComplete="one-time-code" maxLength={6} pattern="[0-9]{6}" placeholder="000000" value={otp} onChange={(event) => setOtp(event.target.value.replace(/\D/g, ''))} required />
                  <button className="auth-submit" type="submit" disabled={busy || otp.length !== 6}>{busy ? 'Verifying...' : 'Verify phone'}</button>
                </form>
                <button className="auth-text-button" type="button" onClick={sendAgain} disabled={busy}>Resend verification code</button>
                <button className="auth-back-button" type="button" onClick={() => switchMode('register')}>← Back to registration</button>
              </>
            ) : (
              <>
                <div className="auth-form-heading"><span className="auth-icon-circle">✦</span><h2>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h2><p>{mode === 'login' ? 'Sign in to continue to your workspace.' : 'Create your Diyorbek AI account to get started.'}</p></div>
                <div className="auth-tabs">
                  <button type="button" className={mode === 'login' ? 'active' : ''} onClick={() => switchMode('login')}>Login</button>
                  <button type="button" className={mode === 'register' ? 'active' : ''} onClick={() => switchMode('register')}>Register</button>
                </div>
                {notice && <div className="auth-notice">{notice}</div>}
                {(error || authError) && <div className="auth-error">{error || authError}</div>}
                <form onSubmit={mode === 'login' ? submitLogin : submitRegister}>
                  {mode === 'register' && <>
                    <label htmlFor="full_name">Full name</label>
                    <input id="full_name" name="full_name" value={form.full_name} onChange={setField} placeholder="Your full name" minLength={2} maxLength={150} required />
                    <label htmlFor="date_of_birth">Date of birth</label>
                    <input id="date_of_birth" name="date_of_birth" type="date" value={form.date_of_birth} max={today} onChange={setField} required />
                    <label htmlFor="email">Email address</label>
                    <input id="email" name="email" type="email" autoComplete="email" value={form.email} onChange={setField} placeholder="you@example.com" required />
                  </>}
                  <label htmlFor="phone">Phone number</label>
                  <input id="phone" name="phone" type="tel" autoComplete="tel" value={form.phone} onChange={setField} placeholder="+998901234567" pattern="[+][1-9][0-9]{7,14}" title="International format: +998901234567" required />
                  <label htmlFor="password">Password</label>
                  <input id="password" name="password" type="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} value={form.password} onChange={setField} placeholder="At least 8 characters" minLength={8} maxLength={128} required />
                  <button className="auth-submit" type="submit" disabled={busy}>{busy ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'}</button>
                </form>
                <div className="auth-bottom-text">{mode === 'login' ? "Don't have an account?" : 'Already have an account?'}<button type="button" onClick={() => switchMode(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? 'Create one' : 'Sign in'}</button></div>
              </>
            )}
          </div>
        </section>
      </section>
    </main>
  )
}
