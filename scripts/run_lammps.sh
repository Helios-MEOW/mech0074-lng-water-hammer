#!/usr/bin/env bash
set -euo pipefail
if (( $# < 1 )); then
  echo "Usage: $0 INPUT [arguments...]" >&2
  exit 2
fi
input=$1
shift
if [[ ! -f "$input" ]]; then
  echo "Input file not found: $input" >&2
  exit 2
fi
executable="${LAMMPS_EXECUTABLE:-lmp}"
# Resolve before changing directory, including a relative executable path.
if ! executable=$(command -v -- "$executable"); then
  echo "Executable not found" >&2
  exit 127
fi
if [[ "$executable" != /* ]]; then
  executable="$PWD/$executable"
fi
input_dir=$(cd -- "$(dirname -- "$input")" && pwd)
input_name=$(basename -- "$input")
cd -- "$input_dir"
exec "$executable" -in "$input_name" "$@"
