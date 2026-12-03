// The World in One Day — make.fun news-image-20261203 entry (Node 22, stdlib only).
// The entry image sits beside this file as entry.png; the program copies it to
// /output/entry.png (MAKEFUN_OUTPUT_DIR stands in for /output outside the grader)
// and reports on stderr if the picture is past the gate's limits.

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const source = new URL("./entry.png", import.meta.url);
const dest = join(process.env.MAKEFUN_OUTPUT_DIR ?? "/output", "entry.png");
copyFileSync(source, dest);

const MAX_BYTES = 1048576;
const MAX_W = 1024;
const MAX_H = 1024;
const bytes = statSync(source).size;
const head = readFileSync(source).subarray(0, 65536);
const size = pictureSize(head);
if (bytes > MAX_BYTES) console.error(`entry.png is ${bytes} bytes (max ${MAX_BYTES})`);
if (size === null) console.error("entry.png is neither a PNG nor a JPEG");
else if (size.w > MAX_W || size.h > MAX_H)
  console.error(`entry.png is ${size.w}x${size.h} pixels (max ${MAX_W}x${MAX_H})`);

/** Width/height from a PNG IHDR or the first JPEG frame header, else null. */
function pictureSize(b: Uint8Array): { w: number; h: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number =>
    ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && sig.every((v, i) => b[i] === v) &&
      String.fromCharCode(...b.subarray(12, 16)) === "IHDR")
    return { w: u32(16), h: u32(20) };
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const m = b[at + 1]!;
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc)
      return { w: u16(at + 7), h: u16(at + 5) };
    else if (m === 0xd9 || m === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
