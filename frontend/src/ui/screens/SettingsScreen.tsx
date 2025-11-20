import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/store/authStore';
import { useTipsStore } from '@/store/tipsStore';
import { useAudioStore } from '@/store/audioStore';
import { Button } from '@/ui/components/common/Button';
import { Input } from '@/ui/components/common/Input';
import { Volume2, VolumeX } from 'lucide-react';

export function SettingsScreen() {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const { showTips, toggleShowTips, resetAllTips } = useTipsStore();
  const { enabled, volume, setEnabled, setVolume } = useAudioStore();

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <Button variant="text" onClick={() => navigate('/menu')}>
          ← Back
        </Button>
      </header>

      <main className="max-w-2xl mx-auto px-6 py-8">
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Account</h2>
          <div className="space-y-4">
            <Input label="Username" value={user?.username || ''} disabled />
            <Input label="Email" type="email" value={user?.email || ''} disabled />
            <Button variant="secondary">Change Password</Button>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Display</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Theme
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-md">
                <option>Light</option>
                <option>Dark</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Text Size
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-md">
                <option>Small</option>
                <option>Medium</option>
                <option>Large</option>
              </select>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Guidance</h2>
          <div className="space-y-4">
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={showTips}
                onChange={toggleShowTips}
                className="mr-2 w-4 h-4 text-gray-700 border-gray-300 rounded focus:ring-gray-500"
              />
              <span className="text-sm text-gray-700">Show Guidance Tips</span>
            </label>
            <p className="text-xs text-gray-500">
              Enable contextual tips and reflections to guide your philosophical journey
            </p>
            <Button
              variant="secondary"
              onClick={resetAllTips}
              className="mt-2"
            >
              Reset All Tips
            </Button>
            <p className="text-xs text-gray-500">
              Re-enable all dismissed tips so they can appear again
            </p>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Audio</h2>
          <div className="space-y-4">
            <label className="flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={enabled}
                onChange={(e) => setEnabled(e.target.checked)}
                className="mr-3 w-4 h-4 text-gray-700 border-gray-300 rounded focus:ring-gray-500"
              />
              <span className="text-sm text-gray-700 flex items-center">
                {enabled ? (
                  <Volume2 className="w-4 h-4 mr-2 text-gray-600" />
                ) : (
                  <VolumeX className="w-4 h-4 mr-2 text-gray-400" />
                )}
                Enable Music
              </span>
            </label>
            {enabled && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Volume: {Math.round(volume * 100)}%
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.01"
                  value={volume}
                  onChange={(e) => setVolume(parseFloat(e.target.value))}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-gray-700"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>0%</span>
                  <span>50%</span>
                  <span>100%</span>
                </div>
              </div>
            )}
            <p className="text-xs text-gray-500 mt-2">
              Music adapts to your current region and context, creating an immersive philosophical journey.
            </p>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Privacy</h2>
          <div className="space-y-2">
            <label className="flex items-center">
              <input type="checkbox" className="mr-2" />
              <span className="text-sm text-gray-700">Share analytics</span>
            </label>
          </div>
        </div>

        <div className="flex justify-end">
          <Button variant="primary" onClick={() => navigate('/menu')}>
            Save
          </Button>
        </div>

        <div className="mt-8 pt-6 border-t border-gray-200">
          <Button variant="text" onClick={logout} className="text-red-600 hover:text-red-800">
            Logout
          </Button>
        </div>
      </main>
    </div>
  );
}

