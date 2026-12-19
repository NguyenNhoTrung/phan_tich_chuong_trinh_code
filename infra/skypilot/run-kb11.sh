#!/usr/bin/env bash
set -euo pipefail

: "${OPENROUTER_API_KEY:?OpenRouter key required}"
: "${KB11_BUCKET:?S3 bucket required}"
: "${KB11_RUN_ID:?Run ID required}"
[[ $KB11_RUN_ID =~ ^[a-z0-9][a-z0-9-]{0,24}$ ]]
[[ $KB11_WORKERS =~ ^[1-9][0-9]*$ ]]
smoke_ids=${KB11_SMOKE_IDS:-}
resume_only=${KB11_RESUME_ONLY:-0}
grade_only=${KB11_GRADE_ONLY:-0}
mountpoint -q /mnt/restep-kb11

remote="/mnt/restep-kb11/kb11/$KB11_RUN_ID"
state="$HOME/.cache/restep-kb11/$KB11_RUN_ID"
goi="$state/de_bai_200_bai"
scores="restep_work/runs/kb11_$KB11_RUN_ID"
settings=$(printf 'bucket=%s\nmodel=%s\nbase_url=%s\nprovider=%s\npackage=%s' \
  "$KB11_BUCKET" "$MODEL" "$BASE_URL" "$KB11_PROVIDER" "$(sha256sum de_bai_200_bai.zip | cut -d' ' -f1)")
if [[ $resume_only == 1 ]]; then
  source_id=${KB11_SOURCE_RUN_ID:-}
  if [[ ! $source_id =~ ^[a-z0-9][a-z0-9-]{0,24}$ || $source_id == "$KB11_RUN_ID" || -n $smoke_ids ]]; then
    echo 'Resume requires a separate full-run source ID and no smoke case filter.' >&2
    exit 2
  fi
  source_prefix="/mnt/restep-kb11/kb11/$source_id"
  if [[ ! -f $source_prefix/CONFIG || $(cat "$source_prefix/CONFIG") != "$settings" ]]; then
    echo 'Source checkpoint is missing or uses a different package, model, endpoint or provider.' >&2
    exit 2
  fi
  settings+=$'\n'"source_run_id=$source_id"
fi
if [[ -n $smoke_ids ]]; then
  settings+=$'\n'"smoke_ids=$smoke_ids"
fi
for manifest in "$remote/CONFIG" "$state/CONFIG"; do
  if [[ -f $manifest && $(cat "$manifest") != "$settings" ]]; then
    echo 'Run ID already exists with different settings. Use a new run ID.' >&2
    exit 2
  fi
done
if [[ -f $remote/status && $(cat "$remote/status") == SUCCESS && -s $remote/results.jsonl && -s $remote/tra_loi.zip ]] &&
   [[ -n $smoke_ids || -s $remote/SO_SANH.md ]]; then
  echo "Run already complete at s3://$KB11_BUCKET/kb11/$KB11_RUN_ID/"
  exit 0
fi
mkdir -p "$remote" "$state" "$scores"

if [[ ! -f $goi/danh_sach.csv ]]; then
  python3 -m zipfile -e de_bai_200_bai.zip "$state"
fi
if [[ -n $smoke_ids ]]; then
  python3 - "$goi/danh_sach.csv" "$smoke_ids" <<'PY'
import csv
import sys
from pathlib import Path

manifest = Path(sys.argv[1])
ids = sys.argv[2].split(",")
if len(ids) not in (1, 2) or len(set(ids)) != len(ids):
    sys.exit("KB11_SMOKE_IDS must contain one or two distinct case numbers.")
with manifest.open(encoding="utf-8", newline="") as source:
    reader = csv.DictReader(source)
    columns = reader.fieldnames
    rows = [row for row in reader if row["so"] in ids]
if {(row["so"], row["nhanh"]) for row in rows} != {
    (number, arm) for number in ids for arm in ("A+", "C")
}:
    sys.exit("Each smoke case must have both A+ and C in danh_sach.csv.")
filtered = manifest.with_suffix(".tmp")
with filtered.open("w", encoding="utf-8", newline="") as output:
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
filtered.replace(manifest)
PY
fi
mkdir -p "$goi/de_bai/C2" "$goi/tra_loi"
if [[ ! -f $state/CONFIG ]]; then
  # Restore the seed checkpoint first, then any progress made by this run.
  for prefix in ${source_prefix:+"$source_prefix"} "$remote"; do
    for name in tra_loi de_bai/C2; do
      if [[ -d $prefix/$name ]]; then
        cp -r "$prefix/$name/." "$goi/$name/"
      fi
    done
  done
  if [[ -f $remote/results.jsonl ]]; then
    cp "$remote/results.jsonl" "$scores/"
  fi
  if [[ $resume_only == 1 && -f $remote/run.log && ! -f $state/run.log ]]; then
    cp "$remote/run.log" "$state/run.log"
  fi
fi
if [[ $resume_only == 1 ]]; then
  python3 - "$goi" <<'PY'
import csv
import sys
from pathlib import Path

package = Path(sys.argv[1])
with (package / "danh_sach.csv").open(encoding="utf-8", newline="") as manifest:
    replies = [package / row["tra_loi"] for row in csv.DictReader(manifest)]
if len(set(replies)) != 400:
    sys.exit("Expected 400 distinct round-one replies in the full package.")
