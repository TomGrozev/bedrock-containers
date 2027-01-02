// Patches upstream's vulnerable npm packages. Run from /app. Keep this file
// identical in apps/sprout-track and apps/sprout-track-fork.
//
//   node patch-deps.js                 upgrade (before `next build`)
//   node patch-deps.js --prune         upgrade and drop test/lint tooling (runtime tree)
//   node patch-deps.js --check-bundle  check the versions compiled into .next
//
// Upstream's Next build copies most of these packages into .next/server, so
// upgrading node_modules alone only silences the scanner: .next must be rebuilt.
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

// Registry cut-off for the transitive upgrades, so a rebuild resolves the same
// versions. Move it forward together with the floors below.
const BEFORE = '2027-01-02';

// Direct dependencies, installed at exactly these versions.
const DIRECT = {
  next: '16.4.6',
  nodemailer: '9.1.1',
  sharp: '0.35.5',
};

// Lowest acceptable version per major line. Transitive ones are upgraded within
// their parents' ranges.
const TRANSITIVE = {
  axios: ['1.22.0'],
  'brace-expansion': ['1.1.20', '2.1.6', '5.0.11'],
  'cross-spawn': ['7.1.1'],
  dompurify: ['3.5.0'],
  'es-toolkit': ['1.53.1'],
  'fast-uri': ['3.1.7'],
  'form-data': ['4.0.6'],
  'source-map-js': ['1.2.2'],
  tmp: ['0.2.6'],
};

// Test and lint tooling that nothing runs at startup. tsx stays: seeding uses it.
const PRUNE = ['vitest', 'eslint', 'eslint-config-next'];
const PRUNE_IF_PRESENT = ['jsdom', '@testing-library/dom', '@testing-library/react'];
const MUST_BE_GONE = ['vite', 'vitest', 'flatted'];

const FLOORS = {
  ...TRANSITIVE,
  ...Object.fromEntries(Object.entries(DIRECT).map(([name, v]) => [name, [v]])),
};

const readJson = (file) => JSON.parse(fs.readFileSync(file, 'utf8'));

function fail(message) {
  console.error(`patch-deps: ${message}`);
  process.exit(1);
}

function meetsFloor(name, version) {
  const parts = (v) => v.split(/[.+-]/, 3).map(Number);
  const have = parts(version);
  const floor = FLOORS[name].map(parts).find((f) => f[0] === have[0]);
  if (!floor) return have[0] > Math.max(...FLOORS[name].map((v) => parts(v)[0]));
  for (let i = 0; i < 3; i++) if (have[i] !== floor[i]) return have[i] > floor[i];
  return true;
}

// Every copy of `name` that is actually installed, nested ones included.
function installed(name) {
  return Object.keys(readJson('package-lock.json').packages)
    .filter((key) => key.endsWith(`node_modules/${name}`) && fs.existsSync(`${key}/package.json`))
    .map((key) => ({ key, version: readJson(`${key}/package.json`).version }));
}

const npm = (...args) =>
  execFileSync('npm', [...args, '--no-audit', '--no-fund', '--loglevel=error', `--before=${BEFORE}`], { stdio: 'inherit' });

function patch(prune) {
  // A package upstream no longer ships means this list is stale: look again
  // rather than pass without doing anything.
  for (const name of Object.keys(FLOORS)) {
    if (installed(name).length === 0) fail(`${name} is not installed; update patch-deps.js`);
  }

  npm('install', ...Object.entries(DIRECT).map(([name, v]) => `${name}@${v}`));
  npm('update', ...Object.keys(TRANSITIVE));

  if (prune) {
    const dev = readJson('package.json').devDependencies;
    for (const name of PRUNE) if (!dev[name]) fail(`${name} is not a dev dependency; update patch-deps.js`);
    npm('uninstall', ...PRUNE, ...PRUNE_IF_PRESENT.filter((name) => dev[name]));
    for (const name of MUST_BE_GONE) {
      if (installed(name).length > 0) fail(`${name} is still installed`);
    }
  }

  for (const name of Object.keys(FLOORS)) {
    for (const { key, version } of installed(name)) {
      if (!meetsFloor(name, version)) fail(`${key} is ${version}, below ${FLOORS[name].join(' / ')}`);
    }
  }
}

// axios and nodemailer carry their version into the bundle, so the sourcemaps
// show what was compiled in. Finding neither means the check has gone blind.
function checkBundle() {
  // axios resolves to its ESM sources or its CommonJS build, depending on the
  // Next version.
  const probes = {
    axios: [/node_modules\/axios\/(lib\/env\/data\.js|dist\/node\/axios\.cjs)$/, /VERSION\s*=\s*["']([\d.]+)["']/],
    nodemailer: [/node_modules\/nodemailer\/package\.json$/, /"version"\s*:\s*"([\d.]+)"/],
  };
  const found = Object.fromEntries(Object.keys(probes).map((name) => [name, new Set()]));

  const visit = (map) => {
    for (const section of map.sections ?? []) visit(section.map);
    map.sources?.forEach((source, i) => {
      for (const [name, [file, pattern]] of Object.entries(probes)) {
        if (file.test(source)) found[name].add(map.sourcesContent?.[i]?.match(pattern)?.[1]);
      }
    });
  };
  for (const file of fs.readdirSync('.next/server', { recursive: true })) {
    if (file.endsWith('.js.map')) visit(readJson(path.join('.next/server', file)));
  }

  for (const [name, versions] of Object.entries(found)) {
    if (versions.size === 0) fail(`no bundled ${name} found in .next/server; fix the check`);
    for (const version of versions) {
      if (!version || !meetsFloor(name, version)) fail(`.next/server bundles ${name} ${version}`);
    }
    console.log(`patch-deps: .next/server bundles ${name} ${[...versions].join(', ')}`);
  }
}

if (process.argv.includes('--check-bundle')) checkBundle();
else patch(process.argv.includes('--prune'));
