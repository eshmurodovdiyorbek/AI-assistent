
import { useState } from 'react'
import { useAuth } from '../../context/AuthContext'
import './AuthPage.css'

const initialForm = {
  full_name: '',
  date_of_birth: '',
  email: '',
  password: '',
  code: '',
  new_password: '',
}

function getYesterdayDate() {
  const date = new Date()
  date.setDate(date.getDate() - 1)

  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')

  return `${year}-${month}-${day}`
}

export default function AuthPage() {
  const {
    login,
    register,
    verifyEmail,
    resendOtp,
    forgotPassword,
    resetPassword,
    authError,
  } = useAuth()

  const [mode, setMode] = useState('login')
  const [form, setForm] = useState(initialForm)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [showPassword, setShowPassword] = useState(false)

  const setField = (event) => {
    const { name, value } = event.target

    setForm((current) => ({
      ...current,
      [name]: value,
    }))

    setError('')
    setNotice('')
  }

  const switchMode = (nextMode) => {
    setMode(nextMode)
    setError('')
    setNotice('')
    setShowPassword(false)
  }

  // LOGIN
  const submitLogin = async (event) => {
    event.preventDefault()

    setBusy(true)
    setError('')
    setNotice('')

    try {
      await login(
        form.email.trim(),
        form.password
      )
    } catch (err) {
      setError(
        err.message || 'Login failed.'
      )
    } finally {
      setBusy(false)
    }
  }

  // REGISTER
  const submitRegister = async (event) => {
    event.preventDefault()

    setBusy(true)
    setError('')
    setNotice('')

    try {
      await register({
        full_name: form.full_name.trim(),
        date_of_birth: form.date_of_birth,
        email: form.email.trim(),
        password: form.password,
      })

      setMode('verify')

      setNotice(
        'Registration successful! Please check your email for the verification code.'
      )
    } catch (err) {
      setError(
        err.message || 'Registration failed.'
      )
    } finally {
      setBusy(false)
    }
  }

  // EMAIL VERIFICATION
  const submitVerification = async (event) => {
    event.preventDefault()

    setBusy(true)
    setError('')
    setNotice('')

    try {
      await verifyEmail(
        form.email.trim(),
        form.code
      )

      setMode('login')

      setForm((current) => ({
        ...current,
        code: '',
        password: '',
      }))

      setNotice(
        'Email successfully verified! You can now log in.'
      )
    } catch (err) {
      setError(
        err.message || 'Email verification failed.'
      )
    } finally {
      setBusy(false)
    }
  }

  // RESEND EMAIL OTP
  const handleResendOtp = async () => {
    setBusy(true)
    setError('')
    setNotice('')

    try {
      await resendOtp(form.email.trim())

      setNotice(
        'A new verification code has been sent to your email.'
      )
    } catch (err) {
      setError(
        err.message || 'Could not resend verification code.'
      )
    } finally {
      setBusy(false)
    }
  }

  // FORGOT PASSWORD
  const submitForgotPassword = async (event) => {
    event.preventDefault()

    setBusy(true)
    setError('')
    setNotice('')

    try {
      await forgotPassword(form.email.trim())

      setMode('reset')

      setNotice(
        'If the account exists, a password reset code has been sent to your email.'
      )
    } catch (err) {
      setError(
        err.message || 'Could not send reset code.'
      )
    } finally {
      setBusy(false)
    }
  }

  // RESET PASSWORD
  const submitResetPassword = async (event) => {
    event.preventDefault()

    setBusy(true)
    setError('')
    setNotice('')

    try {
      await resetPassword(
        form.email.trim(),
        form.code,
        form.new_password
      )

      setMode('login')

      setForm((current) => ({
        ...current,
        password: '',
        new_password: '',
        code: '',
      }))

      setNotice(
        'Password successfully reset. Please log in with your new password.'
      )
    } catch (err) {
      setError(
        err.message || 'Password reset failed.'
      )
    } finally {
      setBusy(false)
    }
  }

  const isLogin = mode === 'login'
  const isRegister = mode === 'register'
  const isVerify = mode === 'verify'
  const isForgot = mode === 'forgot'
  const isReset = mode === 'reset'

  const submitHandler = isLogin
    ? submitLogin
    : isRegister
      ? submitRegister
      : isVerify
        ? submitVerification
        : isForgot
          ? submitForgotPassword
          : submitResetPassword

  const heading = {
    login: 'Welcome back',
    register: 'Create your account',
    verify: 'Verify your email',
    forgot: 'Forgot password?',
    reset: 'Reset your password',
  }

  const description = {
    login: 'Sign in to continue to your workspace.',
    register: 'Create your Diyorbek AI account to get started.',
    verify: 'Enter the verification code sent to your email.',
    forgot: 'Enter your email address to receive a reset code.',
    reset: 'Enter your code and choose a new password.',
  }

  return (
    <main className="auth-page">
      <section className="auth-shell">

        {/* LEFT BRAND PANEL */}
        <aside className="auth-brand-panel">

          <div className="auth-brand">
            <span className="auth-brand-icon">✦</span>
            <span>Diyorbek AI</span>
          </div>

          <div className="auth-brand-content">

            <span className="auth-eyebrow">
              YOUR PERSONAL AI ASSISTANT
            </span>

            <h1>
              One assistant.
              <br />
              Endless possibilities.
            </h1>

            <p>
              Organize your day, manage your tasks,
              connect your tools, and get things done
              with your personal AI assistant.
            </p>

            <div className="auth-feature">
              <span>✦</span>
              <div>
                <strong>Intelligent assistance</strong>
                <small>Your personal AI workspace.</small>
              </div>
            </div>

            <div className="auth-feature">
              <span>◈</span>
              <div>
                <strong>Connected services</strong>
                <small>Your tools in one place.</small>
              </div>
            </div>

            <div className="auth-feature">
              <span>⌁</span>
              <div>
                <strong>Voice and text</strong>
                <small>Talk or type naturally.</small>
              </div>
            </div>

          </div>

          <div className="auth-brand-footer">
            © 2027 Diyorbek AI Agent-Assistant
          </div>

        </aside>

        {/* RIGHT AUTH PANEL */}
        <section className="auth-form-panel">

          <div className="auth-mobile-brand">
            <span className="auth-brand-icon">✦</span>
            Diyorbek AI Agent-Assistant
          </div>

          <div className="auth-form-wrapper">

            <div className="auth-form-heading">

              <span className="auth-icon-circle">
                ✦
              </span>

              <h2>{heading[mode]}</h2>

              <p>{description[mode]}</p>

            </div>

            {/* LOGIN / REGISTER TABS */}
            {(isLogin || isRegister) && (
              <div className="auth-tabs">

                <button
                  type="button"
                  className={isLogin ? 'active' : ''}
                  onClick={() => switchMode('login')}
                  disabled={busy}
                >
                  Login
                </button>

                <button
                  type="button"
                  className={isRegister ? 'active' : ''}
                  onClick={() => switchMode('register')}
                  disabled={busy}
                >
                  Register
                </button>

              </div>
            )}

            {/* NOTICES */}
            {notice && (
              <div className="auth-notice">
                {notice}
              </div>
            )}

            {(error || authError) && (
              <div className="auth-error">
                {error || authError}
              </div>
            )}

            {/* FORM */}
            <form onSubmit={submitHandler}>

              {/* REGISTER FIELDS */}
              {isRegister && (
                <>
                  <label htmlFor="full_name">
                    Full name
                  </label>

                  <input
                    id="full_name"
                    name="full_name"
                    type="text"
                    autoComplete="name"
                    placeholder="Your full name"
                    value={form.full_name}
                    onChange={setField}
                    minLength={2}
                    maxLength={150}
                    required
                    disabled={busy}
                  />

                  <label htmlFor="date_of_birth">
                    Date of birth
                  </label>

                  <input
                    id="date_of_birth"
                    name="date_of_birth"
                    type="date"
                    value={form.date_of_birth}
                    max={getYesterdayDate()}
                    onChange={setField}
                    required
                    disabled={busy}
                  />
                </>
              )}

              {/* EMAIL */}
              {!isReset || true ? (
                <>
                  <label htmlFor="email">
                    Email address
                  </label>

                  <input
                    id="email"
                    name="email"
                    type="email"
                    autoComplete="email"
                    placeholder="you@example.com"
                    value={form.email}
                    onChange={setField}
                    maxLength={254}
                    required
                    disabled={busy || isVerify || isReset}
                  />
                </>
              ) : null}

              {/* LOGIN / REGISTER PASSWORD */}
              {(isLogin || isRegister) && (
                <>
                  <label htmlFor="password">
                    Password
                  </label>

                  <div className="auth-password-wrapper">

                    <input
                      id="password"
                      name="password"
                      type={showPassword ? 'text' : 'password'}
                      autoComplete={
                        isLogin
                          ? 'current-password'
                          : 'new-password'
                      }
                      placeholder={
                        isLogin
                          ? 'Enter your password'
                          : 'At least 8 characters'
                      }
                      value={form.password}
                      onChange={setField}
                      minLength={8}
                      maxLength={128}
                      required
                      disabled={busy}
                    />

                    <button
                      type="button"
                      className="auth-password-toggle"
                      onClick={() => setShowPassword((value) => !value)}
                      disabled={busy}
                      aria-label={
                        showPassword
                          ? 'Hide password'
                          : 'Show password'
                      }
                    >
                      <svg
                        width="20"
                        height="20"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.8"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        aria-hidden="true"
                      >
                        {showPassword ? (
                          <>
                            <path d="M3 3l18 18" />
                            <path d="M10.6 10.6a2 2 0 002.8 2.8" />
                            <path d="M9.9 5.2A10.8 10.8 0 0112 5c5.5 0 9 7 9 7a15 15 0 01-3 3.8" />
                            <path d="M6.2 6.2C4.2 7.5 3 12 3 12s3.5 7 9 7a10 10 0 004-.8" />
                          </>
                        ) : (
                          <>
                            <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z" />
                            <circle cx="12" cy="12" r="3" />
                          </>
                        )}
                      </svg>
                    </button>

                  </div>
                </>
              )}

              {/* EMAIL VERIFICATION CODE */}
              {(isVerify || isReset) && (
                <>
                  <label htmlFor="code">
                    Verification code
                  </label>

                  <input
                    id="code"
                    name="code"
                    type="text"
                    inputMode="numeric"
                    autoComplete="one-time-code"
                    placeholder="Enter 6-digit code"
                    value={form.code}
                    onChange={setField}
                    minLength={6}
                    maxLength={6}
                    pattern="[0-9]{6}"
                    required
                    disabled={busy}
                  />
                </>
              )}

              {/* NEW PASSWORD */}
              {isReset && (
                <>
                  <label htmlFor="new_password">
                    New password
                  </label>

                  <div className="auth-password-wrapper">
                    <input
                      id="new_password"
                      name="new_password"
                      type={showPassword ? 'text' : 'password'}
                      placeholder="At least 8 characters"
                      value={form.new_password}
                      onChange={setField}
                      minLength={8}
                      maxLength={128}
                      required
                      disabled={busy}
                    />

                    <button
                      type="button"
                      className="auth-password-toggle"
                      onClick={() => setShowPassword((value) => !value)}
                      disabled={busy}
                      aria-label={
                        showPassword
                          ? 'Hide password'
                          : 'Show password'
                      }
                    >
                      <svg
                        width="20"
                        height="20"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.8"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      >
                        <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z" />
                        <circle cx="12" cy="12" r="3" />
                      </svg>
                    </button>
                  </div>
                </>
              )}

              {/* SUBMIT BUTTON */}
              <button
                className="auth-submit"
                type="submit"
                disabled={busy}
              >
                {busy
                  ? 'Please wait...'
                  : isLogin
                    ? 'Sign in'
                    : isRegister
                      ? 'Create account'
                      : isVerify
                        ? 'Verify email'
                        : isForgot
                          ? 'Send reset code'
                          : 'Reset password'}
              </button>

            </form>

            {/* FORGOT PASSWORD */}
            {isLogin && (
              <div className="auth-bottom-text">
                <button
                  type="button"
                  onClick={() => switchMode('forgot')}
                  disabled={busy}
                >
                  Forgot password?
                </button>
              </div>
            )}

            {/* RESEND VERIFICATION CODE */}
            {isVerify && (
              <div className="auth-bottom-text">
                Didn't receive the code?

                <button
                  type="button"
                  onClick={handleResendOtp}
                  disabled={busy}
                >
                  Resend code
                </button>
              </div>
            )}

            {/* BACK TO LOGIN */}
            {(isVerify || isForgot || isReset) && (
              <div className="auth-bottom-text">
                <button
                  type="button"
                  onClick={() => switchMode('login')}
                  disabled={busy}
                >
                  Back to login
                </button>
              </div>
            )}

            {/* LOGIN / REGISTER SWITCH */}
            {(isLogin || isRegister) && (
              <div className="auth-bottom-text">

                {isLogin
                  ? "Don't have an account?"
                  : 'Already have an account?'}

                <button
                  type="button"
                  onClick={() =>
                    switchMode(isLogin ? 'register' : 'login')
                  }
                  disabled={busy}
                >
                  {isLogin ? 'Create one' : 'Sign in'}
                </button>

              </div>
            )}

          </div>
        </section>
      </section>
    </main>
  )
}
