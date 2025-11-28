import { createContext, useState, useContext, useEffect } from 'react'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080'

const AuthContext = createContext(null)

/**
 * Hook personalizado para acceder al contexto de autenticación.
 * 
 * Este hook proporciona acceso a las funciones de autenticación
 * y al estado del usuario en toda la aplicación.
 * 
 * @returns {Object} Contexto de autenticación con funciones y estado
 */
export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth debe usarse dentro de un AuthProvider')
  }
  return context
}

/**
 * Proveedor de contexto de autenticación.
 * 
 * Este componente envuelve la aplicación y proporciona funcionalidad
 * de autenticación a todos los componentes hijos, incluyendo login,
 * logout, registro y gestión del estado del usuario.
 */
export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  /**
   * Verifica si existe un token almacenado al cargar la aplicación.
   * 
   * Esta función se ejecuta al montar el componente para restaurar
   * la sesión del usuario si existe un token válido en localStorage.
   */
  useEffect(() => {
    const token = localStorage.getItem('token')
    const storedUser = localStorage.getItem('user')
    
    if (token && storedUser) {
      try {
        setUser(JSON.parse(storedUser))
        axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
      } catch (error) {
        console.error('[AUTH] Error al parsear usuario almacenado:', error)
        localStorage.removeItem('token')
        localStorage.removeItem('user')
      }
    }
    setLoading(false)
  }, [])

  /**
   * Registra un nuevo usuario en el sistema.
   * 
   * Esta función envía las credenciales al endpoint de registro,
   * crea una nueva cuenta y automáticamente realiza login si
   * el registro es exitoso.
   * 
   * @param {string} email - Correo electrónico del usuario
   * @param {string} password - Contraseña del usuario
   * @param {string} role - Rol del usuario (PATIENT, DOCTOR, ADMIN)
   * @returns {Promise<Object>} Usuario registrado
   * @throws {Error} Si el registro falla
   */
  const register = async (email, password, role) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/api/auth/register`, {
        email,
        password,
        role
      })
      
      console.log('[AUTH] Usuario registrado exitosamente:', response.data)
      
      // Después del registro, hacer login automáticamente
      await login(email, password)
      
      return response.data
    } catch (error) {
      console.error('[AUTH] Error en registro:', error)
      throw error
    }
  }

  /**
   * Inicia sesión con credenciales de usuario.
   * 
   * Esta función autentica al usuario, obtiene un token JWT,
   * lo almacena en localStorage y configura el header de
   * autorización para futuras peticiones.
   * 
   * @param {string} email - Correo electrónico del usuario
   * @param {string} password - Contraseña del usuario
   * @returns {Promise<Object>} Datos del token
   * @throws {Error} Si las credenciales son inválidas
   */
  const login = async (email, password) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/api/auth/login`, {
        email,
        password
      })
      
      const { access_token } = response.data
      
      // Verificar el token para obtener información del usuario
      const verifyResponse = await axios.post(`${API_BASE_URL}/api/auth/verify`, {
        token: access_token
      })
      
      if (verifyResponse.data.valid) {
        const userData = {
          user_id: verifyResponse.data.user_id,
          email: verifyResponse.data.email,
          role: verifyResponse.data.role
        }
        
        // Almacenar token y usuario
        localStorage.setItem('token', access_token)
        localStorage.setItem('user', JSON.stringify(userData))
        
        // Configurar header de autorización para futuras peticiones
        axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
        
        setUser(userData)
        
        console.log('[AUTH] Login exitoso:', userData)
        return userData
      } else {
        throw new Error('Token inválido')
      }
    } catch (error) {
      console.error('[AUTH] Error en login:', error)
      throw error
    }
  }

  /**
   * Cierra la sesión del usuario actual.
   * 
   * Esta función limpia el token del localStorage, elimina los headers
   * de autorización y resetea el estado del usuario.
   */
  const logout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    delete axios.defaults.headers.common['Authorization']
    setUser(null)
    console.log('[AUTH] Sesión cerrada')
  }

  /**
   * Verifica si el usuario está autenticado.
   * 
   * @returns {boolean} True si existe un usuario autenticado
   */
  const isAuthenticated = () => {
    return user !== null
  }

  const value = {
    user,
    loading,
    login,
    logout,
    register,
    isAuthenticated
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
