// Genera versions .zst, .br i .gz de cada fitxer de text del build.
// Caddy les serveix directament (file_server precompressed): zero CPU per petició.
import { readdir, readFile, writeFile } from 'node:fs/promises';
import { extname, join } from 'node:path';
import zlib from 'node:zlib';

const root = process.argv[2] ?? 'dist';
const extensions = new Set(['.html', '.css', '.js', '.mjs', '.svg', '.xml', '.json', '.txt', '.webmanifest']);
const minBytes = 512;

async function* walk(dir) {
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) yield* walk(path);
    else yield path;
  }
}

let files = 0;
let rawBytes = 0;
let brBytes = 0;

for await (const file of walk(root)) {
  if (!extensions.has(extname(file))) continue;
  const data = await readFile(file);
  if (data.length < minBytes) continue;

  const br = zlib.brotliCompressSync(data, {
    params: {
      [zlib.constants.BROTLI_PARAM_QUALITY]: zlib.constants.BROTLI_MAX_QUALITY,
      [zlib.constants.BROTLI_PARAM_SIZE_HINT]: data.length,
    },
  });
  await writeFile(`${file}.br`, br);
  await writeFile(`${file}.gz`, zlib.gzipSync(data, { level: 9 }));
  if (typeof zlib.zstdCompressSync === 'function') {
    await writeFile(
      `${file}.zst`,
      zlib.zstdCompressSync(data, { params: { [zlib.constants.ZSTD_c_compressionLevel]: 19 } }),
    );
  }

  files += 1;
  rawBytes += data.length;
  brBytes += br.length;
}

console.log(`precompress: ${files} fitxers, ${(rawBytes / 1024).toFixed(1)} KB -> ${(brBytes / 1024).toFixed(1)} KB en brotli`);
