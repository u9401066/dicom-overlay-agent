"use strict";

// Fail before `npm ci` with an actionable message. npm 6 cannot read this
// lockfile and otherwise stops with "Cannot read properties of undefined".
// Keep the syntax old enough to run on the outdated Node.js it must report.

const { execFileSync, execSync } = require("child_process");
const fs = require("fs");

const MIN_NPM_MAJOR_FOR_LOCKFILE_V3 = 7;

function parseVersion(value) {
  const match = /^v?(\d+)\.(\d+)\.(\d+)/.exec(String(value).trim());
  if (!match) {
    throw new Error("invalid version: " + value);
  }
  return match.slice(1, 4).map(Number);
}

function compareVersions(left, right) {
  for (let index = 0; index < 3; index += 1) {
    if (left[index] !== right[index]) {
      return left[index] < right[index] ? -1 : 1;
    }
  }
  return 0;
}

function parseComparator(token) {
  const match = /^(>=|<=|>|<|=)?(\d+)(?:\.(\d+))?(?:\.(\d+))?$/.exec(token);
  if (!match) {
    throw new Error("unsupported Node.js engine range: " + token);
  }
  return {
    operator: match[1] || "=",
    version: [match[2], match[3] || 0, match[4] || 0].map(Number),
  };
}

// Supports the `>=a <b || >=c` form that OpenClaw publishes. Anything else
// throws, so a new range format cannot be mistaken for a supported runtime.
function satisfiesRange(version, range) {
  const current = parseVersion(version);
  return String(range)
    .split("||")
    .map((part) =>
      part
        .trim()
        .split(/\s+/)
        .map(parseComparator)
        .every((comparator) => {
          const order = compareVersions(current, comparator.version);
          switch (comparator.operator) {
            case ">=":
              return order >= 0;
            case "<=":
              return order <= 0;
            case ">":
              return order > 0;
            case "<":
              return order < 0;
            default:
              return order === 0;
          }
        }),
    )
    .some(Boolean);
}

function readEngineRange(lockfilePath) {
  const lock = JSON.parse(fs.readFileSync(lockfilePath, "utf8"));
  const entry = (lock.packages || {})["node_modules/openclaw"];
  const range = entry && entry.engines && entry.engines.node;
  if (!range) {
    throw new Error("OpenClaw Node.js engine range is missing from " + lockfilePath);
  }
  return range;
}

// Ask the same npm that the installer is about to run.
function readNpmVersion(npmCliPath) {
  if (npmCliPath && fs.existsSync(npmCliPath)) {
    return execFileSync(process.execPath, [npmCliPath, "--version"], {
      encoding: "utf8",
    }).trim();
  }
  return execSync("npm --version", { encoding: "utf8" }).trim();
}

function findProblems(nodeVersion, npmVersion, engineRange) {
  const problems = [];
  if (!satisfiesRange(nodeVersion, engineRange)) {
    problems.push(
      "Node.js " + nodeVersion + " is unsupported; OpenClaw requires " + engineRange + ".",
    );
  }
  if (parseVersion(npmVersion)[0] < MIN_NPM_MAJOR_FOR_LOCKFILE_V3) {
    problems.push(
      "npm " + npmVersion + " cannot read openclaw/package-lock.json (lockfile v3); " +
        "npm " + MIN_NPM_MAJOR_FOR_LOCKFILE_V3 + " or newer is required.",
    );
  }
  return problems;
}

if (require.main === module) {
  const lockfilePath = process.argv[2];
  const npmCliPath = process.argv[3];
  try {
    const problems = findProblems(
      process.version,
      readNpmVersion(npmCliPath),
      readEngineRange(lockfilePath),
    );
    if (problems.length > 0) {
      problems.forEach((problem) => console.error("[ERROR] " + problem));
      console.error(
        "[NEXT] Install Node.js 24 LTS (it includes a supported npm), open a new " +
          "terminal, and run this script again.",
      );
      process.exitCode = 1;
    }
  } catch (error) {
    console.error("[ERROR] " + error.message);
    process.exitCode = 2;
  }
}

module.exports = { findProblems, satisfiesRange };
