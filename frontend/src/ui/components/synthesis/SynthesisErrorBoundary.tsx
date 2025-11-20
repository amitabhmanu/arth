import React, { Component, ErrorInfo, ReactNode } from 'react';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { Button } from '@/ui/components/common/Button';

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
  onClose?: () => void;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class SynthesisErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    // Log error to error tracking service in production
    console.error('SynthesisErrorBoundary caught an error:', error, errorInfo);
  }

  private handleReset = () => {
    this.setState({ hasError: false, error: null });
  };

  public render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      return (
        <div className="p-8 text-center">
          <ErrorMessage 
            message={this.state.error?.message || 'Something went wrong with the synthesis crisis.'}
          />
          <div className="mt-4 flex gap-2 justify-center">
            <Button onClick={this.handleReset}>
              Try Again
            </Button>
            {this.props.onClose && (
              <Button variant="secondary" onClick={this.props.onClose}>
                Close
              </Button>
            )}
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

