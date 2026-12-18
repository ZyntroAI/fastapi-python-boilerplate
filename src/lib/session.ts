import { cache } from 'react';
import { headers } from 'next/headers';
import { redirect } from 'next/navigation';
import { auth } from '@/lib[span_59](start_span)[span_59](end_span)/auth';

export const getSession = cache(async () => {
  return auth.api.getSession({
    headers: await headers(),
  });
});

export async function requireUser() {
  const session = await getSession();
  if (!session) {
    redirect('/sign-in');
  }
  return session.user;
}
