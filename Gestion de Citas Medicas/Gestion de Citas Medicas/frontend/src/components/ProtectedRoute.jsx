/**
 * ProtectedRoute Component
 * 
 * Componente de orden superior que protege rutas requiriendo autenticación.
 * Si el usuario no está autenticado, redirige a la página de login.
 */

import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

/**
 * Componente que envuelve rutas protegidas y verifica la autenticación.
 * 
 * @param {Object} props - Propiedades del componente
 * @param {React.ReactNode} props.children - Componente hijo a renderizar si está autenticado
 * @returns {React.ReactElement} Componente hijo o redirección a login
 */
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuth();

  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }

  return children;
};

export default ProtectedRoute;
