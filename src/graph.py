from langgraph.graph import START,END,StateGraph
from src.nodes import router_node,research,orchestrator,worker,generate_and_build_docx,generate_txt_file,generate_and_build_pdf,merge_content,n_worker_excution
from src.schemas import State

def route_after_route(state:State):
    if state.get("needs_research", False):
        return "research"
    else :
        return "orchestrator"

def route_to_builder(state: State):
    choice = state["plan"].output_format
    if "txt" in choice:
        return "generate_txt_file"
    elif "pdf" in choice or "both" in choice:
        return "generate_and_build_pdf"
    elif "docx" in choice:
        return "generate_and_build_docx"
    else:
        return "generate_and_build_docx"


graph=StateGraph(State)
graph.add_node("orchestrator",orchestrator)
graph.add_node("research",research)
graph.add_node("router_node",router_node)
graph.add_node("worker",worker)
graph.add_node("merge_content", merge_content)
graph.add_node("generate_and_build_docx", generate_and_build_docx)
graph.add_node("generate_txt_file",generate_txt_file)
graph.add_node("generate_and_build_pdf",generate_and_build_pdf )


graph.add_edge(START,"router_node")
graph.add_conditional_edges("router_node",route_after_route,{"orchestrator":"orchestrator","research":"research"})
graph.add_edge("research","orchestrator")
graph.add_conditional_edges("orchestrator",n_worker_excution,["worker"])
graph.add_edge("worker", "merge_content")
graph.add_conditional_edges("merge_content",route_to_builder,{"generate_and_build_docx":"generate_and_build_docx","generate_and_build_pdf":"generate_and_build_pdf","generate_txt_file":"generate_txt_file"})
graph.add_edge("generate_and_build_docx", END)
graph.add_edge("generate_and_build_pdf", END)
graph.add_edge("generate_txt_file", END)


workflow=graph.compile()
# workflow

