import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './hooks/useAuth';
import LoginPage from './components/LoginPage';
import Dashboard from './components/Dashboard';
import ChatInterface from './components/ChatInterface';
import DocumentUpload from './components/DocumentUpload';
import QueryHistory from './components/QueryHistory';

function PrivateRoute({ children }) {
  const { user, loading } = useAuth();
  
  if (loading) return <div>Loading...</div>;
  return user ? children : <Navigate to="/login" />;
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/"
          element={
            <PrivateRoute>
              <Dashboard />
            </PrivateRoute>
          }
        >
          <Route index element={<ChatInterface />} />
          <Route path="upload" element={<DocumentUpload />} />
          <Route path="history" element={<QueryHistory />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
