# Frank 13 — accepted image recovered, network configuration and static descriptor boundary

2026-12-04. PREPARED cursor inherited from Frank 12, main 504c7d22e3fb3499251a765e84c6c6e98550f7fb, engineering checkpoint 8ef3ca478cbcc13611ee5cadf3334560b126c60d. Rechecked main and historical refs frank/0260-physical-pass 54a176d58aaae9620d4168978e920fb995a81617 and frank/0261-corrective-offline-pass 8ab1e7dfd1bcc5b7f1e09d8b49fdcfdee8ee204d. CI #31 47401051647 actual job listing: core, discovery, ffmpeg, kernel, shairport-integrated-qualification all success, exact f8e002333b3d92c3fa274363e4dc2024e8ab9f3b. No new CI run. Reviewed live cursor, roadmap, canonical evidence, working agreement, continuity standard, AGENTS, relevant native-origin, registration, same-player, plugin and backup worklogs; supplied Frank 12 export migration receipt corroborates same main. No new operator action.

## Fresh exact accepted extraction
Downloaded existing Drive file 1MRGZrLiqkbAWzZVL_GGIs9IDCWhUyMHr into local environment. Actual sha256sum a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb, md5sum 223c624b712546838bfcd8bc58fad4a2, 107024599 bytes; unzip -t four members OK. Decoded versions all M16.R.0260; all four member hashes match canonical. Reused repository substitution table, outer tail and PITIT/BIT format from patches/cli-omni/extract_0259_components.py, with accepted 0260 hash checks. Read-only local extraction: 4.bin SHA256 bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53; BIT17 77791232 bytes SHA256 5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755; BIT14 SHA256 1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb. Standard squashfs tools unavailable; local read-only Python zlib SquashFS v4 traversal, metadata cursor across block boundaries, fragments and file blocks. Initial traversal failed on directory size convention (-3 residual, then empty directory size zero); corrected those cases, extracted 2725 nondirectory paths by traversal (not a new complete metadata inventory). No firmware modification or installation. Git CLI clone DNS failed; GitHub connector available.

| Exact accepted component | Bytes | SHA256 |
|---|---:|---|
| bdpprog | 25946932 | 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186 |
| libX2.so | 4744648 | a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b |
| FunctionService.rel | 92288 | 1d3f49a537c5da99d7f5c140f65b0ca7dba4b0963b3584bcab7d3b8d00205c4a |
| PseudoInputPlayer.rel | 59345 | 902f518d1518e368e12875965acdc015a09db071aabd0f869a18256bc5884550 |
| xMB_Plugin_Input.rel | 38782 | ca498690f5b22ade793520fbdbb50291820ae88566dcb976978b611b198bc8ea |
| xMediaRendererAdaptor.rel | 182666 | f943ceee5da3dd02155cdedf0db6ff5be520592e2785a287ea0e0b6e76eb9578 |
| xMraPlugin.rel | 82401 | 8893ae2e70ee2d6bb22ab0de62b991c19d804dae30c456a5897e69014682be24 |
| xParty.rel | 182353 | df7b5bf1fa38615b8f413a3966de1d10823e9bb44c3db12aef0584da3ecbe9a8 |
| xRendererActivator.rel | 19040 | 14f32af82572563f367b5104cfafb8f629d140f81ae909f8d9afbcf703be0448 |

All eight X2 modules match previously recorded archive hashes, closing their exact accepted file identity gap, including four newly compared modules. bdpprog matches corrected accepted hash but differs from stock; this does NOT newly certify every previously traced stock-only server function. Re-read exact accepted bdpprog for further server claims.

## Accepted image default plugin configuration
Extracted /res/X2/__system/hsinchuReg.xdb, 98304 bytes SHA256 427213d5f34c0a6dd81b99ad0d61c09d6ac151c938f574240d79c84255b4f55e. Six 0x4000-byte pages, each tag " xDb" at +4 and page number 0..5 at +0x10. Record addresses below inferred as page number shifted 16 plus in-page offset; linked first word and following NUL strings corroborate hierarchy rather than proximity:
- system: file 0xa0, string at +4, logical 0xa0.
- MINT-X: file 0xe3a0, logical 0x323a0, leading word 0xa0. Three other same-name nodes have different parent words.
- xMRA: file 0xf7e0, logical 0x337e0, leading word 0x323a0; single exact NUL-terminated occurrence.
- PluginName: file 0x102a0, logical 0x402a0, leading word 0x337e0.
- xMINT/xMraPlugin: file 0x102e0, logical 0x402e0, leading word 0x402a0; single exact NUL-terminated occurrence.
This is direct evidence of the packaged default MINT-X/xMRA/PluginName -> xMINT/xMraPlugin on the accepted rootfs. Earlier xMediaRendererAdaptor configuration-dependent loader and xMraPlugin interface mapping now grounded in exact accepted image. Not live registry readback, successful loading, or runtime selection proof; mutable overrides not excluded. DLNA is a native reference, never a borrowed identity.

## New system-managed descriptor boundary
LLVM objdump 17.0.0 ARM disassembly and readelf relocation/symbols from exact accepted libX2. Static array 0x393ba4, 101 x 368 bytes: xMBar ID0, PseudoInputPlayer ID14 at 0x394b74 fields +0x164/+0x168/+0x16c=(0,1,253), DlnaRenderer ID59 at 0x3994c4 fields (0,0,0), PseudoBTAudioInputPlayer ID96 at 0x39c5a4 fields (0,6,10). Accepted DlnaRenderer.prml 180 bytes SHA256 89b12a285653d7fae0c690ef9d6b3d3fb91af531febf7b568d26f8b4b10d1c40 contains DlnaRenderer/DlnaRenderer native class name.
- CAppEntryGuide::GetAppEntry 0x2d66a0 scans static 101 entries (stride 368), then dynamic pointer array +4/count+8; GetAppEntryCount 0x2d67ac returns dynamic count +101. RegisterAppEntry 0x2d6a80 allocates and copies 348 bytes (not 368), uses dynamic array, and returns allocated pointer even on GrowBuffer failure branch 0x2d6b1c..20; nonnull not proof of insertion.
- CAppEntryGuide::GetAppEntryData 0x2d67b8 scans ONLY static 101 records and returns null at 0x2d6804 on miss. Relocations: vtable symbol 0x47afc0 address point 0x47afc8, +8 0x47afd0 -> GetAppEntry, +0x18 0x47afe0 -> RegisterAppEntry, +0x20 0x47afe8 -> GetAppEntryData. Distinct extended static metadata versus runtime registered identity; registration alone does not create a full policy descriptor. This tightens earlier ASC-only limitation; do not extrapolate arbitrary dynamic system-managed registration into a legitimate native input target.
- GetRequestorID 0x2d7e74 calls guide virtual +0x20 at 0x2d7e90 (static GetAppEntryData above) and immediately reads descriptor +0x164. Only values 0 or 1 take parameter-buffer parse branch, else zero. No null guard at this callsite; not proof any dynamic target reaches it, and never test invalid targets on hardware. Requestor parsing and demander provenance remain separate. No production seam chosen.

## Next
Continue exact accepted image reverse: find native legitimate software producer of input activation without impersonating DLNA/XMB; inspect actual framework/native service registration and requestor/demander provenance. Trace source-loss notification within app14 and native lower-resource release, not just app-change UI. Use accepted bdpprog for stock-only server observations. Keep native serialized queue, manual precedence, generation/epoch and fresh observation/cleanup gates. B2-A/B2-B OPEN, C BLOCKED; no new physical discriminator, no PCM, no firmware edit, no proprietary binary in Git.
