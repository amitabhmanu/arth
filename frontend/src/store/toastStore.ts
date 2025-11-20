import { create } from 'zustand';
import type { Toast, ToastType } from '@/ui/components/common/Toast';

interface ToastStore {
  toasts: Toast[];
  showToast: (message: string, type: ToastType, duration?: number) => void;
  dismissToast: (id: string) => void;
  clearAll: () => void;
}

let toastIdCounter = 0;

export const useToastStore = create<ToastStore>((set) => ({
  toasts: [],
  
  showToast: (message: string, type: ToastType, duration: number = 5000) => {
    const id = `toast-${++toastIdCounter}`;
    const toast: Toast = { id, message, type, duration };
    
    set((state) => ({
      toasts: [...state.toasts, toast]
    }));
  },
  
  dismissToast: (id: string) => {
    set((state) => ({
      toasts: state.toasts.filter(t => t.id !== id)
    }));
  },
  
  clearAll: () => {
    set({ toasts: [] });
  }
}));
