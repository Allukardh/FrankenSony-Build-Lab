#!/bin/sh

# FrankenSony AirPlay Classic TEST5 runtime launcher.
# TEST5 protocol path = TEST4, but Mbed TLS entropy device is /dev/urandom.
# BusyBox/POSIX oriented; no dirname/readlink assumptions.

case "$0" in
    */*) SELF_DIR=${0%/*} ;;
    *)   SELF_DIR=. ;;
esac
BASE=$(CDPATH= cd "$SELF_DIR" 2>/dev/null && pwd)
if [ -z "$BASE" ]; then
    echo "PREFLIGHT_FAIL: unable to resolve launcher directory from $0"
    exit 1
fi

SHAIRPORT="$BASE/shairport-sync"
FEEDER="$BASE/frank_airplay_feeder_v4a"
CONF="$BASE/shairport-sync.conf"
SLOG="$BASE/shairport-551-test5.log"
FLOG="$BASE/feeder-v4a-test5.log"
PORT=5000

find_shairport_pid() {
    netstat -lntp 2>/dev/null | awk -v p=":$PORT" '
        $4 ~ (p "$") && $6 == "LISTEN" && $7 ~ /\/shairport-sync$/ {
            split($7, a, "/"); print a[1]; exit
        }'
}

find_any_port_owner() {
    netstat -lntp 2>/dev/null | awk -v p=":$PORT" '
        $4 ~ (p "$") && $6 == "LISTEN" { print; exit }'
}

find_feeder_pids() {
    for P in /proc/[0-9]*; do
        [ -r "$P/cmdline" ] || continue
        CMD=$(tr '\000' ' ' < "$P/cmdline" 2>/dev/null)
        case "$CMD" in
            *frank_airplay_feeder_v4a*)
                echo "${P#/proc/}"
                ;;
        esac
    done
}

kill_pid_checked() {
    PID="$1"
    WHAT="$2"
    [ -n "$PID" ] || return 0

    if kill -0 "$PID" 2>/dev/null; then
        echo "Stopping $WHAT PID=$PID"
        kill "$PID" 2>/dev/null
        sleep 1
    fi

    if kill -0 "$PID" 2>/dev/null; then
        echo "$WHAT PID=$PID survived TERM; sending KILL"
        kill -9 "$PID" 2>/dev/null
        sleep 1
    fi
}

stop_all() {
    SPID=$(find_shairport_pid)
    [ -n "$SPID" ] && kill_pid_checked "$SPID" "Shairport"

    for FPID in $(find_feeder_pids); do
        kill_pid_checked "$FPID" "feeder"
    done

    SPID=$(find_shairport_pid)
    if [ -n "$SPID" ]; then
        echo "STOP_FAIL: RTSP port $PORT still owned by shairport PID=$SPID"
        return 1
    fi

    BUSY=$(find_any_port_owner)
    if [ -n "$BUSY" ]; then
        echo "STOP_FAIL: RTSP port $PORT still busy"
        echo "$BUSY"
        return 1
    fi

    echo "STOP_PASS: RTSP port $PORT free"
    return 0
}

preflight() {
    echo "Frank AirPlay 5.5.1 Classic TEST5 preflight"
    echo "BASE=$BASE"

    for F in "$SHAIRPORT" "$FEEDER" "$CONF"; do
        if [ ! -f "$F" ]; then
            echo "PREFLIGHT_FAIL: missing $F"
            return 1
        fi
    done

    if [ ! -x "$SHAIRPORT" ]; then
        echo "PREFLIGHT_FAIL: shairport-sync not executable"
        return 1
    fi
    if [ ! -x "$FEEDER" ]; then
        echo "PREFLIGHT_FAIL: feeder not executable"
        return 1
    fi

    echo "Running Shairport version probe..."
    "$SHAIRPORT" -V || {
        echo "PREFLIGHT_FAIL: shairport version probe failed"
        return 1
    }

    echo "PREFLIGHT_PASS"
    return 0
}

launch_test() {
    BUSY=$(find_any_port_owner)
    if [ -n "$BUSY" ]; then
        echo "START_FAIL: RTSP port $PORT is not free"
        echo "$BUSY"
        return 1
    fi

    FPIDS=$(find_feeder_pids)
    if [ -n "$FPIDS" ]; then
        echo "START_FAIL: residual feeder process(es): $FPIDS"
        return 1
    fi

    : > "$SLOG"
    : > "$FLOG"

    echo "Starting Shairport Sync 5.5.1 Classic TEST5 -> feeder v4A"
    echo "Policy: TEST3 deferred play lock + TEST4 QU replies + TEST5 Mbed TLS /dev/urandom"
    echo "Receiver expected: Sony BDV-E2100"

    "$SHAIRPORT" -vvvv -X -c "$CONF" 2>"$SLOG" | \
        "$FEEDER" --yes-really-write-audio --sink 0 --rate 44100 >"$FLOG" 2>&1 &

    sleep 3

    SPID=$(find_shairport_pid)
    if [ -z "$SPID" ]; then
        echo "START_FAIL: Shairport is not listening on RTSP port $PORT"
        echo "===== shairport log ====="
        cat "$SLOG" 2>/dev/null
        echo "===== feeder log ====="
        cat "$FLOG" 2>/dev/null
        return 1
    fi

    echo "START_PASS: shairport PID=$SPID owns RTSP port $PORT"
    return 0
}

start_test() {
    preflight || return 1

    SPID=$(find_shairport_pid)
    if [ -n "$SPID" ]; then
        echo "START_BLOCKED: Shairport already running PID=$SPID"
        echo "Use restart explicitly to replace the active instance."
        return 2
    fi

    launch_test
}

restart_test() {
    preflight || return 1
    stop_all || return 1
    launch_test
}

status_test() {
    echo "BASE=$BASE"
    echo "===== RTSP :$PORT ====="
    OWNER=$(find_any_port_owner)
    if [ -n "$OWNER" ]; then
        echo "$OWNER"
    else
        echo "NO_RTSP_LISTENER"
    fi
    echo "===== feeder ====="
    FPIDS=$(find_feeder_pids)
    if [ -n "$FPIDS" ]; then
        echo "$FPIDS"
    else
        echo "NO_FEEDER_PROCESS"
    fi
}

show_logs() {
    echo "===== SHAIRPORT TEST5 LOG ====="
    cat "$SLOG" 2>/dev/null
    echo
    echo "===== FEEDER V4A TEST5 LOG ====="
    cat "$FLOG" 2>/dev/null
}

case "$1" in
    start)
        start_test
        ;;
    stop)
        stop_all
        ;;
    restart)
        restart_test
        ;;
    status)
        status_test
        ;;
    logs)
        show_logs
        ;;
    preflight)
        preflight
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs|preflight}"
        exit 2
        ;;
esac
