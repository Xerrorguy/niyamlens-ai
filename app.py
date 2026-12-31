import json
import hashlib
from collections import Counter

import streamlit as st

from core.pdf_processor import extract_pdf_text
from core.rule_extractor import extract_rules
from core.decision_engine import simulate_decision
from core.reliability import evidence_matches, friendly_error
from core.conflict_engine import detect_conflicts
from core.demo import DEMOS, demo_pages, demo_pdf
from core.graph_dashboard import show_graph_dashboard
from core.ui import apply_styles, render_brand, render_hero, feature_card, section_header, rule_tag

st.set_page_config(page_title="NiyamLens AI", page_icon="🔍", layout="wide")
apply_styles()

PAGES = ["Overview","Documents","Rule Explorer","Evidence Inspector",
         "Decision Simulator","Conflict Detector","Evidence Graph","Reports"]
DEFAULTS = dict(navigation="Overview", pages=[], doc_name=None, doc_id=None,
                analysis=None, decision=None, scenario="", upload_version=0)

for key,value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key]=value

def navigate(page):
    st.session_state.navigation=page

def clear_analysis():
    st.session_state.analysis=None
    st.session_state.decision=None
    st.session_state.scenario=""
    st.session_state.pop("scenario_editor",None)

def reset():
    clear_analysis()
    st.session_state.pages=[]
    st.session_state.doc_name=None
    st.session_state.doc_id=None
    st.session_state.upload_version+=1
    navigate("Overview")

def load_document(pages,name,identity):
    clear_analysis()
    st.session_state.pages=pages
    st.session_state.doc_name=name
    st.session_state.doc_id=identity

def analyze():
    st.session_state.analysis=None
    st.session_state.decision=None
    with st.spinner("Extracting and verifying rule candidates..."):
        st.session_state.analysis=extract_rules(st.session_state.pages,st.session_state.doc_name)

def active_decision():
    d=st.session_state.decision
    return d if d and d["scenario"]==st.session_state.scenario else None

def download(data,filename,label):
    st.download_button(label,json.dumps(data,indent=2,ensure_ascii=False),
                       file_name=filename,mime="application/json",use_container_width=True)

def status(text):
    if text in {"Satisfied","Assessed Conditions Satisfied"}: st.success(text)
    elif text in {"Violated","Rule Conflict Detected"}: st.error(text)
    elif text in {"Unknown","More Information Required"}: st.warning(text)
    else: st.info(text)

with st.sidebar:
    render_brand()
    st.caption("OFFLINE • LOCAL PROCESSING")
    page=st.radio("Navigation",PAGES,key="navigation",label_visibility="collapsed")
    st.divider()
    if st.session_state.doc_name:
        st.caption(st.session_state.doc_name)
        st.success("Document loaded")
    else:
        st.info("No active document")
    if st.session_state.analysis is not None:
        st.success("Analysis available")
    st.button("Reset workspace",on_click=reset,use_container_width=True)
    st.caption("Version 1.1 · Reliability edition")

analysis=st.session_state.analysis
pages=st.session_state.pages
rules=analysis.rules if analysis else []
conflicts=detect_conflicts(rules)

if page=="Overview":
    render_hero()
    if analysis is None:
        st.subheader("Try NiyamLens without an API or PDF upload")
        cols=st.columns(3)
        for col,feature in zip(cols,[
            ("📄","Built-in samples","Start with a realistic rulebook."),
            ("🔎","Conflict detection","Find incompatible explicit constraints."),
            ("⚡","Decision checks","Evaluate supported scenario facts.")
        ]):
            with col: feature_card(*feature)
        st.button("Open document workspace",type="primary",on_click=navigate,args=("Documents",))
    else:
        cols=st.columns(4)
        cols[0].metric("Rule candidates",len(rules))
        cols[1].metric("Evidence matched",sum(evidence_matches(r,pages) for r in rules))
        cols[2].metric("Conflict candidates",len(conflicts))
        cols[3].metric("Source pages",len(pages))
        st.subheader(analysis.document_title)
        st.write(analysis.summary)
        if rules:
            counts=Counter(r.category for r in rules)
            st.bar_chart([{"Category":k,"Rules":v} for k,v in counts.items()],x="Category",y="Rules",color="#818CF8")
        cols=st.columns(3)
        for c,p in zip(cols,["Rule Explorer","Conflict Detector","Decision Simulator"]):
            c.button(p,on_click=navigate,args=(p,),use_container_width=True)
        if active_decision(): status(active_decision()["overall_status"])

