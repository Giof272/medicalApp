/**
 * App Component - Router Principal
 * 
 * Componente raíz que configura el enrutamiento de la aplicación
 * y envuelve todo en el contexto de autenticación.
 */

import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import Login from './pages/Login';
import Register from './pages/Register';
import AppointmentsList from './pages/AppointmentsList';
import Appointments from './pages/Appointments';
import DoctorDashboard from './pages/DoctorDashboard';
import ProtectedRoute from './components/ProtectedRoute';
import './App.css';

/**
 * Componente de redirección condicional para la ruta raíz.
 * Redirige según el rol del usuario: doctores a /doctor, pacientes a /appointments.
 */
function RootRedirect() {
  const { isAuthenticated, user } = useAuth();
  
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  
  if (user?.role === 'DOCTOR') {
    return <Navigate to="/doctor" replace />;
  }
  
  return <Navigate to="/appointments" replace />;
}

/**
 * Componente principal de la aplicación.
 * Configura todas las rutas y maneja la navegación.
 */
function App() {

  return (
    <Router>
      <Routes>
        {/* Ruta raíz - Redirige según estado de autenticación */}
        <Route path="/" element={<RootRedirect />} />
        
        {/* Rutas públicas */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        
        {/* Rutas protegidas */}
        <Route 
          path="/appointments" 
          element={
            <ProtectedRoute>
              <AppointmentsList />
            </ProtectedRoute>
          } 
        />
        <Route 
          path="/appointments/new" 
          element={
            <ProtectedRoute>
              <Appointments />
            </ProtectedRoute>
          } 
        />
        
        {/* Ruta para doctores */}
        <Route 
          path="/doctor" 
          element={
            <ProtectedRoute>
              <DoctorDashboard />
            </ProtectedRoute>
          } 
        />
        
        {/* Ruta 404 - Redirige a raíz */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  );
}

export default App;