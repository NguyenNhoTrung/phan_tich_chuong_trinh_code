#!/usr/bin/env bash
# Cài môi trường chạy ReStep trên Linux x64 (không cần sudo). Chạy lại an toàn: bước nào xong rồi sẽ bỏ qua.
#   bash restep_work/setup_linux.sh            # tất cả
#   bash restep_work/setup_linux.sh tools      # chỉ JDK + Maven
#   bash restep_work/setup_linux.sh repos      # chỉ clone đầy đủ repo
set -euo pipefail
W="$(cd "$(dirname "$0")" && pwd)"
JD="$W/jdks/linux"
TOOLS="$W/tools"
what="${1:-all}"

install_jdk() {  # $1 = 8|11|17|21
  local v=$1 dst="$JD/$1"
  if [ -x "$dst/bin/java" ]; then echo "JDK $v: đã có"; return; fi
  mkdir -p "$dst.tmp"
  curl -fsSL "https://api.adoptium.net/v3/binary/latest/$v/ga/linux/x64/jdk/hotspot/normal/eclipse" \
    | tar -xz -C "$dst.tmp" --strip-components=1
  mv "$dst.tmp" "$dst"
  echo "JDK $v: $("$dst/bin/java" -version 2>&1 | head -1)"
}

install_maven() {
  local v=3.9.9 dst="$TOOLS/maven"
  if [ -x "$dst/bin/mvn" ]; then echo "Maven: đã có"; return; fi
  mkdir -p "$dst.tmp"
  curl -fsSL "https://archive.apache.org/dist/maven/maven-3/$v/binaries/apache-maven-$v-bin.tar.gz" \
    | tar -xz -C "$dst.tmp" --strip-components=1
  mv "$dst.tmp" "$dst"
  echo "Maven: $v"
}

full_clone() {  # $1 = project, $2 = url
  local p=$1 url=$2 r="$W/repos/$1"
  if [ -d "$r/.git" ] && [ -z "$(git -C "$r" config --get remote.origin.partialclonefilter || true)" ] \
     && [ "$(git -C "$r" config --get remote.origin.promisor || true)" != "true" ]; then
    echo "$p: đã là clone đầy đủ"; return
  fi
  rm -rf "$W/repos/.full_$p"
  git clone --quiet --no-checkout "$url" "$W/repos/.full_$p"
  if [ -d "$r" ]; then mkdir -p "$W/repos_blobless_old"; rm -rf "$W/repos_blobless_old/$p"; mv "$r" "$W/repos_blobless_old/$p"; fi
  mv "$W/repos/.full_$p" "$r"
  echo "$p: clone đầy đủ xong ($(du -sh "$r" | cut -f1))"
}

if [ "$what" = all ] || [ "$what" = tools ]; then
  mkdir -p "$JD" "$TOOLS"
  for v in 8 11 17 21; do install_jdk $v & done
  install_maven &
  wait
fi

if [ "$what" = all ] || [ "$what" = repos ]; then
  # danh sách lấy từ restep_pilot/config.py REPO_URLS
  mapfile -t LINES < <(cd "$W/.." && python3 -c "
import re,pathlib
s=pathlib.Path('restep_pilot/config.py').read_text()
blk=s.split('REPO_URLS = {',1)[1].split('}',1)[0]
for p,u in re.findall(r'\"([\w.-]+)\":\s*\"([^\"]+)\"',blk): print(p,u)")
  for ln in "${LINES[@]}"; do
    set -- $ln
    full_clone "$1" "$2" &
    while [ "$(jobs -rp | wc -l)" -ge 6 ]; do sleep 2; done
  done
  wait
fi
echo "XONG: $what"
