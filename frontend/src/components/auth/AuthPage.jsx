
import { useState } from 'react'

import { useAuth } from '../../context/AuthContext'

import './AuthPage.css'


const initialForm = {
  full_name: '',
  date_of_birth: '',
  phone: '',
  email: '',
  password: '',
}


// Mahalliy sana formatini olish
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
    authError
  } = useAuth()


  const [mode, setMode] = useState('login')

  const [form, setForm] = useState(initialForm)

  const [busy, setBusy] = useState(false)

  const [error, setError] = useState('')

  const [notice, setNotice] = useState('')

  const [showPassword, setShowPassword] = useState(false)


  // Input qiymatlarini yangilash
  const setField = (event) => {

    const { name, value } = event.target

    setForm((current) => ({
      ...current,
      [name]: value
    }))

    setError('')
    setNotice('')
  }


  // Login va Register rejimini almashtirish
  const switchMode = (nextMode) => {

    setMode(nextMode)

    setError('')
    setNotice('')

    setShowPassword(false)
  }


  // Login
  const submitLogin = async (event) => {

    event.preventDefault()

    setBusy(true)
    setError('')
    setNotice('')

    try {

      await login(
        form.phone.trim(),
        form.password
      )

      // AuthContext user ma'lumotlarini oladi.
      // Muvaffaqiyatli bo'lsa App.jsx asosiy sahifani ochadi.

    } catch (err) {

      setError(
        err.message || 'Tizimga kirishda xatolik yuz berdi.'
      )

    } finally {

      setBusy(false)
    }
  }


  // Register va avtomatik Login
  const submitRegister = async (event) => {

    event.preventDefault()

    setBusy(true)
    setError('')
    setNotice('')

    try {

      // 1. Yangi foydalanuvchini yaratish
      await register({
        full_name: form.full_name.trim(),
        date_of_birth: form.date_of_birth,
        phone: form.phone.trim(),
        email: form.email.trim(),
        password: form.password
      })


      // 2. Ro'yxatdan o'tgach avtomatik Login
      await login(
        form.phone.trim(),
        form.password
      )


      // Login muvaffaqiyatli bo'lsa,
      // AuthContext user holatini yangilaydi.
      // App.jsx AuthPage o'rniga asosiy interfeysni ko'rsatadi.

    } catch (err) {

      if (err.status === 503) {

        setError(
          "Akkaunt yaratish vaqtida backend hali ham SMS tasdiqlashni talab qilyapti. Backenddagi PHONE_VERIFICATION_REQUIRED=False sozlamasini tekshiring."
        )

      } else if (err.status === 400) {

        setError(
          `${err.message} Agar avval ro'yxatdan o'tgan bo'lsangiz, Login bo'limiga o'ting.`
        )

      } else {

        setError(
          err.message || 'Ro‘yxatdan o‘tishda xatolik yuz berdi.'
        )
      }

    } finally {

      setBusy(false)
    }
  }


  return (

    <main className="auth-page">

      <section className="auth-shell">


        {/* Chap tomon: Diyorbek AI haqida */}

        <aside className="auth-brand-panel">

          <div className="auth-brand">

            <span className="auth-brand-icon">
              ✦
            </span>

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
            © 2026 Diyorbek AI
          </div>

        </aside>


        {/* O'ng tomon: Login / Register */}

        <section className="auth-form-panel">

          <div className="auth-mobile-brand">

            <span className="auth-brand-icon">
              ✦
            </span>

            Diyorbek AI

          </div>


          <div className="auth-form-wrapper">


            {/* Sarlavha */}

            <div className="auth-form-heading">

              <span className="auth-icon-circle">
                ✦
              </span>

              <h2>
                {mode === 'login'
                  ? 'Welcome back'
                  : 'Create your account'}
              </h2>

              <p>
                {mode === 'login'
                  ? 'Sign in to continue to your workspace.'
                  : 'Create your Diyorbek AI account to get started.'}
              </p>

            </div>


            {/* Login va Register tablari */}

            <div className="auth-tabs">

              <button
                type="button"
                className={mode === 'login' ? 'active' : ''}
                onClick={() => switchMode('login')}
                disabled={busy}
              >
                Login
              </button>


              <button
                type="button"
                className={mode === 'register' ? 'active' : ''}
                onClick={() => switchMode('register')}
                disabled={busy}
              >
                Register
              </button>

            </div>


            {/* Xabarlar */}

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


            {/* Form */}

            <form
              onSubmit={
                mode === 'login'
                  ? submitLogin
                  : submitRegister
              }
            >


              {/* Register uchun qo'shimcha maydonlar */}

              {mode === 'register' && (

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
                    disabled={busy}
                  />

                </>

              )}


              {/* Telefon raqami */}

              <label htmlFor="phone">
                Phone number
              </label>

              <input
                id="phone"
                name="phone"
                type="tel"
                autoComplete="tel"
                placeholder="+998901234567"
                value={form.phone}
                onChange={setField}
                pattern="[+][1-9][0-9]{7,14}"
                title="International format: +998901234567"
                required
                disabled={busy}
              />


              {/* Parol */}

              <label htmlFor="password">
                Password
              </label>

              <div className="auth-password-wrapper">

                <input
                  id="password"
                  name="password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete={
                    mode === 'login'
                      ? 'current-password'
                      : 'new-password'
                  }
                  placeholder={
                    mode === 'login'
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
                  {showPassword ? 'Hide' : 'Show'}
                </button>

              </div>


              {/* Submit */}

              <button
                className="auth-submit"
                type="submit"
                disabled={busy}
              >

                {busy
                  ? 'Please wait...'
                  : mode === 'login'
                    ? 'Sign in'
                    : 'Create account'}

              </button>

            </form>


            {/* Pastki havola */}

            <div className="auth-bottom-text">

              {mode === 'login'
                ? "Don't have an account?"
                : 'Already have an account?'}

              <button
                type="button"
                onClick={() =>
                  switchMode(
                    mode === 'login'
                      ? 'register'
                      : 'login'
                  )
                }
                disabled={busy}
              >

                {mode === 'login'
                  ? 'Create one'
                  : 'Sign in'}

              </button>

            </div>


          </div>

        </section>

      </section>

    </main>

  )
}
