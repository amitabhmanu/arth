import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/store/authStore';
import { Button } from '@/ui/components/common/Button';
import { Input } from '@/ui/components/common/Input';

export function SettingsScreen() {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();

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

