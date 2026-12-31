#!/bin/bash
# par.sh ENGINE NEWDIR PER [law|law]: the laws dealt out to 4 processes
E=$1;O=$2;P=$3;cd "$(dirname "$0")";L=${4:-$(node -e "import('./laws.mjs').then(m=>console.log([...m.LAWS.keys()].join('\n')))")}
[ -n "$4" ]&&L=$(echo "$4"|tr '|' '\n');mkdir -p $O
for i in 0 1 2 3;do l=$(echo "$L"|awk -v i=$i 'NR%4==i'|paste -sd'|');[ -n "$l" ]&&(timeout -k 5 600 node run.mjs $E $O/$E.part$i $P "$l">$O/$E.part$i.log 2>&1)&done;wait
grep -h "not kept" $O/$E.part*.log;grep -h "^   " $O/$E.part*.log|sort|uniq