elif page=="Documents":
    section_header("DOCUMENT WORKSPACE","Load a document","Choose a built-in sample or upload a text-based PDF.")
    with st.container(border=True):
        sample=st.selectbox("Built-in sample",list(DEMOS))
        left,right=st.columns(2)
        if left.button("Load and analyse sample",type="primary",use_container_width=True):
            try:
                load_document(demo_pages(sample),sample,"demo:"+sample)
                st.session_state.upload_version+=1
                analyze()
                st.rerun()
            except Exception as e: st.error(friendly_error(e))
        right.download_button("Download sample PDF",demo_pdf(sample),
                              "NiyamLens_Sample.pdf","application/pdf",use_container_width=True)
        st.caption("Samples are unofficial or fictional; sample evidence uses the displayed source pages.")
    uploaded=st.file_uploader("Upload another PDF (limit: 20 MB)",type=["pdf"],
                              key=f"upload_{st.session_state.upload_version}")
    if uploaded is not None:
        data=uploaded.getvalue()
        identity=hashlib.sha256(data).hexdigest()
        if identity!=st.session_state.doc_id:
            try:
                parsed=extract_pdf_text(data)
                load_document(parsed,uploaded.name,identity)
                st.rerun()
            except Exception as e:
                if st.session_state.doc_id is not None:
                    clear_analysis()
                    st.session_state.pages=[]
                    st.session_state.doc_name=None
                    st.session_state.doc_id=None
                st.error(friendly_error(e))
    if st.session_state.doc_id:
        pages=st.session_state.pages
        st.subheader(st.session_state.doc_name)
        a,b=st.columns(2)
        a.metric("Pages",len(pages))
        b.metric("Words",sum(len(p["text"].split()) for p in pages))
        if st.button("Extract and verify rules",type="primary",use_container_width=True):
            try:
                analyze()
                st.rerun()
            except Exception as e: st.error(friendly_error(e))
        if st.session_state.analysis:
            st.success(f"Analysis ready: {len(st.session_state.analysis.rules)} candidates.")
            st.button("Open dashboard",on_click=navigate,args=("Overview",))
        for p in pages:
            with st.expander(f"Original page {p['page']}"): st.text(p["text"])
    st.caption("Extraction and supported scenario checks happen locally. Scanned PDFs and complex prose require manual review.")

elif analysis is None:
    st.info("Load and analyse a document to unlock this section.")
    st.button("Open documents",type="primary",on_click=navigate,args=("Documents",))

elif page=="Rule Explorer":
    section_header("RULE EXPLORER","Explore structured rules")
    a,b=st.columns([2,1])
    search=a.text_input("Search rules")
    category=b.selectbox("Category",["All"]+sorted({r.category for r in rules}))
    filtered=[r for r in rules if (category=="All" or r.category==category)
              and search.casefold() in (r.title+" "+r.evidence).casefold()]
    st.caption(f"{len(filtered)} of {len(rules)} candidates")
    for r in filtered:
        with st.container(border=True):
            rule_tag(r.rule_id,r.category)
            st.subheader(r.title)
            st.write(r.description)
            if r.constraint: st.json(r.constraint.model_dump(exclude_none=True))
            else: st.info("Manual interpretation required.")
            with st.expander(f"Evidence · Page {r.source_page}"):
                st.text(r.evidence)
                st.caption("Source quote matched" if evidence_matches(r,pages) else "Review source")
    if not filtered: st.info("No matching rules.")

elif page=="Evidence Inspector":
    section_header("EVIDENCE","Inspect original evidence")
    if rules:
        idx=st.selectbox("Rule",range(len(rules)),format_func=lambda i: rules[i].rule_id+" — "+rules[i].title)
        rule=rules[idx]
        left,right=st.columns(2)
        with left:
            st.subheader("Evidence")
            st.text(rule.evidence)
            if evidence_matches(rule,pages): st.success("Quotation matched")
            else: st.warning("Quotation not found")
        with right:
            st.subheader(f"Original PDF page {rule.source_page}")
            st.text(next((p["text"] for p in pages if p["page"]==rule.source_page),"Unavailable"))
    else: st.info("No source evidence to inspect.")

