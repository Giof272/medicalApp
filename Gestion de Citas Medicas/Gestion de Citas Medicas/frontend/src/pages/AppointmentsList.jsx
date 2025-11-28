/**
 * AppointmentsList Page Component
 * 
 * Componente de página que muestra la lista de citas médicas del paciente.
 * Consulta las citas desde el backend y las presenta en formato de tabla.
 */

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';
import '../App.css';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080';

/**
 * Componente principal de la página de listado de citas.
 * 
 * @returns {React.ReactElement} Lista de citas con header de usuario
 */
function AppointmentsList() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  /**
   * Carga las citas del paciente desde el backend.
   * 
   * Consulta el endpoint correspondiente según el rol del usuario.
   */
  useEffect(() => {
    const fetchAppointments = async () => {
      try {
        setLoading(true);
        setError(null);

        let url;
        if (user?.role === 'PATIENT') {
          // Pacientes solo ven sus propias citas
          url = `${API_BASE_URL}/api/appointments/patient/${user.user_id}`;
        } else {
          // Doctores y admins ven todas las citas
          url = `${API_BASE_URL}/api/appointments`;
        }

        const response = await axios.get(url);
        setAppointments(response.data.appointments || []);
      } catch (err) {
        console.error('Error al cargar citas:', err);
        setError(err.response?.data?.detail || 'Error al cargar las citas');
      } finally {
        setLoading(false);
      }
    };

    if (user && user.user_id) {
      fetchAppointments();
    } else {
      setLoading(false);
    }
  }, [user]);

  /**
   * Gestiona el cierre de sesión del usuario.
   */
  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  /**
   * Formatea una fecha ISO a formato legible en español.
   */
  const formatDate = (isoDate) => {
    return new Date(isoDate).toLocaleString('es-ES', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  /**
   * Retorna el color del badge según el estado de la cita.
   */
  const getStatusColor = (status) => {
    const colors = {
      PENDING: '#fbbf24',
      CONFIRMED: '#10b981',
      CANCELLED: '#dc2626',
      COMPLETED: '#3b82f6'
    };
    return colors[status] || '#6b7280';
  };

  /**
   * Retorna el texto en español del tipo de reserva.
   */
  const getBookingTypeText = (bookingType) => {
    const types = {
      STANDARD: 'Estándar',
      INSURANCE: 'Con Seguro',
      PRIORITY: 'Prioritaria'
    };
    return types[bookingType] || bookingType;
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

  return (
    <div className="app-container">
      <header className="app-header">
        <div>
          <h1>Mis Citas Médicas</h1>
          <p className="subtitle">Sistema de Agendamiento</p>
        </div>
        <div className="user-info">
          <span className="user-email">{user.email}</span>
          <span className="user-role">{user.role}</span>
          <button onClick={() => navigate('/appointments/new')} className="btn-new-appointment">
            Nueva Cita
          </button>
          <button onClick={handleLogout} className="btn btn-logout">
            Cerrar Sesión
          </button>
        </div>
      </header>

      <main className="main-content">
        <div className="card">
          <h2>Lista de Citas</h2>

          {loading && (
            <div className="loading-message">
              <p>Cargando citas...</p>
            </div>
          )}

          {error && (
            <div className="error-message">
              <p>{error}</p>
            </div>
          )}

          {!loading && !error && appointments.length === 0 && (
            <div className="empty-message">
              <p>No tienes citas agendadas.</p>
              <button 
                onClick={() => navigate('/appointments/new')} 
                className="btn btn-primary"
                style={{ maxWidth: '300px', margin: '20px auto' }}
              >
                Agendar Primera Cita
              </button>
            </div>
          )}

          {!loading && !error && appointments.length > 0 && (
            <div className="appointments-table">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Paciente</th>
                    <th>Doctor</th>
                    <th>Fecha y Hora</th>
                    <th>Tipo</th>
                    <th>Estado</th>
                    <th>Notas</th>
                  </tr>
                </thead>
                <tbody>
                  {appointments.map((apt) => (
                    <tr key={apt.id}>
                      <td>#{apt.id}</td>
                      <td>Paciente #{apt.patient_id}</td>
                      <td>Doctor #{apt.doctor_id}</td>
                      <td>{formatDate(apt.start_time)}</td>
                      <td>
                        <span className="type-badge">
                          {getBookingTypeText(apt.booking_type)}
                        </span>
                      </td>
                      <td>
                        <span 
                          className="status-badge" 
                          style={{ backgroundColor: getStatusColor(apt.status) }}
                        >
                          {apt.status}
                        </span>
                      </td>
                      <td className="notes-cell">
                        {apt.notes || '-'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>

      <footer className="app-footer">
        <p>Sistema de Agendamiento Médico | Arquitectura de Microservicios</p>
      </footer>
    </div>
  );
}

export default AppointmentsList;
