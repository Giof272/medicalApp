/**
 * Appointments Page Component
 * 
 * Componente de página que gestiona el agendamiento de citas médicas.
 * Incluye formulario de creación de citas y manejo de respuestas del sistema.
 */

import { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import '../App.css';

// Configuración de la URL del API Gateway desde variables de entorno
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080';

/**
 * Componente principal de la página de agendamiento de citas.
 * 
 * @returns {React.ReactElement} Formulario de citas con header de usuario
 */
function Appointments() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  // Estado del formulario
  const [formData, setFormData] = useState({
    doctor_id: '',
    start_time: '',
    end_time: '',
    booking_type: 'STANDARD',
    notes: '',
    insurance_id: ''
  });

  // Estado de la UI
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState(null);
  const [doctors, setDoctors] = useState([]);
  const [loadingDoctors, setLoadingDoctors] = useState(true);

  /**
   * Carga la lista de doctores disponibles al montar el componente.
   */
  useEffect(() => {
    const fetchDoctors = async () => {
      try {
        setLoadingDoctors(true);
        const response = await axios.get(`${API_BASE_URL}/api/auth/doctors`);
        setDoctors(response.data.doctors || []);
      } catch (err) {
        console.error('Error al cargar doctores:', err);
      } finally {
        setLoadingDoctors(false);
      }
    };

    fetchDoctors();
  }, []);

  /**
   * Gestiona el cierre de sesión del usuario.
   * 
   * Ejecuta el logout del contexto de autenticación y redirige al login.
   */
  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  /**
   * Gestiona los cambios en los campos del formulario.
   * 
   * Esta función maneja los eventos onChange de todos los inputs,
   * actualizando el estado del formulario. Además, calcula automáticamente
   * la hora de finalización cuando se establece la hora de inicio.
   */
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));

    // Calcular automáticamente la hora de finalización (1 hora después de start_time)
    if (name === 'start_time' && value) {
      const startDate = new Date(value);
      startDate.setHours(startDate.getHours() + 1);
      const endTimeString = startDate.toISOString().slice(0, 16);
      setFormData(prev => ({
        ...prev,
        end_time: endTimeString
      }));
    }
  };

  /**
   * Procesa el envío del formulario al API Gateway.
   * 
   * Esta función implementa el flujo completo de creación de citas,
   * incluyendo validación de campos, preparación del payload, comunicación
   * con el patrón Facade (API Gateway) y manejo de respuestas/errores.
   * 
   * @param {Event} e - Evento de envío del formulario
   */
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    console.log('[SUBMIT] Iniciando proceso de envío');
    console.log('[SUBMIT] Usuario actual completo:', user);
    console.log('[SUBMIT] user_id disponible:', user?.user_id);
    console.log('[SUBMIT] Token en localStorage:', localStorage.getItem('token') ? 'Presente' : 'Ausente');
    
    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      // Validación del usuario
      if (!user || !user.user_id) {
        console.error('[ERROR] Usuario no disponible. User object:', user);
        console.error('[ERROR] Token:', localStorage.getItem('token'));
        console.error('[ERROR] User storage:', localStorage.getItem('user'));
        throw new Error('Tu sesión ha expirado o no es válida. Por favor cierra sesión y vuelve a iniciar sesión.');
      }

      // Validación básica
      if (!formData.doctor_id || !formData.start_time) {
        throw new Error('Por favor complete todos los campos obligatorios');
      }

      // Preparar payload para el backend usando el user_id del usuario logueado
      const payload = {
        patient_id: user.user_id, // Usar automáticamente el ID del usuario logueado
        doctor_id: parseInt(formData.doctor_id),
        start_time: formData.start_time + ':00', // Agregar segundos
        end_time: formData.end_time + ':00',
        booking_type: formData.booking_type,
        notes: formData.notes || null,
        insurance_id: formData.insurance_id || null
      };

      console.log('[REQUEST] Enviando petición al Gateway:', payload);

      // Realizar petición HTTP POST al API Gateway
      const res = await axios.post(
        `${API_BASE_URL}/api/appointments`,
        payload,
        {
          headers: {
            'Content-Type': 'application/json',
          },
          timeout: 10000 // 10 segundos de timeout
        }
      );

      console.log('[SUCCESS] Respuesta del Gateway:', res.data);

      // Mostrar respuesta exitosa
      setResponse(res.data);

      // Limpiar formulario
      setFormData({
        doctor_id: '',
        start_time: '',
        end_time: '',
        booking_type: 'STANDARD',
        notes: '',
        insurance_id: ''
      });

    } catch (err) {
      console.error('[ERROR] Error completo:', err);
      console.error('[ERROR] Error response:', err.response);
      console.error('[ERROR] Error request:', err.request);
      console.error('[ERROR] Error message:', err.message);

      // Manejar diferentes tipos de errores
      if (err.response) {
        // El servidor respondió con un código de error
        console.error('[ERROR] Respuesta del servidor con error:', err.response.data);
        setError({
          message: err.response.data.detail?.message || err.response.data.detail || 'Error al procesar la solicitud',
          status: err.response.status,
          data: err.response.data
        });
      } else if (err.request) {
        // La petición se hizo pero no hubo respuesta
        console.error('[ERROR] No hubo respuesta del servidor');
        setError({
          message: 'No se pudo conectar con el servidor. Verifique que el Gateway esté operativo.',
          status: 503
        });
      } else {
        // Error en la configuración de la petición
        setError({
          message: err.message || 'Error desconocido',
          status: 400
        });
      }
    } finally {
      setLoading(false);
    }
  };

  /**
   * Limpia los mensajes de error y éxito mostrados en la interfaz.
   * 
   * Esta función permite al usuario limpiar la pantalla de mensajes
   * sin necesidad de recargar la página o enviar un nuevo formulario.
   */
  const handleReset = () => {
    setResponse(null);
    setError(null);
  };

  // Verificar que el usuario esté cargado
  if (!user) {
    return (
      <div className="app-container">
        <div className="loading-message" style={{ paddingTop: '100px', textAlign: 'center', color: 'white' }}>
          <p>Cargando información del usuario...</p>
        </div>
      </div>
    );
  }

  // Renderizado
  return (
    <div className="app-container">
      <header className="app-header">
        <div>
          <h1>Sistema de Agendamiento Médico</h1>
          <p className="subtitle">Microservicios con Patrones de Diseño GoF</p>
        </div>
        <div className="user-info">
          <span className="user-email">{user.email}</span>
          <span className="user-role">{user.role}</span>
          <button onClick={() => navigate('/appointments')} className="btn-new-appointment">
            Ver Mis Citas
          </button>
          <button onClick={handleLogout} className="btn btn-logout">
            Cerrar Sesión
          </button>
        </div>
      </header>

      <main className="main-content">
        {/* FORMULARIO DE CITAS */}
        <div className="card">
          <h2>Agendar Nueva Cita</h2>
          
          <form onSubmit={handleSubmit} className="appointment-form">
            {/* INFORMACIÓN DEL PACIENTE */}
            <div className="form-section">
              <h3>Información del Paciente</h3>
              
              <div className="form-group">
                <label>Paciente</label>
                <input
                  type="text"
                  value={`${user.email} (ID: ${user.user_id})`}
                  disabled
                  style={{ background: '#f3f4f6', cursor: 'not-allowed' }}
                />
                <small className="helper-text">
                  Se usará tu información de usuario automáticamente
                </small>
              </div>
            </div>

            {/* SELECCIÓN DEL DOCTOR */}
            <div className="form-section">
              <h3>Selección del Doctor</h3>
              
              <div className="form-group">
                <label htmlFor="doctor_id">
                  Doctor <span className="required">*</span>
                </label>
                <select
                  id="doctor_id"
                  name="doctor_id"
                  value={formData.doctor_id}
                  onChange={handleChange}
                  required
                  disabled={loadingDoctors}
                >
                  <option value="">
                    {loadingDoctors ? 'Cargando doctores...' : 'Seleccione un doctor'}
                  </option>
                  {doctors.map((doctor) => (
                    <option key={doctor.id} value={doctor.id}>
                      {doctor.email} (ID: {doctor.id})
                    </option>
                  ))}
                </select>
                {doctors.length === 0 && !loadingDoctors && (
                  <small className="helper-text" style={{ color: '#dc2626' }}>
                    No hay doctores disponibles en el sistema
                  </small>
                )}
              </div>
            </div>

            {/* FECHA Y HORA */}
            <div className="form-section">
              <h3>Fecha y Hora</h3>
              
              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="start_time">
                    Fecha de Inicio <span className="required">*</span>
                  </label>
                  <input
                    type="datetime-local"
                    id="start_time"
                    name="start_time"
                    value={formData.start_time}
                    onChange={handleChange}
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="end_time">
                    Fecha de Fin <span className="required">*</span>
                  </label>
                  <input
                    type="datetime-local"
                    id="end_time"
                    name="end_time"
                    value={formData.end_time}
                    onChange={handleChange}
                    required
                  />
                  <small className="helper-text">
                    Se calcula automáticamente (1 hora después)
                  </small>
                </div>
              </div>
            </div>

            {/* TIPO DE CITA */}
            <div className="form-section">
              <h3>Tipo de Cita</h3>
              
              <div className="form-group">
                <label htmlFor="booking_type">Tipo de Reserva</label>
                <select
                  id="booking_type"
                  name="booking_type"
                  value={formData.booking_type}
                  onChange={handleChange}
                >
                  <option value="STANDARD">Estándar (Sin seguro)</option>
                  <option value="INSURANCE">Con Seguro Médico</option>
                  <option value="PRIORITY">Prioritaria (VIP)</option>
                </select>
              </div>

              {/* Mostrar campo de seguro solo si el tipo es INSURANCE */}
              {formData.booking_type === 'INSURANCE' && (
                <div className="form-group">
                  <label htmlFor="insurance_id">
                    ID de Aseguradora <span className="required">*</span>
                  </label>
                  <input
                    type="text"
                    id="insurance_id"
                    name="insurance_id"
                    value={formData.insurance_id}
                    onChange={handleChange}
                    placeholder="Ej: INS-12345"
                    required={formData.booking_type === 'INSURANCE'}
                    minLength="5"
                  />
                  <small className="helper-text">
                    Obligatorio para citas con seguro médico
                  </small>
                </div>
              )}
            </div>

            {/* NOTAS ADICIONALES */}
            <div className="form-section">
              <h3>Notas Adicionales</h3>
              
              <div className="form-group">
                <label htmlFor="notes">Notas (Opcional)</label>
                <textarea
                  id="notes"
                  name="notes"
                  value={formData.notes}
                  onChange={handleChange}
                  placeholder="Motivo de la consulta, síntomas, etc."
                  rows="4"
                  maxLength="500"
                />
                <small className="helper-text">
                  {formData.notes.length}/500 caracteres
                </small>
              </div>
            </div>

            {/* BOTONES */}
            <div className="form-actions">
              <button
                type="submit"
                className="btn btn-primary"
                disabled={loading}
              >
                {loading ? 'Procesando...' : 'Agendar Cita'}
              </button>

              <button
                type="button"
                className="btn btn-secondary"
                onClick={handleReset}
                disabled={loading}
              >
                Limpiar Mensajes
              </button>
            </div>
          </form>
        </div>

        {/* MENSAJES DE RESPUESTA */}
        {response && (
          <div className="card success-card">
            <h3>Cita Creada Exitosamente</h3>
            <div className="response-details">
              <p><strong>ID de la Cita:</strong> {response.id}</p>
              <p><strong>Paciente:</strong> {response.patient_id}</p>
              <p><strong>Doctor:</strong> {response.doctor_id}</p>
              <p><strong>Fecha:</strong> {new Date(response.start_time).toLocaleString('es-ES')}</p>
              <p><strong>Estado:</strong> <span className="badge">{response.status}</span></p>
              {response.insurance_id && (
                <p><strong>Seguro:</strong> {response.insurance_id}</p>
              )}
            </div>
            <div className="form-actions" style={{ marginTop: '20px' }}>
              <button 
                onClick={() => navigate('/appointments')} 
                className="btn btn-primary"
              >
                Ver Todas las Citas
              </button>
              <button 
                onClick={handleReset} 
                className="btn btn-secondary"
              >
                Agendar Otra Cita
              </button>
            </div>
          </div>
        )}

        {error && (
          <div className="card error-card">
            <h3>Error al Crear la Cita</h3>
            <div className="error-details">
              <p><strong>Mensaje:</strong> {error.message}</p>
              <p><strong>Código HTTP:</strong> {error.status}</p>
              {error.data && (
                <details className="error-trace">
                  <summary>Ver detalles técnicos</summary>
                  <pre>{JSON.stringify(error.data, null, 2)}</pre>
                </details>
              )}
            </div>
          </div>
        )}

      </main>

      <footer className="app-footer">
        <p>
          Sistema de Agendamiento Médico | Arquitectura de Microservicios
        </p>
        <p>
          <small>
            Gateway: <code>{API_BASE_URL}</code> | 
            Documentación: <a href={`${API_BASE_URL}/docs`} target="_blank" rel="noopener noreferrer">Swagger UI</a>
          </small>
        </p>
      </footer>
    </div>
  );
}

export default Appointments;
