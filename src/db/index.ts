import { drizzle } from 'drizzle-orm/libsql';
import * as schema from './schema';

export const db = drizzle({
  connection: {
    url: process.env.DB_FILE_NAME!,
 [span_67](start_span)[span_67](end_span) },
  schema,
});
