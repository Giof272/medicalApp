import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import '../App.css';

const DoctorDashboard = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedAppointment, setSelectedAppointment] = useState(null);
  const [observations, setObservations] = useState('');
  const [statusUpdate, setStatusUpdate] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  console.log('[DOCTOR DASHBOARD] Renderizado, user:', user);

  const statusColors = {
    PENDING: '#fbbf24',
    CONFIRMED: '#3b82f6',
    COMPLETED: '#10b981',
    CANCELLED: '#ef4444'
  };

  const statusLabels = {
    PENDING: 'Pendiente',
    CONFIRMED: 'Confirmada',
    COMPLETED: 'Completada',
    CANCELLED: 'Cancelada'
  };

  useEffect(() => {
    if (user?.user_id) {
      console.log('[DOCTOR DASHBOARD] Cargando citas para doctor ID:', user.user_id);
      fetchAppointments();
    }
  }, [user]);

  const fetchAppointments = async () => {
    if (!user?.user_id) {
      console.error('[DOCTOR DASHBOARD] No hay user_id disponible');
      setError('Error: No se pudo obtener el ID del usuario');
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError('');
      console.log('[DOCTOR DASHBOARD] Solicitando citas del doctor:', user.user_id);
      const response = await axios.get(`/api/appointments/doctor/${user.user_id}`);
      console.log('[DOCTOR DASHBOARD] Citas recibidas:', response.data);
      setAppointments(response.data.appointments || []);
    } catch (err) {
      console.error('[DOCTOR DASHBOARD] Error al obtener citas:', err);
      setError('Error al cargar las citas: ' + (err.response?.data?.detail || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateStatus = async (appointmentId) => {
    if (!statusUpdate) {
      alert('Por favor selecciona un estado');
      return;
    }

    try {
      console.log('[DOCTOR DASHBOARD] Actualizando estado de cita', appointmentId, 'a', statusUpdate);
      const response = await axios.patch(`/api/appointments/${appointmentId}/status`, {
        new_status: statusUpdate
      });
      console.log('[DOCTOR DASHBOARD] Estado actualizado:', response.data);
      
      setSuccessMessage('Estado actualizado correctamente');
      setStatusUpdate('');
      setSelectedAppointment(null);
      fetchAppointments();
      
      setTimeout(() => setSuccessMessage(''), 3000);
    } catch (err) {
      console.error('[DOCTOR DASHBOARD] Error al actualizar estado:', err);
      alert('Error al actualizar el estado de la cita: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleAddObservations = async (appointmentId) => {
    if (!observations.trim()) {
      alert('Por favor escribe las observaciones');
      return;
    }

    try {
      console.log('[DOCTOR DASHBOARD] Guardando observaciones para cita', appointmentId);
      const response = await axios.patch(`/api/appointments/${appointmentId}/observations`, {
        observations: observations
      });
      console.log('[DOCTOR DASHBOARD] Observaciones guardadas:', response.data);
      
      setSuccessMessage('Observaciones guardadas correctamente');
      setObservations('');
      setSelectedAppointment(null);
      fetchAppointments();
      
      setTimeout(() => setSuccessMessage(''), 3000);
    } catch (err) {
      console.error('[DOCTOR DASHBOARD] Error al guardar observaciones:', err);
      alert('Error al guardar las observaciones: ' + (err.response?.data?.detail || err.message));
    }
  };

  const openManageModal = (appointment) => {
    console.log('[DOCTOR DASHBOARD] Abriendo modal para cita:', appointment);
    setSelectedAppointment(appointment);
    setStatusUpdate(appointment.status);
    setObservations(appointment.observations || '');
  };

  const closeModal = () => {
    setSelectedAppointment(null);
    setStatusUpdate('');
    setObservations('');
  };

  const handleLogout = () => {
    console.log('[DOCTOR DASHBOARD] Cerrando sesión');
    logout();
    navigate('/login');
  };

  if (loading) {
    return (
      <div style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #fbbf24 100%)'
      }}>
        <div style={{ color: 'white', fontSize: '1.25rem' }}>Cargando citas...</div>
      </div>
    );
  }

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #fbbf24 100%)',
      padding: '2rem 1rem'
    }}>
      <div style={{ maxWidth: '1280px', margin: '0 auto' }}>
        <div style={{
          background: 'white',
          borderRadius: '0.5rem',
          boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1)',
          padding: '2rem'
        }}>
          {/* Header con título y botón de logout */}
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginBottom: '1rem'
          }}>
            <div>
              <h1 style={{
                fontSize: '1.875rem',
                fontWeight: 'bold',
                color: '#1e40af',
                marginBottom: '0.5rem'
              }}>Panel del Doctor</h1>
              <p style={{ color: '#6b7280', margin: 0 }}>
                Gestiona tus citas médicas • {user?.email}
              </p>
            </div>
            <button
              onClick={handleLogout}
              style={{
                background: '#ef4444',
                color: 'white',
                padding: '0.625rem 1.25rem',
                borderRadius: '0.375rem',
                border: 'none',
                cursor: 'pointer',
                fontWeight: '500',
                fontSize: '0.875rem',
                transition: 'background 0.2s'
              }}
              onMouseOver={(e) => e.target.style.background = '#dc2626'}
              onMouseOut={(e) => e.target.style.background = '#ef4444'}
            >
              Cerrar Sesión
            </button>
          </div>
          <div style={{ marginBottom: '1.5rem' }}></div>

          {successMessage && (
            <div style={{
              background: '#d1fae5',
              border: '1px solid #10b981',
              color: '#047857',
              padding: '0.75rem 1rem',
              borderRadius: '0.25rem',
              marginBottom: '1rem'
            }}>
              {successMessage}
            </div>
          )}

          {error && (
            <div style={{
              background: '#fee2e2',
              border: '1px solid #ef4444',
              color: '#dc2626',
              padding: '0.75rem 1rem',
              borderRadius: '0.25rem',
              marginBottom: '1rem'
            }}>
              {error}
            </div>
          )}

          {appointments.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '3rem 0' }}>
              <p style={{ color: '#6b7280', fontSize: '1.125rem' }}>No tienes citas asignadas</p>
            </div>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', background: 'white', borderCollapse: 'collapse' }}>
                <thead>
                  <tr style={{ background: '#1e40af', color: 'white' }}>
                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left' }}>ID</th>
                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left' }}>Paciente ID</th>
                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left' }}>Fecha/Hora</th>
                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left' }}>Estado</th>
                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left' }}>Tipo</th>
                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left' }}>Notas</th>
                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left' }}>Observaciones</th>
                    <th style={{ padding: '0.75rem 1rem', textAlign: 'left' }}>Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  {appointments.map((appointment, index) => (
                    <tr
                      key={appointment.id}
                      style={{ background: index % 2 === 0 ? '#f9fafb' : 'white' }}
                    >
                      <td style={{ padding: '0.75rem 1rem', borderBottom: '1px solid #e5e7eb' }}>{appointment.id}</td>
                      <td style={{ padding: '0.75rem 1rem', borderBottom: '1px solid #e5e7eb' }}>{appointment.patient_id}</td>
                      <td style={{ padding: '0.75rem 1rem', borderBottom: '1px solid #e5e7eb' }}>
                        {new Date(appointment.start_time).toLocaleString('es-ES', {
                          year: 'numeric',
                          month: '2-digit',
                          day: '2-digit',
                          hour: '2-digit',
                          minute: '2-digit'
                        })}
                      </td>
                      <td style={{ padding: '0.75rem 1rem', borderBottom: '1px solid #e5e7eb' }}>
                        <span style={{
                          background: statusColors[appointment.status],
                          color: 'white',
                          padding: '0.25rem 0.5rem',
                          borderRadius: '0.25rem',
                          fontSize: '0.875rem'
                        }}>
                          {statusLabels[appointment.status]}
                        </span>
                      </td>
                      <td style={{ padding: '0.75rem 1rem', borderBottom: '1px solid #e5e7eb' }}>{appointment.booking_type}</td>
                      <td style={{ padding: '0.75rem 1rem', borderBottom: '1px solid #e5e7eb' }}>
                        {appointment.notes ? (
                          <span style={{ fontSize: '0.875rem', color: '#4b5563' }}>{appointment.notes}</span>
                        ) : (
                          <span style={{ color: '#9ca3af', fontSize: '0.875rem', fontStyle: 'italic' }}>Sin notas</span>
                        )}
                      </td>
                      <td style={{ padding: '0.75rem 1rem', borderBottom: '1px solid #e5e7eb' }}>
                        {appointment.observations ? (
                          <span style={{ fontSize: '0.875rem', color: '#4b5563' }}>{appointment.observations}</span>
                        ) : (
                          <span style={{ color: '#9ca3af', fontSize: '0.875rem', fontStyle: 'italic' }}>Sin observaciones</span>
                        )}
                      </td>
                      <td style={{ padding: '0.75rem 1rem', borderBottom: '1px solid #e5e7eb' }}>
                        <button
                          onClick={() => openManageModal(appointment)}
                          style={{
                            background: '#2563eb',
                            color: 'white',
                            padding: '0.5rem 1rem',
                            borderRadius: '0.25rem',
                            border: 'none',
                            cursor: 'pointer',
                            transition: 'background 0.2s'
                          }}
                          onMouseOver={(e) => e.target.style.background = '#1d4ed8'}
                          onMouseOut={(e) => e.target.style.background = '#2563eb'}
                        >
                          Gestionar
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Modal para gestionar cita */}
      {selectedAppointment && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0, 0, 0, 0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000,
          padding: '1rem'
        }}>
          <div style={{
            background: 'white',
            borderRadius: '0.5rem',
            boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1)',
            maxWidth: '42rem',
            width: '100%',
            maxHeight: '90vh',
            overflowY: 'auto',
            padding: '1.5rem'
          }}>
            <h2 style={{
              fontSize: '1.5rem',
              fontWeight: 'bold',
              color: '#1e40af',
              marginBottom: '1rem'
            }}>
              Gestionar Cita #{selectedAppointment.id}
            </h2>

            {/* Información de la cita */}
            <div style={{
              background: '#f9fafb',
              padding: '1rem',
              borderRadius: '0.25rem',
              marginBottom: '1.5rem'
            }}>
              <h3 style={{ fontWeight: '600', color: '#374151', marginBottom: '0.5rem' }}>
                Información de la Cita
              </h3>
              <p style={{ marginBottom: '0.25rem' }}>
                <strong>Paciente ID:</strong> {selectedAppointment.patient_id}
              </p>
              <p style={{ marginBottom: '0.25rem' }}>
                <strong>Fecha:</strong> {new Date(selectedAppointment.start_time).toLocaleString('es-ES')}
              </p>
              <p style={{ marginBottom: '0.25rem' }}>
                <strong>Tipo:</strong> {selectedAppointment.booking_type}
              </p>
              <p style={{ marginBottom: '0.25rem' }}>
                <strong>Notas del Paciente:</strong> {selectedAppointment.notes || 'Sin notas'}
              </p>
            </div>

            {/* Actualizar Estado */}
            <div style={{ marginBottom: '1.5rem' }}>
              <h3 style={{ fontWeight: '600', color: '#374151', marginBottom: '0.5rem' }}>
                Actualizar Estado
              </h3>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <select
                  value={statusUpdate}
                  onChange={(e) => setStatusUpdate(e.target.value)}
                  style={{
                    flex: 1,
                    padding: '0.5rem 1rem',
                    border: '1px solid #d1d5db',
                    borderRadius: '0.25rem',
                    fontSize: '1rem'
                  }}
                >
                  <option value="PENDING">Pendiente</option>
                  <option value="CONFIRMED">Confirmada</option>
                  <option value="COMPLETED">Completada</option>
                  <option value="CANCELLED">Cancelada</option>
                </select>
                <button
                  onClick={() => handleUpdateStatus(selectedAppointment.id)}
                  style={{
                    background: '#2563eb',
                    color: 'white',
                    padding: '0.5rem 1.5rem',
                    borderRadius: '0.25rem',
                    border: 'none',
                    cursor: 'pointer',
                    fontWeight: '500'
                  }}
                  onMouseOver={(e) => e.target.style.background = '#1d4ed8'}
                  onMouseOut={(e) => e.target.style.background = '#2563eb'}
                >
                  Actualizar
                </button>
              </div>
            </div>

            {/* Agregar Observaciones */}
            <div style={{ marginBottom: '1.5rem' }}>
              <h3 style={{ fontWeight: '600', color: '#374151', marginBottom: '0.5rem' }}>
                Observaciones Médicas
              </h3>
              <textarea
                value={observations}
                onChange={(e) => setObservations(e.target.value)}
                placeholder="Escribe tus observaciones aquí..."
                style={{
                  width: '100%',
                  padding: '0.5rem 1rem',
                  border: '1px solid #d1d5db',
                  borderRadius: '0.25rem',
                  minHeight: '120px',
                  fontSize: '1rem',
                  fontFamily: 'inherit',
                  resize: 'vertical'
                }}
              />
              <button
                onClick={() => handleAddObservations(selectedAppointment.id)}
                style={{
                  marginTop: '0.5rem',
                  background: '#10b981',
                  color: 'white',
                  padding: '0.5rem 1.5rem',
                  borderRadius: '0.25rem',
                  border: 'none',
                  cursor: 'pointer',
                  fontWeight: '500'
                }}
                onMouseOver={(e) => e.target.style.background = '#059669'}
                onMouseOut={(e) => e.target.style.background = '#10b981'}
              >
                Guardar Observaciones
              </button>
            </div>

            {/* Botón Cerrar */}
            <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
              <button
                onClick={closeModal}
                style={{
                  background: '#6b7280',
                  color: 'white',
                  padding: '0.5rem 1.5rem',
                  borderRadius: '0.25rem',
                  border: 'none',
                  cursor: 'pointer',
                  fontWeight: '500'
                }}
                onMouseOver={(e) => e.target.style.background = '#4b5563'}
                onMouseOut={(e) => e.target.style.background = '#6b7280'}
              >
                Cerrar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DoctorDashboard;
