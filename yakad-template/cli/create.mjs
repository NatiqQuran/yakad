#!/usr/bin/env node

import { cpSync, existsSync, mkdirSync, readdirSync, statSync } from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "yrt")
const SKIP = new Set([".git", "node_modules", "dist"])

function copyDir(from, to) {
    mkdirSync(to, { recursive: true })
    cpSync(from, to, { recursive: true })
}

const name = process.argv[2]
if (!name) {
    console.error("Usage: node ./cli/create.mjs <directory>")
    process.exit(1)
}

const target = path.resolve(process.cwd(), name)
if (existsSync(target) && readdirSync(target).length > 0) {
    console.error(`Target directory is not empty: ${target}`)
    process.exit(1)
}

mkdirSync(target, { recursive: true })
for (const entry of readdirSync(ROOT)) {
    if (SKIP.has(entry)) continue
    const from = path.join(ROOT, entry)
    const to = path.join(target, entry)
    if (statSync(from).isDirectory()) copyDir(from, to)
    else cpSync(from, to)
}

console.log(`Created Yakad React Template in ${target}`)
console.log(`Next: cd ${name} && npm install && npm run dev`)
