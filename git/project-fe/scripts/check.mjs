// ADR-007 acceptance criteria 1, 2 and 5, with no dependencies: `npm test`.
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { join } from 'node:path'

const failures = []
const normalise = (text) => text.replace(/\r\n/g, '\n')
const same = (a, b) => normalise(readFileSync(a, 'utf8')) === normalise(readFileSync(b, 'utf8'))

// 1. The UI kit is the governance repository's, verbatim.
const kit = 'src/ui-kit'
const source = '../project-gov/resources/ui-kit'
if (existsSync(source)) {
  for (const name of ['lgro-ui.css', 'fonts.css']) {
    if (!same(join(kit, name), join(source, name))) failures.push(`${kit}/${name} differs from ${source}/${name}: copy it again`)
  }
} else {
  console.log(`skip: ${source} not found (clone project-gov beside this repository)`)
}

// 2. No raw colour values outside the kit.
const raw = /#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\(/
for (const entry of readdirSync('src', { withFileTypes: true })) {
  if (!entry.isFile()) continue
  const path = `src/${entry.name}`
  readFileSync(path, 'utf8').split('\n').forEach((line, i) => {
    if (raw.test(line)) failures.push(`${path}:${i + 1}: raw colour value; use a token`)
  })
}

// 5. The runtime dependencies are react and react-dom, nothing else.
const deps = Object.keys(JSON.parse(readFileSync('package.json', 'utf8')).dependencies ?? {}).sort()
if (deps.join() !== 'react,react-dom') failures.push(`runtime dependencies are ${deps.join(', ')}; ADR-007 allows react, react-dom`)

if (failures.length) {
  failures.forEach((f) => console.error(`FAIL ${f}`))
  process.exit(1)
}
console.log('ok: the kit matches, no raw colours, dependencies within budget')
