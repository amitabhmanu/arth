import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { WisdomProvider } from '@/ui/components/common/WisdomProvider';
import { LoginScreen } from '@/ui/screens/LoginScreen';
import { RegisterScreen } from '@/ui/screens/RegisterScreen';
import { MainMenuScreen } from '@/ui/screens/MainMenuScreen';
import { GameScreen } from '@/ui/screens/GameScreen';
import { SettingsScreen } from '@/ui/screens/SettingsScreen';
import { OAuthCallbackScreen } from '@/ui/screens/OAuthCallbackScreen';
import { MentorSelectionScreen } from '@/ui/screens/MentorSelectionScreen';
import { RelationshipScreen } from '@/ui/screens/RelationshipScreen';
import { ProfileScreen } from '@/ui/screens/ProfileScreen';
import { RegionSelectionScreen } from '@/ui/screens/RegionSelectionScreen';
import { TimeManagementScreen } from '@/ui/screens/TimeManagementScreen';
import { WorldStateScreen } from '@/ui/screens/WorldStateScreen';
import { ProtectedRoute } from '@/ui/components/common/ProtectedRoute';
import { ToastContainer } from '@/ui/components/common/ToastContainer';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { useToastStore } from '@/store/toastStore';
import { AudioManager } from '@/ui/components/audio/AudioManager';

// Lazy load heavy Phase 4 screens
const JournalScreen = lazy(() => import('@/ui/screens/JournalScreen').then(module => ({ default: module.JournalScreen })));
const InsightsScreen = lazy(() => import('@/ui/screens/InsightsScreen').then(module => ({ default: module.InsightsScreen })));
const InvestigationsScreen = lazy(() => import('@/ui/screens/InvestigationsScreen').then(module => ({ default: module.InvestigationsScreen })));

// Phase 5 screens
import { CreationsScreen } from '@/ui/screens/CreationsScreen';
import { CreationDetailScreen } from '@/ui/screens/CreationDetailScreen';
import { LegacyScreen } from '@/ui/screens/LegacyScreen';
import { LensScreen } from '@/ui/screens/LensScreen';
import { NPCScreen } from '@/ui/screens/NPCScreen';
import { QuestlinesScreen } from '@/ui/screens/QuestlinesScreen';
import { ViewpointsScreen } from '@/ui/screens/ViewpointsScreen';
import { AchievementsScreen } from '@/ui/screens/AchievementsScreen';
import { MemoriesScreen } from '@/ui/screens/MemoriesScreen';
import { ReplayabilityScreen } from '@/ui/screens/ReplayabilityScreen';

function App() {
  const { toasts, dismissToast } = useToastStore();

  return (
    <WisdomProvider>
      <BrowserRouter>
        <AudioManager />
        <ToastContainer toasts={toasts} onDismiss={dismissToast} />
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
        <Route
          path="/regions/:sessionId"
          element={
            <ProtectedRoute>
              <RegionSelectionScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/time/:sessionId"
          element={
            <ProtectedRoute>
              <TimeManagementScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/world-state/:sessionId"
          element={
            <ProtectedRoute>
              <WorldStateScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/journal/:sessionId"
          element={
            <ProtectedRoute>
              <Suspense fallback={<div className="flex items-center justify-center min-h-screen"><LoadingSpinner /></div>}>
                <JournalScreen />
              </Suspense>
            </ProtectedRoute>
          }
        />
        <Route
          path="/insights/:sessionId"
          element={
            <ProtectedRoute>
              <Suspense fallback={<div className="flex items-center justify-center min-h-screen"><LoadingSpinner /></div>}>
                <InsightsScreen />
              </Suspense>
            </ProtectedRoute>
          }
        />
        <Route
          path="/investigations/:sessionId"
          element={
            <ProtectedRoute>
              <Suspense fallback={<div className="flex items-center justify-center min-h-screen"><LoadingSpinner /></div>}>
                <InvestigationsScreen />
              </Suspense>
            </ProtectedRoute>
          }
        />
        <Route
          path="/creations/:sessionId"
          element={
            <ProtectedRoute>
              <CreationsScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/creations/:sessionId/:creationId"
          element={
            <ProtectedRoute>
              <CreationDetailScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/legacy/:sessionId"
          element={
            <ProtectedRoute>
              <LegacyScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/lens/:sessionId"
          element={
            <ProtectedRoute>
              <LensScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/npcs/:sessionId"
          element={
            <ProtectedRoute>
              <NPCScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/questlines/:sessionId"
          element={
            <ProtectedRoute>
              <QuestlinesScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/viewpoints/:sessionId"
          element={
            <ProtectedRoute>
              <ViewpointsScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/achievements/:sessionId"
          element={
            <ProtectedRoute>
              <AchievementsScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/memories/:sessionId"
          element={
            <ProtectedRoute>
              <MemoriesScreen />
            </ProtectedRoute>
          }
        />
        <Route
          path="/replayability"
          element={
            <ProtectedRoute>
              <ReplayabilityScreen />
            </ProtectedRoute>
          }
        />
        <Route path="/" element={<Navigate to="/login" replace />} />
      </Routes>
      </BrowserRouter>
    </WisdomProvider>
  );
}

export default App;
