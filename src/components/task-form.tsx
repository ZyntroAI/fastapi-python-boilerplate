'use client';

import { useActionState } from 'react';
import { createTask, type FormState } from '@/app/tasks/actions';

const initialState: FormState = {};

export function TaskForm() {
  const [state, formAction, pending] = useActionState(createTask, initialState);

  return (
    <form action={formAction} className="mb-6 space-y-2">
      <div className="flex gap-2">
        <input
          name="title"
          type="text"
          placeholder="เพิ่มงานใหม่..."
          className="min-h-11 flex-1 rounded-md border px-3"
        />
        <button
          type="submit"
          disabled={pending}
          className="min-h-11 rounded-md bg-black px-5 text-white disabled:opacity-50"
        >
          {pending ? 'บันทึก...' : 'เพิ่มงาน'}
        </button>
      </div>
      {state.error && <p className="text-sm text-red-600">{state.error}</p>}
    </form>
  );
}