elif page=="Decision Simulator":
    section_header("WHAT-IF CHECKS","Decision Simulator","Enter explicit facts. Unrecognized or conditional rules remain Unknown.")
    def sync_scenario():
        st.session_state.scenario=st.session_state.scenario_editor
    scenario=st.text_area("Scenario",value=st.session_state.scenario,key="scenario_editor",on_change=sync_scenario,
                          max_chars=5000,height=150,placeholder="We are a team of 5 members using an old GitHub repository. We have a previously developed project.")
    st.session_state.scenario=scenario
    if st.button("Evaluate scenario",type="primary",disabled=not rules):
        st.session_state.decision=None
        try: st.session_state.decision=simulate_decision(scenario,rules)
        except Exception as e: st.error(friendly_error(e))
    decision=active_decision()
    if decision:
        status(decision["overall_status"])
        st.write(decision["summary"])
        counts=Counter(a["status"] for a in decision["assessments"])
        labels=["Satisfied","Violated","Unknown","Not Applicable"]
        for c,label in zip(st.columns(4),labels): c.metric(label,counts[label])
        unknown=[(a["rule_id"],m) for a in decision["assessments"] for m in a["missing_information"]]
        if unknown:
            st.subheader("Missing information / review")
            for rid,m in unknown: st.write(f"{rid}: {m}")
        choice=st.selectbox("Filter status",["All"]+labels)
        for a in decision["assessments"]:
            if choice!="All" and choice!=a["status"]: continue
            with st.container(border=True):
                rule_tag(a["rule_id"],a["category"])
                st.subheader(a["rule_title"])
                status(a["status"])
                st.write(a["reasoning"])
                st.write(a["suggested_action"])
                with st.expander(f"Evidence · Page {a['source_page']}"): st.text(a["evidence"])
        download(decision,"niyamlens_decision.json","Download decision report")
    elif st.session_state.decision: st.info("Scenario changed. Evaluate again.")
    st.caption("Supported facts: team size, page count, word count, attendance percentage, explicit new/old repository or project. Not an official eligibility decision.")

elif page=="Conflict Detector":
    section_header("POLICY CONSISTENCY","Conflict Detector","Check incompatible explicit constraints on the same subject.")
    st.metric("Potential conflicts",len(conflicts))
    if not conflicts:
        st.info("No supported conflicts detected. That does not mean the policy is conflict-free.")
    for finding in conflicts:
        with st.container(border=True):
            st.error("Potential conflict: "+finding["subject"])
            st.write(finding["reason"])
            for rid,source in zip(finding["rule_ids"],finding["sources"]):
                st.markdown(f"**{rid} · Page {source['page']}**")
                st.text(source["quote"])
            st.caption("Verify exceptions, scope, precedence, and document version before resolving.")
    download(conflicts,"niyamlens_conflicts.json","Download conflict report")

elif page=="Evidence Graph":
    try: show_graph_dashboard(analysis=analysis,decision=active_decision())
    except Exception as e: st.error(friendly_error(e))

elif page=="Reports":
    section_header("EXPORT","Intelligence reports")
    report=analysis.model_dump(mode="json")
    for r,model in zip(report["rules"],rules): r["evidence_matched"]=evidence_matches(model,pages)
    download(report,"niyamlens_analysis.json","Download analysis")
    download(conflicts,"niyamlens_conflicts.json","Download conflicts")
    if active_decision():
        download(active_decision(),"niyamlens_decision.json","Download decision")
    combined={"version":"1.1","mode":"offline","document":st.session_state.doc_name,
              "analysis":report,"conflicts":conflicts,"decision":active_decision(),
              "disclaimer":"Local heuristic extraction and limited deterministic checks. Human review required."}
    download(combined,"niyamlens_complete_report.json","Download complete report")
    with st.expander("Preview report"): st.json(combined)

st.divider()
st.caption("NiyamLens · Local reliability edition · Evidence matching is not proof of correct interpretation.")
