// Entry for the make.fun bounty "Make a short post about 1 Prompt Art": the entry is an X post.
// The grader only asks this program to place the post's address where it reads it: the file
// POST.json from the repository root, copied to /output. Nothing here is scored; the house reads
// the post itself. Node 22, standard library only.
//
// Run outside the sandbox with:
//   MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const sourceDir = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const address = join(sourceDir, 'POST.json');

const post = readFileSync(address, 'utf8');
const parsed: unknown = JSON.parse(post); // refuse to hand the gate a file that is not JSON

// The gate reads an X post address of one of these shapes; anything else is refused there, so say
// so here where the message is closer to whoever wrote POST.json.
const url = (parsed as { url?: unknown }).url;
const shapes = /^https:\/\/(?:(?:www|mobile)\.)?(?:x|twitter)\.com\/(?:[A-Za-z0-9_]+\/status|i\/web\/status)\/[0-9]+/;
if (typeof url !== 'string' || !shapes.test(url)) {
  console.error(`POST.json in ${sourceDir} does not name an X post: ${JSON.stringify(url)}`);
  process.exit(1);
}

mkdirSync(outputDir, { recursive: true });
writeFileSync(join(outputDir, 'POST.json'), JSON.stringify({ url }));
console.log(`handed over POST.json, X post ${url}, to ${outputDir}`);
