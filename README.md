# NiyamLens

**Complex rules. Clear decisions.**

An evidence-grounded policy intelligence prototype that transforms explicit document rules into structured records, evaluates supported scenarios, and flags potentially incompatible requirements.

**Built for:** Secret Santa Hackathon 2026 · Open Innovation · Solo project

[**Try the live demo**](https://xerrorguy.github.io/niyamlens-ai/) · [Source repository](https://github.com/Xerrorguy/niyamlens-ai)

## The problem

Eligibility notices, rulebooks, and policy documents often contain multiple requirements, restrictions, exceptions, and deadlines. Finding the right clause is only the first challenge: users also need to know whether a specific situation meets the rules, what information is missing, and whether two requirements are mutually incompatible.

NiyamLens combines source-linked rule extraction with conservative, explainable checks. Its goal is to help users inspect a policy rather than blindly trust a generated answer.

## What works in v1.1

- **Document processing:** extract text from text-based PDFs in the local Python application, or analyse pasted text in the browser.
- **Rule explorer:** turn explicit rule sentences into structured candidates and categories.
- **Evidence inspector:** preserve source page numbers and quotations for inspection.
- **Decision simulator:** assess supported scenario facts as Satisfied, Violated, or Unknown.
- **Conflict detector:** find incompatible explicit numeric bounds or supported categorical conditions on the same subject.
- **Built-in demos:** try unofficial sample rules and fictional conflicting or conditional policies.
- **Evidence visualization:** interactive PyVis network in the Python app; linked-card evidence view in the browser demo.
- **Reports:** export structured analysis, assessments, and conflicts as JSON.
- **Local processing:** current rule extraction and scenario checks do not require an external model, AI API key, or paid inference service.

## Two editions, one project

| Capability | Live browser demo | Local Python app |
| --- | --- | --- |
| Access | GitHub Pages | Run Streamlit locally |
| Input | Pasted text / built-in samples | Text-based PDF / built-in samples |
| Rule extraction | JavaScript heuristics | Python heuristics |
| Scenario evaluation | Structured fact inputs | Supported natural-language facts |
| Source references | Page sections and quotes | PDF pages and quotes |
| Conflict checks | Supported explicit constraints | Supported explicit constraints |
| Evidence visualization | Linked-card graph | Interactive PyVis network |
| JSON reports | Yes | Yes |

The editions run independently. The browser app is not a hosted Streamlit server. Earlier model-backed prototype files may remain in the repository; they are not called by the v1.1 workflow.

## Architecture

![NiyamLens architecture: independent local Python and browser workflows with source-linked rules, supported deterministic checks, and reports](assets/architecture.png)

### How the decision and conflict engines work

1. Normalize text while retaining its source page or text-section boundaries.
2. Identify explicit rule candidates and extract supported numeric or categorical constraints.
3. Attach the original supporting quotation and source page to each candidate.
4. Compare explicit scenario facts against each supported constraint. Missing or unsupported information is marked **Unknown**.
5. Compare extracted unconditional constraints on the same subject and flag potentially empty intersections.
6. Return assessments and conflict candidates linked to the original evidence.

For example, if one rule requires a team of **at least 4** members and another requires **at most 3**, the supported numeric ranges cannot overlap. NiyamLens displays both clauses and source pages so the user can verify the conflict.

## Quick start

### Live demo

Open [NiyamLens](https://xerrorguy.github.io/niyamlens-ai/), select **Documents**, and try one of the built-in samples. The fictional conflicting-policy demo is designed to produce two candidate conflicts.

### Run the full Python application

Requirements: Python 3.12 recommended, Git, and pip.

```bash
git clone https://github.com/Xerrorguy/niyamlens-ai.git
cd niyamlens-ai
python -m venv .venv
```

Activate the environment:

```text
Windows Command Prompt: .venv\Scripts\activate.bat
macOS/Linux: source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Visit `http://localhost:8501`. The local app does not need any API key.

### Run the browser edition locally

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Visit `http://localhost:8000`.

## Reliability and reproducible checks

```bash
python -m unittest discover -s tests -v
```

The Phase 7 development run passed **15 Python unit tests**, covering malformed PDFs, source evidence matching, explicit violations, missing facts, contradictory bounds, conditional cases, and safe error messages.

If Node.js is installed, run the independent browser engine checks:

```bash
node tests/test_web_demo.mjs
```

The browser engine passed **10 automated assertions** during development. These are functional test counts, not model accuracy, production-scale validation, or a guarantee of complete policy understanding.

## Technology stack

| Component | Technology |
| --- | --- |
| Local interface | Streamlit |
| PDF processing | PyMuPDF |
| Data validation | Pydantic |
| Local evaluation | Python, standard-library regular expressions |
| Interactive local graph | NetworkX and PyVis |
| Web interface | HTML, CSS, JavaScript |
| Public hosting | GitHub Pages |
| Automated testing | Python unittest and Node.js assert |

## Key source files

```text
niyamlens-ai/
├── app.py                       # Local Streamlit entry point
├── requirements.txt
├── core/
│   ├── pdf_processor.py          # PDF page extraction
│   ├── rule_extractor.py         # Rule candidates and constraints
│   ├── schemas.py                # Typed rule records
│   ├── decision_engine.py        # Supported scenario assessment
│   ├── conflict_engine.py        # Incompatible constraint detection
│   ├── reliability.py            # Source matching and safe errors
│   ├── demo.py                   # Built-in sample documents
│   ├── evidence_graph.py         # Local evidence graph construction
│   ├── graph_dashboard.py        # Graph controls and visualizations
│   └── ui.py                     # Local styling and UI helpers
├── docs/
│   ├── index.html                # Public browser demo
│   ├── app.mjs                    # Browser UI
│   ├── engine.mjs                 # Independent local browser checks
│   └── style.css
├── tests/
│   ├── test_reliability.py
│   └── test_web_demo.mjs
└── assets/
    └── architecture.png
```

## Scope and limitations

- Current extraction is heuristic, not full natural-language or legal reasoning. Supported subjects include team size, page count, word count, attendance percentage, and certain new/old project or repository requirements.
- Conditional clauses and complex prose may need manual interpretation. Unknown means insufficient information or unsupported logic; it does not prove a rule is satisfied.
- Conflict candidates are limited to supported extracted constraints. Check scope, conditions, precedence, exceptions, and document version before deciding that a policy is contradictory.
- Matching quotations confirms source-text presence, not interpretation accuracy. Missing a conflict does not prove a policy is conflict-free.
- Scanned PDFs need OCR, which is not implemented in this edition. The public demo accepts pasted text, not PDFs.
- The sample Secret Santa rules are unofficial and used for demonstration. This is educational decision support, not official eligibility advice.
- Use public or fictional documents. Never commit private keys, personal data, or confidential documents.

## Future work

- Broader rule vocabularies and exception handling.
- OCR and multilingual text support.
- Semantic evidence validation and independently benchmarked extraction.
- More expressive constraint solving and policy version comparison.

---

**NiyamLens | From documents to decisions**
