/**
 * Safely converts any JavaScript value into a readable string representation.
 *
 * @param {unknown} value
 * @param {{ space?: number | string, maxDepth?: number }} [options]
 * @returns {string}
 */
export function stringify(value, options = {}) {
  const { space = 2, maxDepth = Infinity } = options;

  if (typeof value === "string") {
    return value;
  }

  if (value === undefined) {
    return "undefined";
  }

  if (typeof value === "function") {
    return value.name ? `[Function: ${value.name}]` : "[Function (anonymous)]";
  }

  if (typeof value === "symbol") {
    return value.toString();
  }

  const seen = new WeakSet();

  function normalize(current, depth) {
    if (current === null || typeof current !== "object") {
      if (typeof current === "bigint") {
        return `${current.toString()}n`;
      }
      if (typeof current === "function") {
        return current.name ? `[Function: ${current.name}]` : "[Function (anonymous)]";
      }
      if (typeof current === "symbol") {
        return current.toString();
      }
      return current;
    }

    if (depth >= maxDepth) {
      return "[MaxDepth]";
    }

    if (seen.has(current)) {
      return "[Circular]";
    }

    if (current instanceof Error) {
      return {
        name: current.name,
        message: current.message,
        stack: current.stack,
      };
    }

    if (current instanceof Date) {
      return Number.isNaN(current.getTime()) ? "Invalid Date" : current.toISOString();
    }

    if (current instanceof RegExp) {
      return current.toString();
    }

    if (current instanceof Map) {
      seen.add(current);
      const obj = {};
      for (const [k, v] of current.entries()) {
        obj[String(k)] = normalize(v, depth + 1);
      }
      seen.delete(current);
      return obj;
    }

    if (current instanceof Set) {
      seen.add(current);
      const arr = [];
      for (const item of current.values()) {
        arr.push(normalize(item, depth + 1));
      }
      seen.delete(current);
      return arr;
    }

    if (Array.isArray(current)) {
      seen.add(current);
      const arr = current.map((item) => normalize(item, depth + 1));
      seen.delete(current);
      return arr;
    }

    seen.add(current);
    const out = {};
    for (const [k, v] of Object.entries(current)) {
      out[k] = normalize(v, depth + 1);
    }
    seen.delete(current);
    return out;
  }

  const normalized = normalize(value, 0);

  if (typeof normalized === "string") {
    return normalized;
  }

  const serialized = JSON.stringify(normalized, null, space);
  return serialized === undefined ? String(normalized) : serialized;
}

export default stringify;
