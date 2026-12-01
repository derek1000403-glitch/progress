#!/bin/bash
# usage: ./merge.sh 06,07,08 ...  → 推導_第一輪完整版.pdf 等三本
cd "$(dirname "$0")"
T=$1; IFS=',' read -ra A <<< "$T"
p1=(b_root.pdf); p2=()
for x in "${A[@]}"; do p1+=(P${x}_1.pdf); p2+=(P${x}_2.pdf); done
qpdf --empty --pages "${p1[@]}" -- 推導_第一輪完整版.pdf
qpdf --empty --pages "${p2[@]}" -- 推導_第二輪接話版.pdf
python3 book3all.py $T && NOPN=1 VW=703 node build.cjs 推導_第三輪默寫.pdf book3all.html "推導　第三輪 默寫" >/dev/null
for f in 推導_第*.pdf; do echo "$f $(pdfinfo $f | awk '/Pages/{print $2}')"; done
