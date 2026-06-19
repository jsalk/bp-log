#!/usr/bin/env fish
# bp — log blood pressure readings from the terminal
#
# Usage:
#   bp 120/80 72
#   bp 120/80 72 "after walking"
#   bp --recent
#   bp --stats
#
# Appends directly to ~/blood_pressure.csv (no agent session needed).
# Compatible with the bp-log service CSV format.

function bp
    set csv "$HOME/blood_pressure.csv"
    set csv_header "Date,Time,Systolic,Diastolic,Pulse,Note"

    # Ensure CSV exists with header
    if not test -f "$csv"
        echo $csv_header > "$csv"
    end

    # Handle flags
    if test (count $argv) -eq 0
        echo "Usage: bp <systolic>/<diastolic> <pulse> [note]"
        echo "       bp --recent [N]"
        echo "       bp --stats"
        echo "       bp --web"
        return 1
    end

    switch $argv[1]
        case --recent -r
            set n 10
            if test (count $argv) -gt 1
                set n $argv[2]
            end
            echo "--- Last $n readings ---"
            tail -n $n "$csv" | column -t -s ','
            return 0
        case --stats -s
            echo "--- Summary ---"
            set total (tail -n +2 "$csv" | wc -l)
            echo "Total readings: $total"
            # Avg systolic/diastolic/pulse
            tail -n +2 "$csv" | awk -F',' '{
                if ($3+0 > 0) { s+=$3; d+=$4; p+=$5; n++ }
            } END {
                if (n > 0) printf "Avg: %.0f/%.0f  Pulse: %.0f  (%d readings)\n", s/n, d/n, p/n, n
            }'
            return 0
        case --web -w
            echo "Opening bp-log web UI ..."
            xdg-open http://localhost:8080 2>/dev/null; or echo "http://localhost:8080"
            return 0
    end

    # Parse: bp <sys>/<dia> <pulse> [note...]
    set bp_str $argv[1]
    # Split on /
    set parts (string split "/" -- $bp_str)
    if test (count $parts) -ne 2
        echo "Error: expected format NNN/NNN, got '$bp_str'"
        return 1
    end
    set systolic $parts[1]
    set diastolic $parts[2]

    # Validate numbers
    if not string match -qr '^\d+$' "$systolic"
        echo "Error: systolic must be a number, got '$systolic'"
        return 1
    end
    if not string match -qr '^\d+$' "$diastolic"
        echo "Error: diastolic must be a number, got '$diastolic'"
        return 1
    end

    # Pulse is arg 2
    if test (count $argv) -lt 2
        echo "Error: pulse required. Usage: bp <sys>/<dia> <pulse>"
        return 1
    end
    set pulse $argv[2]
    if not string match -qr '^\d+$' "$pulse"
        echo "Error: pulse must be a number, got '$pulse'"
        return 1
    end

    # Note is everything after arg 2
    set note ""
    if test (count $argv) -gt 2
        set note (string join " " -- $argv[3..-1])
    end

    # Timestamp
    set date_str (date '+%Y-%m-%d')
    set time_str (date '+%-I:%M %p')

    # Append to CSV
    echo "$date_str,$time_str,$systolic,$diastolic,$pulse,$note" >> "$csv"

    echo "Logged: $systolic/$diastolic, pulse $pulse ($time_str)"
end
