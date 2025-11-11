import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuthStore } from '@/store/authStore';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';

export function OAuthCallbackScreen() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { handleOAuthCallback } = useAuthStore();
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  
  useEffect(() => {
    const token = searchParams.get('token');
    
    if (token) {
      handleOAuthCallback(token)
        .then(() => {
          navigate('/menu');
        })
        .catch(() => {
          setError('Failed to process authentication token');
          setIsLoading(false);
          setTimeout(() => navigate('/login'), 3000);
        });
    } else {
      setError('No authentication token received');
      setIsLoading(false);
      setTimeout(() => navigate('/login'), 3000);
    }
  }, [searchParams, navigate, handleOAuthCallback]);
  
  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <LoadingSpinner />
          <p className="mt-4 text-gray-600">Completing authentication...</p>
        </div>
      </div>
    );
  }
  
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="max-w-md w-full bg-white rounded-lg shadow-md p-8">
        {error && <ErrorMessage message={error} />}
        <p className="text-center text-gray-600 mt-4">
          Redirecting to login...
        </p>
      </div>
    </div>
  );
}

