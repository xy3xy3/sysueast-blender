import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, reorder, simplify, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const WEB_DIR = path.resolve(__dirname, '..');
const RAW_DIR = path.resolve(WEB_DIR, '../build/web_raw');
const OUT_DIR = path.resolve(WEB_DIR, 'public/models');

fs.mkdirSync(OUT_DIR, { recursive: true });

await MeshoptEncoder.ready;
await MeshoptDecoder.ready;
await MeshoptSimplifier.ready;

const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({
    'meshopt.encoder': MeshoptEncoder,
    'meshopt.decoder': MeshoptDecoder,
  });

const JOBS = [
  {
    name: 'campus_core.glb',
    simplifyRatio: null, // keep full architectural crispness & exact float32 Z precision
  },
  {
    name: 'campus_outer.glb',
    simplifyRatio: 0.78,
    simplifyError: 0.002,
  },
  {
    name: 'props_prototypes.glb',
    simplifyRatio: null,
  },
];

function fmtMB(bytes) {
  return `${(bytes / 1e6).toFixed(2)} MB`;
}

let totalRaw = 0;
let totalOpt = 0;
let totalGz = 0;

for (const job of JOBS) {
  const inPath = path.join(RAW_DIR, job.name);
  const outPath = path.join(OUT_DIR, job.name);
  if (!fs.existsSync(inPath)) {
    console.warn(`[optimize] Skipping missing ${inPath}`);
    continue;
  }

  const rawSize = fs.statSync(inPath).size;
  totalRaw += rawSize;
  const t0 = performance.now();

  const doc = await io.read(inPath);
  const transforms = [
    dedup(),
    weld({ tolerance: 0.0005 }),
  ];

  if (job.simplifyRatio && job.simplifyRatio < 1.0) {
    transforms.push(
      simplify({
        simplifier: MeshoptSimplifier,
        ratio: job.simplifyRatio,
        error: job.simplifyError ?? 0.002,
        lockBorder: false,
      }),
    );
  }

  transforms.push(
    prune(),
    reorder({ encoder: MeshoptEncoder }),
  );

  await doc.transform(...transforms);

  // Compress vertex/index buffers with EXT_meshopt_compression WITHOUT lossy uniform
  // position quantization (which would round 15km terrain Y heights to ~0.9m steps).
  doc
    .createExtension(EXTMeshoptCompression)
    .setRequired(true)
    .setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });

  await io.write(outPath, doc);

  const optBuf = fs.readFileSync(outPath);
  const gzSize = zlib.gzipSync(optBuf, { level: 6 }).length;
  totalOpt += optBuf.length;
  totalGz += gzSize;

  console.log(
    `[optimize] ${job.name.padEnd(22)} ${fmtMB(rawSize)} -> ${fmtMB(optBuf.length)} (gzip ${fmtMB(gzSize)}) in ${((performance.now() - t0) / 1000).toFixed(1)}s`,
  );
}

for (const extra of ['instances.bin', 'instances.json', 'cameras.json']) {
  const p = path.join(OUT_DIR, extra);
  if (fs.existsSync(p)) {
    const buf = fs.readFileSync(p);
    const gz = zlib.gzipSync(buf, { level: 6 }).length;
    totalOpt += buf.length;
    totalGz += gz;
    console.log(`[optimize] ${extra.padEnd(22)} ${fmtMB(buf.length)} (gzip ${fmtMB(gz)})`);
  }
}

console.log(
  `\n[optimize] TOTAL: raw GLBs ${fmtMB(totalRaw)} -> web bundle ${fmtMB(totalOpt)} (over-the-wire gzip ~${fmtMB(totalGz)})`,
);
