import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  
  // Configuración del servidor de desarrollo
  server: {
    host: true, // Escucha en todas las interfaces (0.0.0.0) para Docker
    port: 3000,
    strictPort: true, // Falla si el puerto está ocupado
    
    // Proxy para redirigir peticiones al Gateway
    proxy: {
      '/api': {
        target: 'http://gateway:8080',
        changeOrigin: true,
      }
    }
  },
  
  // Optimización de build
  build: {
    outDir: 'dist',
    sourcemap: true,
    // Optimizar para producción
    rollupOptions: {
      output: {
        manualChunks: {
          'react-vendor': ['react', 'react-dom'],
          'axios-vendor': ['axios']
        }
      }
    }
  },
  
  // Variables de entorno
  define: {
    'import.meta.env.VITE_API_URL': JSON.stringify(
      process.env.VITE_API_URL || 'http://localhost:8080'
    )
  }
})