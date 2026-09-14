# Sony CLI access-right preflight

Purpose: reach the native Sony CLI `access 0` class required to *inspect* the `playback`/`party` command tree, without RAM writes, process injection or firmware changes.

## Why the fixed service password is insufficient

The accepted service credential:

```text
bp2012somt80
```

is a hardcoded special case that executes:

```text
SetAccessRight(5)
```

This is sufficient for `setreg_rw`, `log_stop`, `fact_init` and the other access-5 service commands, but not for the `playback` tree. Static command-table inspection shows:

```text
playback        access 0
playback.party  access 0
PARTY handlers  access 0
```

## Native Sony path to access 0

The initial CLI password handler snapshots UTC, converts it to a Sony date/time structure, and calculates seven values with `calc_password()`.

Two calculated values are accepted directly by the initial login:

```text
calc_password(..., 1) -> access right 2
calc_password(..., 4) -> access right 3
```

The access-3 route is used here.

The mandatory `sumtk` command then behaves as:

```text
current access 0       -> already privileged
current access 4/5/6   -> promotion refused
other access           -> x_cli_passwd(6)
                       -> success sets access 0
```

Therefore the intended native chain is:

```text
time-derived login -> access 3
sumtk              -> time-derived class-6 check -> access 0
```

No memory write is required.

## Timestamp source

Both password paths obtain UTC with Sony's own date/time functions and print:

```text
MM/DD/YYYY HH:MM:SS *
Password:
```

Use the exact timestamp printed for that specific prompt. The calculation is based on the snapshot taken before input, so it does not continue changing while the operator types.

## Reversed formulas

For the initial access-3 login (`calc_password(...,4)`), the returned 32-bit value is represented as eight hexadecimal nibbles:

```text
1
month ones
day ones
(year / 100) ones
year ones
hour tens
minute tens
second tens
```

For `sumtk` (`calc_password(...,6)`), the raw eight hexadecimal nibbles are:

```text
4
second ones
minute ones
hour ones
year ones
(year / 100) ones
day ones
month ones
```

`x_cli_passwd(6)` requires Sony's encrypted-command notation beginning with `~`. The companion tool `frank_cli_access_calc.py` emits the exact operator input.

Example vector:

```text
Sony CLI UTC           09/14/2026 04:15:10
ACCESS3_LOGIN          19406011
SUMTK_RAW_ACCESS0      40546049
SUMTK_INPUT            ~A'#(')#',!!
```

The encoded `SUMTK_INPUT` decrypts to the raw eight hex digits followed by non-hex terminators, so the Sony `x_strtoull(...,16)` consumes exactly the intended value.

## Calculator

```text
python diagnostics/cli-access/frank_cli_access_calc.py "09/14/2026 04:15:10"
```

The tool is offline calculation only. It never connects to Frank and has no write capability.

## Physical safety sequence

Do not attempt PARTY lifecycle merely after obtaining access 0. First validate only:

```text
whoami
ls
cd playback
ls
cd party
ls
```

The physical acceptance criterion for this preflight is that `whoami` reports access 0 and the expected PARTY commands become visible through Sony's own CLI hierarchy.

Only after that read-only tree-visibility gate passes should the separate Gate B lifecycle sequence be executed.
