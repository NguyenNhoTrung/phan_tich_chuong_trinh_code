#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
: "${1:?Usage: bash infra/skypilot/launch-kb11.sh BUCKET RUN_ID [SkyPilot launch options]}"
: "${2:?Supply a unique RUN_ID for a new run or reuse it to resume}"
: "${OPENROUTER_API_KEY:?Export OPENROUTER_API_KEY before launching}"

bucket=$1
run_id=$2
shift 2
if [[ ! $run_id =~ ^[a-z0-9][a-z0-9-]{0,24}$ ]]; then
  echo 'RUN_ID must be 1–25 lowercase letters, numbers or hyphens and start with a letter or number.' >&2
  exit 2
fi

task=kb11.yaml
resume_env=()
if [[ ${KB11_RESUME_ONLY:-0} == 1 ]]; then
  source_id=${KB11_SOURCE_RUN_ID:-}
  if [[ ! $source_id =~ ^[a-z0-9][a-z0-9-]{0,24}$ || $source_id == "$run_id" ]]; then
    echo 'Set KB11_SOURCE_RUN_ID to an existing run ID distinct from the destination run ID.' >&2
    exit 2
  fi
  task=kb11-resume.yaml
  resume_env=(--env "KB11_SOURCE_RUN_ID=$source_id")
fi
staged=$(mktemp -d)
trap 'rm -rf "$staged"' EXIT
# Copy only KB11 inputs. Local .env, AWS credentials and extracted replies stay local.
git ls-files -z -- pyproject.toml uv.lock de_bai_200_bai.zip restep_pilot \
  restep_work/kb11_cham.py restep_work/kb11_bang_noi.csv restep_work/setup_linux.sh \
  restep_work/runs/full_original/results.jsonl restep_work/p1_full3/results.jsonl \
  | tar -cf - --null -T - | tar -xf - -C "$staged"
mkdir -p "$staged/infra/skypilot"
cp "infra/skypilot/$task" infra/skypilot/run-kb11.sh "$staged/infra/skypilot/"

echo "Cluster: kb11-$run_id; results: s3://$bucket/kb11/$run_id/"
sky launch -d -c "kb11-$run_id" --workdir "$staged" \
  --env "KB11_BUCKET=$bucket" --env "KB11_RUN_ID=$run_id" \
  --env "KB11_SMOKE_IDS=${KB11_SMOKE_IDS:-}" \
  --env "MODEL=${MODEL:-openai/gpt-4o}" --env "BASE_URL=${BASE_URL:-https://openrouter.ai/api/v1}" \
  --env "KB11_PROVIDER=${KB11_PROVIDER:-}" --secret OPENROUTER_API_KEY \
  ${resume_env[@]+"${resume_env[@]}"} \
  "$@" "infra/skypilot/$task"
