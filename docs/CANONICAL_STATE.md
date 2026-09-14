# Frank — canonical current state

**Date:** 2026-09-14  
**Device:** Sony BDV-E2100 “Frank”  
**Accepted physical firmware:** **M16.R.0260 corrected replacement — PHYSICAL PASS / CLOSED**  
**Historical accepted predecessor:** M16.R.0259 reset-proof baseline  
**Gate A v5:** **PHYSICAL PASS / CLOSED**  
**Gate B1:** **READY / NEXT — PARTY lifecycle, zero PCM**  
**Gate B2:** **PENDING — automatic source-control to AUDIO(9), zero PCM**  
**Gate C:** **BLOCKED until Gate B1/B2 pass**

> Restart from `docs/worklog/2026-09-14-m16r0260-physical-acceptance.md`, then `docs/worklog/2026-09-14-airplay-auto-audio-source-policy.md`. Do not reopen the 0260 CLI/OMNI workstream unless contradictory physical evidence appears.

## 1. Accepted physical baseline — M16.R.0260

```text
UPDATA_M16R0260_CLEAN_ROOT_CLI_OMNI.zip
size    107024599
SHA256  a1f7747b27f936bedb08dbf1fd4272160d956cd629ad179a0eecef3296c033fb
MD5     223c624b712546838bfcd8bc58fad4a2
```

Accepted components:

```text
bdpprog size    25946932
bdpprog SHA256  2ce4ba87313c54cb0576837b713b75d96015bcadfa5aeeea552bcdbc4c4e5186
rootfs size     77791232
rootfs SHA256   5bddc5469174c0b9462954474fd593260cae1527a1931215a91575c87080b755
4.bin size      80972848
4.bin SHA256    bf5cade6435b5493005be4175fd370bcc23ad4e1585bf4eb192b8a8550401c53
kernel SHA256   1885436f1aa8e71655ba5ed3edd0c96c36b955d365ba9557e892b4b66e60c1fb
```

Updater members:

```text
8fc4375c398046eec2cb5fb686e8c9f7f90259dd89770450102e9c264d7cdb13  UPDATE/MSB16-FW.BIN     82810144
2eb61dcb26e730db58b1510a6aed4de471d416e80c258774065d8b76ce699984  UPDATE/MSB16-FW.ID      160
50c8bde6be328d5ec907fbddb6ca712f7dbb9ecd620a31b46f2186c918aaac07  UPDATE/MSB16-FW_MB.BIN  26424128
c72fa46c9b80309c1e39f55235ea9e95a1d80aeef260885c8d002e9e3e2efc13  UPDATE/MSB16-FW_MB.ID   160
main XOR-u64 0xe933d723a7e10b7f
MB XOR-u64   0xfbe68d5997ae0de3
```

All decoded updater versions are `M16.R.0260`.

## 2. Accepted CLI architecture

Normal login:

```text
Ctrl+C
Password: bp2012somt80
right5 / boot
```

Selective output remains:

```text
cli_boot_print_str -> SerPrintStr
usb_print fd>=0    -> original write(fd,buffer,len)
usb_print fd<0     -> SerPrintStr(buffer)
d_diag_printf      -> normally quiet
```

`log_stop` / `log_stop_fn` remain temporary diagnostic-output controls. Global kernel/UI/playback flood remains disabled.

OMNI toggle:

```text
right5 / boot --omni--> right0 / FRANK_OMNI
right0 / FRANK_OMNI --omni--> right5 / boot
```

No second password, no timestamp challenge, no host helper, no NAND/fast-init state. FRANK_OMNI is RAM/session-only.

Physical acceptance sequence:

```text
Command>omni
Access right change successful!
Command>whoami
FRANK_OMNI
Command>omni
Access right change successful!
Command>whoami
boot
```

Result: **PHYSICAL PASS**.

## 3. Post-login timing quirk

One immediate `whoami` issued directly after the first `Command>` produced a one-time `Invalid command`. This is classified as a short post-authentication settling/timing quirk, not a firmware ACL defect, because:

```text
second whoami before any omni -> boot
omni as first command          -> immediate success
wait >5 s, then first whoami   -> boot
```

Operational guidance: allow a few seconds after the first `Command>` before an initial `whoami` if deterministic output is desired. No patch is justified.

## 4. Corrective history

The first 0260 artifact:

```text
SHA256 0550df450764cdedb2d6f01edbccbf8e5e27e9ea3b4b34feb621851835655342
```

is **PHYSICAL FAIL / SUPERSEDED / DO NOT USE**. It patched only the late `_search_tbl()` ACL filter. After right5->right0 elevation, the still-stock early filter rejected class5 `whoami`/`omni`.

