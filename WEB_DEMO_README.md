# Phase 8: browser-hosted demo

This browser version is an independent JavaScript port of the supported Phase 7 local checks. The original Streamlit Python project remains unchanged. The demo uses built-in examples or pasted text, structured scenario inputs, source quotes, conflict checks, a simplified evidence connection view and JSON reports. No external model or paid service is needed. It does not extract PDFs; use the local Python application for PDF extraction and interactive PyVis graphs.

1. Copy the ZIP contents into the root of the existing niyamlens-ai repo.
2. Check the demo locally: `python -m http.server 8000 --bind 127.0.0.1 --directory docs`; open http://127.0.0.1:8000 and load a sample.
3. Verify the conflicting example displays 2 potential conflicts. Test the decision simulator and download a JSON report.
4. Stop the local server with Ctrl+C. Commit docs, tests/test_web_demo.mjs and WEB_DEMO_README.md only. Push to the existing GitHub repo.
5. In repository Settings > Pages, choose Deploy from a branch, main, /docs, then Save.
6. Check the live URL from Pages settings in a private browser window before submission.

The source engine passed 10 automated assertions with Node.js. JavaScript syntax verification passed. Browser launch was unavailable in the build environment; local and public UI verification is required. No public link has been deployed yet.
