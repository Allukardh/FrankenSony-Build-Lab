# 2026-12-03 — Accepted 0260 binary recovery

Operator found both ZIPs in Downloads; local read-only verification. No firmware changes, physical actions, PCM, builds or CI. Prior main ed833a89b47e5dbc1e13e9400f7020e36ef6c8b4.

| Uploaded filename | Bytes | SHA256 | Classification |
|---|---:|---|---|
| UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI_2.zip | 107024599 | a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb | exact accepted corrected 0260 |
| UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip | 107024610 | 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342 | exact superseded first 0260; do not install |

Accepted MD5 223c624b712546838bfcd8bc58fad4a2; failed MD5 4a7a0a9f16bc0bc4a96713ec617df774. ZIP CRC passes for both. All four accepted member SHA256 and lengths match canonical state. Failed main BIN and ID differ; MB BIN/ID identical. The accepted inner 4.bin, BIT17 rootfs, BIT14 kernel and extracted bdpprog match canonical hashes exactly. Used existing repository format documentation and a local read-only Python zlib SquashFS reader because standard extraction tools absent. This is scoped extraction, not full clean-room audit. Extracted failed bdpprog also matches historical independent auditor hash.

## Exact comparison of native reverse components

| Component | Accepted SHA256 | Archive comparison |
|---|---|---|
| bdpprog | 2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186 | exact canonical identity |
| libX2.so | a35d7bda4933f226eb5390c4f3abb60f08450a6890bb427e3da86ac623f5e52b | byte-identical |
| FunctionService.rel | 1d3f49a537c5da99d7f5c140f65b0ca7dba4b0963b3584bcab7d3b8d00205c4a | byte-identical |
| PseudoInputPlayer.rel | 902f518d1518e368e12875965acdc015a09db071aabd0f869a18256bc5884550 | byte-identical |
| xMB_Plugin_Input.rel | ca498690f5b22ade793520fbdbb50291820ae88566dcb976978b611b198bc8ea | byte-identical |

All four also identical in superseded package. Both executables size 25946932; failed bdpprog SHA256 967560d2bc7d64d716db5870141e1e13657b58c4fee623f4e7469cadab80373c. Bytewise comparison failed vs accepted: 12 differing bytes in 8 contiguous runs, all within recorded 32-byte correction region. Stock vs accepted: 151 differing bytes in 41 contiguous runs, first file offset 0xa9f9b0, last 0x18b7d8c. This is a whole-file count, not semantic proof of every modified instruction. Use exact accepted executable for subsequent reverse.

The client-module identity blocker is closed. Existing B2-A admission/completion and physical proof remain open, no change of gate. Original ZIPs available as conversation uploads; no proprietary binary committed, no durable Drive copy verified in this batch. Preserve corrected archive separately and label superseded one clearly.
