#!/bin/bash
# Run all attacks against current running app and dump output to a file
# so it can be screenshotted easily.
set +e

OUT="attack_results_$(date +%Y%m%d_%H%M%S).txt"
{
    echo "###############################################"
    echo "# Deskly / AuthX - All attacks run"
    echo "# host: $(hostname)   user: $(whoami)"
    echo "# date: $(date)"
    echo "###############################################"

    for n in 01 02 03 04 05 06; do
        echo
        echo "############### attack $n ###############"
        case $n in
            01) python3 attacks/01_weak_password.py ;;
            02) bash      attacks/02_inspect_password_storage.sh ;;
            03) python3 attacks/03_brute_force.py ;;
            04) python3 attacks/04_user_enumeration.py ;;
            05) bash      attacks/05_session_inspection.sh ;;
            06) python3 attacks/06_password_reset.py 4 ;;
        esac
    done
} 2>&1 | tee "$OUT"

echo
echo "All attack output saved in: $OUT"