Accepted corrected 0260 added the right0-universal exception to the early block:

```text
VA   0x00F7EA08..0x00F7EA27
file 0x00F76A08..0x00F76A27
```

Relative to the physically failed 0260 `bdpprog`, the accepted corrected `bdpprog` differs only in this 32-byte block. The late block at file `0x00F76CB8..0x00F76CD7` remains the approved right0-universal implementation.

Corrective offline audit covered both ACL paths and passed clean-room A/B reproduction.

Older superseded candidate:

```text
SHA256 36651075b38491da18392b8a0f526a2130850321bd092eee309a69a70dc5ccef
DO NOT USE
```

## 5. Historical predecessor — M16.R.0259

```text
UPDATA_M16R0259_CLEAN_ROOT_CLI.zip
SHA256 05759e8416b1b68f1dcf40f88b2f3c03e35488c3cf9fb3dca8b0b393c78e6ab3
```

0259 remains the historical accepted reset-proof baseline that established persistent root telnet, quiet UART, persistent Sony CLI, AC cold boot and Factory Init survival. Its kernel policy and direct CLI-TX architecture are preserved in accepted 0260.

## 6. AirPlay accepted architecture and source policy

Gate A remains CLOSED/PASS:

```text
registry ID 95 = FUNCTION_OF_SYSCON
TV    = 4
AUDIO = 9
```

Accepted native audio target remains:

```text
AirPlay/Shairport PCM
 -> PB_MEDIA_AUDIO_PARTY = 29
 -> AudioIn PARTY
 -> CFA/MPC
 -> Sony DSP / SOUND EFFECT
 -> speakers
```

The historical manual-only source rule is superseded. Accepted product behavior is now:

```text
AirPlay playback/session activation
 -> automatically select Sony AUDIO function
 -> require FunctionStatus = 9
 -> enable/start PARTY audio path
```

The automatic switch should use a Sony-native control-plane path rather than synthetic key/UI injection when possible.

Recommended but not yet finally accepted: remember the pre-AirPlay function and restore it on normal AirPlay end only if the user has not manually overridden source selection during the session. A deliberate manual source change should win over automation.

Wake-from-standby remains separate future scope.

Primary policy record:

```text
docs/worklog/2026-09-14-airplay-auto-audio-source-policy.md
```

## 7. Active Gate B split

### Gate B1 — PARTY lifecycle/source stability, zero PCM

B1 is **READY / NEXT**. The accepted 0260 FRANK_OMNI baseline removes the previous access-0 blocker.

The Sony CLI is hierarchical. Before executing PARTY lifecycle, close one final read-only tree-visibility preflight:

```text
Ctrl+C
Password: bp2012somt80
omni
whoami
ls
cd playback
ls
cd party
ls
```

Expected:

```text
whoami -> FRANK_OMNI
playback visible
party visible
get_party_state / party_set_sample_rate / party_listener_start / party_stop visible
```

After that, B1 remains deliberately isolated:

```text
AUDIO selected manually
 -> PARTY 44.1 kHz configuration
 -> start native PARTY lifecycle
 -> verify state/source
 -> stop PARTY
 -> verify clean stop/source
```

No PCM belongs in B1.

### Gate B2 — automatic source-control, zero PCM

After B1 passes, validate the new product rule independently from PARTY data.

Static Sony CLI candidate:

```text
func_switch
alias    func
help     function_switch [type]
access   2
handler  0x006CAEB8
```

Handler semantics:

```text
argv[1] -> a_atoi() -> d_ifcon_set_target_function(value)
```

Independent diagnostic code cross-validates target value `9` for AUDIO, but physical proof that the command performs the complete user-visible transition is still required.

B2 target:

```text
start from non-AUDIO function
 -> invoke audited Sony-native source switch
 -> require FUNCTION_OF_SYSCON -> 0x09
 -> validate no source-selection fight / manual override semantics
```

No PCM belongs in B2.

## 8. Gate C — blocked

Only after Gate B1 and Gate B2 pass may the project feed the first short controlled native PCM stream:

```text
LPCM stereo
16 bit
44.1 kHz
```

Gate C must verify native source isolation, correct speed/pitch, clean stop/flush, no stale audio, Sony `SOUND EFFECT` behavior and the accepted automatic AUDIO activation semantics.

## 9. Version policy

```text
M16.R.0259 -> historical accepted reset-proof baseline
M16.R.0260 -> accepted physical CLI/FRANK_OMNI baseline
M16.R.0261 -> reserved for AirPlay integration after Gate B1/B2/C
```
