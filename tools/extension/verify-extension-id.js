#!/usr/bin/env node
/**
 * Verify extension IDs match the source of truth (crates/ipc/src/extension.rs).
 * 
 * The public key in the manifest determines the unpacked extension ID:
 * 1. Decode the base64 public key
 * 2. Calculate SHA-256 hash
 * 3. Take first 16 bytes
 * 4. Convert each nibble to letters a-p
 */

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const EXPECTED_CHROMIUM_ID = 'mhbhjepaackhhlbaeibdgccgdkgicdmj';
const EXPECTED_FIREFOX_ID = 'integration@tufandownloadmanager.com';

function decodeExtensionId(keyBase64) {
  const publicKeyBytes = Buffer.from(keyBase64, 'base64');
  const digest = crypto.createHash('sha256').update(publicKeyBytes).digest();
  const first16 = digest.subarray(0, 16);
  let id = '';
  for (const byte of first16) {
    id += String.fromCharCode(97 + (byte >> 4));
    id += String.fromCharCode(97 + (byte & 15));
  }
  return id;
}

function main() {
  const chromiumManifestPath = path.join(__dirname, '../../target/extension/chromium/manifest.json');
  const firefoxManifestPath = path.join(__dirname, '../../target/extension/firefox/manifest.json');

  // Verify Chromium extension ID
  const chromiumManifest = JSON.parse(fs.readFileSync(chromiumManifestPath, 'utf8'));
  const chromiumId = decodeExtensionId(chromiumManifest.key);

  if (chromiumId !== EXPECTED_CHROMIUM_ID) {
    console.error(`ERROR: Chromium extension ID mismatch`);
    console.error(`  Expected: ${EXPECTED_CHROMIUM_ID}`);
    console.error(`  Got: ${chromiumId}`);
    process.exit(1);
  }
  console.log(`✓ Chromium extension ID verified: ${chromiumId}`);

  // Verify Firefox extension ID
  const firefoxManifest = JSON.parse(fs.readFileSync(firefoxManifestPath, 'utf8'));
  const firefoxId = firefoxManifest.browser_specific_settings?.gecko?.id;

  if (firefoxId !== EXPECTED_FIREFOX_ID) {
    console.error(`ERROR: Firefox extension ID mismatch`);
    console.error(`  Expected: ${EXPECTED_FIREFOX_ID}`);
    console.error(`  Got: ${firefoxId}`);
    process.exit(1);
  }
  console.log(`✓ Firefox extension ID verified: ${firefoxId}`);

  console.log('Extension IDs verified successfully');
}

main();