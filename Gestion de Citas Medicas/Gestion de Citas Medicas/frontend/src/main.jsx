/**
 * Main Entry Point
 * 
 * Punto de entrada de la aplicación React.
 * Configura el contexto de autenticación global.
 */

import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';
import { AuthProvider } from './context/AuthContext';

// Renderizar la aplicación envuelta en el proveedor de autenticación
ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <AuthProvider>
      <App />
    </AuthProvider>
  </React.StrictMode>,
);