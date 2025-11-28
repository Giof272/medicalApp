import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Auth.css';
import './Auth.css'

/**
 * Componente de inicio de sesión.
 * 
 * Esta pantalla permite a los usuarios autenticarse en el sistema
 * mediante email y contraseña, obteniendo un token JWT para
 * acceder a las funcionalidades protegidas.
 */
function Login() {
  const navigate = useNavigate()
  const { login } = useAuth()
  
  const [formData, setFormData] = useState({
    email: '',
    password: ''
  })
  
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  /**
   * Maneja los cambios en los campos del formulario.
   */
  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
    // Limpiar error al escribir
    if (error) setError(null)
  }

  /**
   * Procesa el envío del formulario de login.
   * 
   * Valida las credenciales y, si son correctas, redirige
   * al usuario a la pantalla correspondiente según su rol.
   */
  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)

    try {
      const userData = await login(formData.email, formData.password)
      console.log('[LOGIN] Autenticación exitosa, redirigiendo...')
      
      // Redirigir según el rol del usuario
      if (userData.role === 'DOCTOR') {
        navigate('/doctor')
      } else {
        navigate('/appointments')
      }
    } catch (err) {
      console.error('[LOGIN] Error:', err)
      const errorMessage = err.response?.data?.detail || 'Error al iniciar sesión. Verifica tus credenciales.'
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h1>Iniciar Sesión</h1>
          <p>Sistema de Agendamiento Médico</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label htmlFor="email">Correo Electrónico</label>
            <input
              type="email"
              id="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="tu@email.com"
              required
              autoComplete="email"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Contraseña</label>
            <input
              type="password"
              id="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Tu contraseña"
              required
              autoComplete="current-password"
            />
          </div>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          <button 
            type="submit" 
            className="btn btn-primary btn-full"
            disabled={loading}
          >
            {loading ? 'Iniciando sesión...' : 'Iniciar Sesión'}
          </button>
        </form>

        <div className="auth-footer">
          <p>
            ¿No tienes cuenta? <Link to="/register">Regístrate aquí</Link>
          </p>
        </div>
      </div>
    </div>
  )
}

export default Login
