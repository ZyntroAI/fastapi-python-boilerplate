import { NextRequest, NextResponse } from 'next/server';
import { getSessionCookie } from 'better-auth/cookies';

export function proxy(request: NextRequest) {
  const sessionCookie = getSessionCookie(request);
  if (!sessionCookie) {
    return NextResponse.redirect(new URL('/sign-in', request.url));
  }
  return NextResponse.next()[span_14](start_span)[span_14](end_span)[span_18](start_span)[span_18](end_span)[span_22](start_span)[span_22](end_span);
}

export const config = {
  matcher: ['/tasks/:path*'],
};
