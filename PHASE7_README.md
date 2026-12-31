# NiyamLens Phase 7 — Local reliability edition

This is a full-file upgrade for the existing Phase 6 repository. It does not need an external AI account, key, or internet connection during analysis. It replaces the former model-backed extraction and simulation with conservative local extraction and deterministic checks. Keep your Phase 6 commit so you can compare implementations.

## Install on Windows

1. Stop Streamlit using Ctrl+C.
2. Extract the ZIP, and copy its contents (not the enclosing directory) into your existing `niyamlens-ai` folder. Allow replacement of files with the same names. **Do not delete the existing `core` folder.** Keep the existing Phase 6 `core/ui.py`, `core/evidence_graph.py`, `core/graph_dashboard.py`, and `.streamlit/config.toml`.
3. In your activated project virtual environment, run:

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests -v
    python -m py_compile app.py
    python -m streamlit run app.py

4. Open localhost:8501 and choose Documents. Load the built-in Secret Santa sample. The offline parser extracts candidate rules from actual sample pages. The example is not an official rulebook.
5. Load the fictional conflicting policy and open Conflict Detector. Expect two conflict candidates (team size and page count), each with source page quotations.
6. Test the simulator with:
   - We are a team of 5 members. We are using an old GitHub repository. We have a previously developed project.
   - I am participating solo.
   - Our team size is 2. We created a new GitHub repository. Our project was developed during the hackathon.
   The first should show violations, the second missing information, and the third supported conditions plus unknowns for any unrecognized requirements.
7. Test graph and reports; then reset the workspace.

## Limitations
- Local heuristic extraction supports explicit rule sentences. It is not an LLM and does not claim language understanding for arbitrary documents.
- The supported constraint subjects are team size, page count, word count, attendance percentage, and explicit new/old repository/project requirements.
- Conditional rules are deliberately left for review. Conflict detection compares incompatible extracted unconditional bounds, not all semantic conflicts in policies; potential conflicts require source and scope review.
- Unsupported or ambiguous scenario facts remain Unknown. No final eligibility guarantee.
- Generic safe error messages handle malformed PDFs and common failure classes, without printing secrets. There is no external API call in this edition.
- Source matching confirms quotation presence only. Image-only PDFs need OCR.
- The 15 Python tests and syntax compilation passed in the build environment; the full Streamlit UI could not be launched there because Streamlit/PyVis were not installed. Test locally before committing.
- Existing graph and styling files from Phase 5/6 are needed; this archive changes only the files listed inside.

## Commit after testing

    git add app.py requirements.txt core/schemas.py core/pdf_processor.py core/rule_extractor.py core/decision_engine.py core/reliability.py core/conflict_engine.py core/demo.py tests/test_reliability.py PHASE7_README.md
    git diff --cached --stat
    git commit -m "feat: add local demo, policy conflict checks and reliability tests"
    git push origin main

Do not stage private .env files or keys. The previous phase's API-specific files are no longer imported by this version.
