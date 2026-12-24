#!/bin/sh
# Audit and render the published evidence, sync both languages, then rebuild.
set -eu
cd "$(dirname "$0")/.."
repo=$PWD
python_command=${PYTHON:-python3}
export OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-1}
export MPLBACKEND=Agg
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-0}

run_tex() {
    if [ -n "${TEX_RUNNER:-}" ]; then
        "$TEX_RUNNER" "$@"
    else
        "$@"
    fi
}

build=$(mktemp -d "${TMPDIR:-/tmp}/iec-manuscripts.XXXXXX")
trap 'rm -rf "$build"' EXIT
mkdir "$build/manuscript" "$build/figures"
if [ "${1:-}" = "--preflight" ]; then
    "$python_command" -c 'import sys, matplotlib, numpy, scipy; print(sys.version); print("NumPy", numpy.__version__, "SciPy", scipy.__version__, "Matplotlib", matplotlib.__version__)'
    (
        cd "$build/manuscript"
        for executable in pdflatex xelatex "${BIBTEX:-bibtex}"; do
            run_tex "$executable" --version
        done
        run_tex pdftoppm -v
        for package in elsarticle.cls xepersian.sty; do
            run_tex kpsewhich "$package"
        done
    )
    exit 0
fi
cp manuscript/*.tex manuscript/*.bib manuscript/manuscript_??.md "$build/manuscript/"
cp figures/*.pdf "$build/figures/"
"$python_command" scripts/24_report_qualified_sobol.py --render --destination "$build" "$@"
"$python_command" scripts/manuscript_evidence.py sync --directory "$build/manuscript"
if [ -n "${PDF_QA_DIR:-}" ]; then
    mkdir -p "$PDF_QA_DIR"
    qa=$(mktemp -d "$PDF_QA_DIR/build.XXXXXX")
fi
for language in en fa; do
    compiler=pdflatex
    if [ "$language" = fa ]; then compiler=xelatex; fi
    (
        cd "$build/manuscript"
        run_tex "$compiler" -interaction=nonstopmode -halt-on-error "main_$language.tex"
        run_tex "${BIBTEX:-bibtex}" "main_$language"
        run_tex "$compiler" -interaction=nonstopmode -halt-on-error "main_$language.tex"
        run_tex "$compiler" -interaction=nonstopmode -halt-on-error "main_$language.tex"
    ) > "$build/build-$language.log" 2>&1 || {
        tail -40 "$build/build-$language.log" >&2
        exit 1
    }
    if grep -E 'Overfull \\hbox|There were undefined references|Citation .* undefined' \
        "$build/manuscript/main_$language.log"; then
        exit 1
    fi
    if [ -n "${PDF_QA_DIR:-}" ]; then
        (
            cd "$build/manuscript"
            run_tex pdftoppm -scale-to 950 -png "main_$language.pdf" "qa-$language"
        )
        cp "$build/manuscript/qa-$language-"*.png "$qa/"
    fi
done
cp "$build"/manuscript/main_??.tex "$build"/manuscript/main_??.pdf \
   "$build"/manuscript/manuscript_??.md "$repo/manuscript/"
cp "$build"/figures/qualified_sobol.* "$repo/figures/"
cp "$build/data/qualified_sobol_v1/report.md" "$repo/data/qualified_sobol_v1/"
"$python_command" scripts/manuscript_evidence.py record-build "$build"
"$python_command" scripts/11_audit_manuscript_consistency.py
if [ -n "${PDF_QA_DIR:-}" ]; then
    printf 'PDFs rendered for inspection in %s\n' "$qa"
fi