missing = [str(path.relative_to(package)) for path in replies if not path.is_file() or not path.stat().st_size]
if missing:
    sys.exit(f"Resume requires all round-one replies; missing or empty: {', '.join(missing)}")
print("Reusing 400 round-one replies from the checkpoint.")
PY
fi
# Verify the destination is writable before spending API credits.
printf '%s\n' "$settings" > "$remote/CONFIG"
printf '%s\n' "$settings" > "$state/CONFIG"
printf 'RUNNING\n' > "$remote/status"

checkpoint() {
  mkdir -p "$remote/de_bai" || return
  cp -r "$goi/tra_loi" "$remote/" || return
  cp -r "$goi/de_bai/C2" "$remote/de_bai/" || return
  for file in "$state/run.log" "$scores/results.jsonl" "$scores/SO_SANH.md" \
      "$scores/THONG_TIN_MODEL.txt" "$scores/tra_loi.zip"; do
    if [[ -f $file ]]; then
      cp "$file" "$remote/" || return
    fi
  done
}

completed=0
finish() {
  local status=$?
  trap - EXIT
  if ! checkpoint; then
    echo "S3 upload failed. Outputs remain on the EC2 disk under $state and $scores." >&2
    exit 1
  fi
  if (( status == 0 && completed == 1 )); then
    printf 'SUCCESS\n' > "$remote/status"
  else
    if (( status == 0 )); then
      status=1
    fi
    printf 'FAILED\n' > "$remote/status"
    tail -50 "$state/run.log" >&2 || true
  fi
  exit "$status"
}
trap finish EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

run() {
  "$@" 2>&1 | tee -a "$state/run.log"
}

prepare() {
  [[ $(uname -m) == x86_64 ]] || return 1
  if ! command -v unzip >/dev/null; then
    sudo apt-get update
    sudo apt-get install -y unzip
  fi
  if ! command -v uv >/dev/null; then
    curl -fsSL https://astral.sh/uv/install.sh | sh
  fi
  export PATH="$HOME/.local/bin:$PATH"
  uv sync --locked --no-dev --python 3.12
  bash restep_work/setup_linux.sh

  if [[ ! -f data/SWE-Refactor_paper/pure_refactoring_data.json ]]; then
    mkdir -p data
    archive=/mnt/restep-kb11/datasets/SWE-Refactor-v4.zip
    if [[ -f $archive ]]; then
      echo "Reading SWE-Refactor v4 from s3://$KB11_BUCKET/datasets/SWE-Refactor-v4.zip"
      cp "$archive" data/SWE-Refactor.zip
    elif ! curl -fLS --retry 3 -o data/SWE-Refactor.zip \
      https://zenodo.org/records/23194601/files/SWE-Refactor.zip; then
      echo "Zenodo download failed. Upload the v4 ZIP to s3://$KB11_BUCKET/datasets/SWE-Refactor-v4.zip and rerun the same job." >&2
      return 1
    fi
    (cd data && echo '1490e8c840c52a26355d701831f32baf  SWE-Refactor.zip' | md5sum -c)
    unzip -oq data/SWE-Refactor.zip -x '__MACOSX/*' -d data
    chmod +x data/SWE-Refactor/code/data/tools/RefactoringMiner-3.0.10/bin/RefactoringMiner
    mv data/SWE-Refactor data/SWE-Refactor_paper
  fi
}

echo 'Preparing the Java benchmark. Setup output is saved in run.log.'
prepare >> "$state/run.log" 2>&1
export PYTHONUNBUFFERED=1
python_bin=.venv/bin/python
grader=restep_work/kb11_cham.py
grade_args=(--goi "$goi" --workers "$KB11_WORKERS")
if [[ -n $smoke_ids ]]; then
  grade_args+=(--so "$smoke_ids")
fi
if [[ $resume_only == 1 ]]; then
  grade_args+=(--replay-round1)
fi
# Verify the expected fixture count as well as the grader's exit code.
run "$python_bin" "$grader" kiem-tra --workers "$KB11_WORKERS" | tee "$state/kiem-tra.log"
grep -q '^7/7 đạt' "$state/kiem-tra.log"
set --
if [[ -n $KB11_PROVIDER ]]; then
  set -- --nha-cung-cap "$KB11_PROVIDER"
fi

if [[ $grade_only != 1 ]]; then
  if [[ $resume_only != 1 ]]; then
    API_KEY="$OPENROUTER_API_KEY" run "$python_bin" "$goi/chay.py" "$@"
    checkpoint
  fi
  run "$python_bin" "$grader" dot2 "${grade_args[@]}"
  checkpoint
  for prompt in "$goi"/de_bai/C2/[0-9]*.txt; do
    if [[ -f $prompt && ! -f $goi/tra_loi/C2/${prompt##*/} ]]; then
      API_KEY="$OPENROUTER_API_KEY" run "$python_bin" "$goi/chay.py" --dot2 "$@"
      checkpoint
      break
    fi
  done
fi
run "$python_bin" "$grader" cham "${grade_args[@]}" --ten "$KB11_RUN_ID" --checkpoint "$remote/results.jsonl"
if [[ -z $smoke_ids ]]; then
  run "$python_bin" "$grader" so-sanh --ten "$KB11_RUN_ID"
fi
"$python_bin" -m zipfile -c "$scores/tra_loi.zip" "$goi/tra_loi"
completed=1
