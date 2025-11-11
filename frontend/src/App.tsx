import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { LoginScreen } from '@/ui/screens/LoginScreen';
import { RegisterScreen } from '@/ui/screens/RegisterScreen';
import { MainMenuScreen } from '@/ui/screens/MainMenuScreen';
import { GameScreen } from '@/ui/screens/GameScreen';
import { SettingsScreen } from '@/ui/screens/SettingsScreen';
import { OAuthCallbackScreen } from '@/ui/screens/OAuthCallbackScreen';
import { MentorSelectionScreen } from '@/ui/screens/MentorSelectionScreen';
import { RelationshipScreen } from '@/ui/screens/RelationshipScreen';
import { ProfileScreen } from '@/ui/screens/ProfileScreen';
import { ProtectedRoute } from '@/ui/components/common/ProtectedRoute';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginScreen />} />
        <Route path="/register" element={<RegisterScreen />} />
        <Route path="/auth/callback" element={<OAuthCallbackScreen />} />
        <Route
          path="/menu"
          element={
            <ProtectedRoute>
              <MainMenuScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/game/:sessionId"
          element={
            <ProtectedRoute>
              <GameScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/settings"
          element={
            <ProtectedRoute>
              <SettingsScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/mentors/:sessionId"
          element={
            <ProtectedRoute>
              <MentorSelectionScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/relationships/:sessionId"
          element={
            <ProtectedRoute>
              <RelationshipScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile/:sessionId"
          element={
            <ProtectedRoute>
              <ProfileScreen />
            </ProtectedRoute>
          }
        />
        <Route path="/" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
