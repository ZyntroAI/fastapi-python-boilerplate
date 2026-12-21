const fs = require("fs");

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const cmd = String(input?.tool_input?.command |

| "");

const blockedPatterns = [
  /rm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\s+(\/|~|\.)/,
  /git\s+push\s+.*(--force|-f)\b/,
  /curl\s+.*\|\s*(sh|bash)/,
];

if (blockedPatterns.some((re) => re.test(cmd))) {
  console.error(`Blocked dangerous command by PreToolUse hook: ${cmd}`);
  process.exit(2);
}

process.exit(0);
