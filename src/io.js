/**
 * io.js — 只在 Node 侧用的读写（浏览器不需要，界面直接读内联的 PARAMETERS）。
 * 这样 scenario.js 保持纯函数，能被原样内联进单文件 HTML，不用维护两份逻辑。
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { buildScenario, sensitivityWith, TORNADO } from './scenario.js';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const PARAM_FILE = path.join(ROOT, 'parameters.json');

export function loadParameters(file = PARAM_FILE, optsIn = {}) {
  return buildScenario(JSON.parse(fs.readFileSync(file, 'utf8')), optsIn);
}

export function loadRaw(file = PARAM_FILE) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

export function sensitivity(optsIn = {}, ids = TORNADO) {
  return sensitivityWith(loadRaw(), optsIn, ids);
}
