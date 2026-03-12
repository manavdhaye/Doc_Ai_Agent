from langgraph.types import Send
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_tavily import TavilySearch

from src.config import model,gemini_model
from src.schemas import Plan,Task,EvidenceItem,EvidencePack,RouterDecision,State
from src.prompts import ROUTER_SYSTEM,RESEARCH_SYSTEM,ORCH_SYSTEM,WORKER_SYSTEM
from src.tools import docx_file,convert_docx_pdf_,build_txt_file
import time

def router_node(state:State):
    router_decison=gemini_model.with_structured_output(RouterDecision)
    result=router_decison.invoke(
        [
            SystemMessage(content=ROUTER_SYSTEM),
            HumanMessage(content=f"Topic: {state['topic']}")
        ]
    )
    return {"needs_research":result.needs_research,"queries":result.queries}


def route_after_route(state:State):
    if state.get("needs_research", False):
        return "research"
    else :
        return "orchestrator"
    

def orchestrator(state:State)->dict:
    planner=gemini_model.with_structured_output(Plan)
    evidence=state.get("evidence", [])
    answer=planner.invoke([
        SystemMessage(content=ORCH_SYSTEM),
        HumanMessage(content=f"Topic: {state['topic']}\nEvidence available: {[e.model_dump() for e in evidence]}")
    ])
    return {"plan":answer}


def research(state: State) -> dict:
    print("--- RESEARCHING ---")
    queries = state.get("queries", [])
    tool = TavilySearch(max_results=3)
    
    raw_results = []
    for q in queries:
        raw_results.extend(tool.invoke({"query": q}))
        
    if not raw_results:
        return {"evidence": []}
        
    structured_llm = gemini_model.with_structured_output(EvidencePack)
    processed = structured_llm.invoke([
        SystemMessage(content=RESEARCH_SYSTEM),
        HumanMessage(content=f"Raw Results: {raw_results}")
    ])
    
    # Deduplicate by URL
    dedup = {e.url: e for e in processed.evidence if e.url}
    return {"evidence": list(dedup.values())}


def n_worker_excution(state:State):
    tasklist=[]
    for task in state["plan"].tasks:
        tasklist.append(Send("worker",{"task":task.model_dump(),"topic":state["topic"],"plan":state["plan"].model_dump(),"evidence": [e.model_dump() for e in state.get("evidence", [])]}))
    return tasklist

def worker(payload:dict)->dict:
    topic=payload["topic"]
    plan=Plan(**payload["plan"])
    task=Task(**payload["task"])
    evidence=[EvidenceItem(**e) for e in payload.get("evidence", [])]
    print(f"    -> Writing section: {task.title}")

    doc_title=plan.doc_title
    subpoint_text="\n- " + "\n- ".join(task.subpoints)
    evidence_text = "\n".join([f"- {e.title}: {e.url} ({e.snippet})" for e in evidence]) if evidence else "None"

    section_wise=model.invoke(
        [
            SystemMessage(content=WORKER_SYSTEM),
            HumanMessage(content=f"""
            Document Title: {plan.doc_title}
            Tone: {plan.tone}
            Section: {task.title}
            Goal: {task.goal}
            Subpoints: {subpoint_text}
            Available Evidence: {evidence_text}
            Available Evidence: {evidence_text}
            CRITICAL INSTRUCTION: You MUST write at least {task.target_words} words. 
            You MUST include a Markdown Table in your response to compare data or list features.
            Write in a highly authoritative, premium corporate tone."""
                         )
        ]
    ).content.strip()

    return {"sections": [(task.id, section_wise)]}

def merge_content(state: State) -> dict:
    plan = state["plan"]
    ordered_sections = [md for _, md in sorted(state["sections"], key=lambda x: x[0])]
    body = "\n\n".join(ordered_sections).strip()
    return {"merged_md": f"# {plan.doc_title}\n\n{body}\n"}


def generate_and_build_pdf(state: State) -> dict:
    print("--- BUILDING PREMIUM GAMMA-STYLE DOCX ---")
    plan = state["plan"]
    md = state["merged_md"]
    filename=docx_file(plan,md)
    try:
        print("--- CONVERTING TO PDF ---")
        pdf_filename = f"{filename}.pdf"
        convert_docx_pdf_(filename, pdf_filename)
        print(f"✅ SUCCESS! PDF version saved as: {pdf_filename}")
        return {"final_text": md,"output_file": pdf_filename}
    except Exception as e:
        print(f"❌ PDF Conversion failed: {e}")
        return {"final_text": md,"output_file": filename}


def generate_and_build_docx(state: State) -> dict:
    print("--- BUILDING PREMIUM GAMMA-STYLE DOCX ---")
    plan = state["plan"]
    md = state["merged_md"]
    filename=docx_file(plan,md)
    return {"final_text": md,"output_file": filename}

def generate_txt_file(state: State) -> dict:
    print("--- GENERATING PLAIN TEXT FILE ---")
    # plan = state["plan"]
    # md_content = state["merged_md"]
    filename=build_txt_file(state["plan"],state["merged_md"])
    return {"final_text": state["merged_md"],"output_file": filename}

