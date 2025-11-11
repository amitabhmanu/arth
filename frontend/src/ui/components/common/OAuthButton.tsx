import React from 'react';
import { Button } from './Button';

interface OAuthButtonProps {
  provider: 'google' | 'microsoft';
  onClick: () => void;
  disabled?: boolean;
}

export function OAuthButton({ provider, onClick, disabled }: OAuthButtonProps) {
  const providerNames = {
    google: 'Google',
    microsoft: 'Microsoft'
  };
  
  const providerColors = {
    google: 'bg-white border border-gray-300 text-gray-700 hover:bg-gray-50',
    microsoft: 'bg-white border border-gray-300 text-gray-700 hover:bg-gray-50'
  };
  
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className={`w-full flex items-center justify-center gap-2 px-4 py-2 rounded-lg font-medium transition-colors ${providerColors[provider]} ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
    >
      <span>Continue with {providerNames[provider]}</span>
    </button>
  );
}

