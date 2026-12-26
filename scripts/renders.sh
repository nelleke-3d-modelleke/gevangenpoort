#!/bin/bash
# alle vaste beelden naar renders/, twee tegelijk: camera, zon (richting,hoogte), belichting, formaat. Met namen erachter alleen die beelden.
cd "$(dirname "$0")"; printf '%s\n' "veldzijde 240,40 .05 1400x1200" "stadszijde 110,42 .05 1200x1300" "zuidwest 225,38 .05 1500x1100" "lucht 225,42 0 1500x1100" "nis 100,40 .05 1000x1000" "lievevrouwestraat 100,48 .15 1400x1200" |
{ [ $# -gt 0 ] && grep -E "^($(IFS="|"; echo "$*")) " || cat; } | xargs -P 2 -L 1 sh -c './render.sh --camera $0 --zon $1 --licht=$2 --formaat $3 --samples ${SAMPLES:-64} --uit ${UIT:-../renders}/$0.png >/dev/null 2>&1 && echo $0'
