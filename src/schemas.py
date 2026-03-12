from pydantic import BaseModel,Field
from typing import Literal,TypedDict,List,Annotated,Optional
import operator

class Task(BaseModel):
    id: int
    title: str
    goal: str = Field(..., description="One sentence describing what the reader should understand.")
    subpoints: List[str] = Field(..., min_length=3, max_length=6, description="3 to 6 concrete subpoints to cover.")
    target_words: int = Field(..., description="Target word count (300-500).")
    requires_research: bool = False


class Plan(BaseModel):
    doc_title:str
    audience: str = Field(..., description="Target audience for this document.")
    tone: str = Field(..., description="Writing tone (e.g., professional, academic, technical).")
    output_format: Literal["docx", "pdf", "both","txt"] = Field(..., description="The file format the user requested.")
    tasks:List[Task]

class EvidenceItem(BaseModel):
    title: str
    url: str
    snippet: Optional[str] = None

class EvidencePack(BaseModel):
    evidence: List[EvidenceItem] = Field(default_factory=list)

class RouterDecision(BaseModel):
    needs_research: bool
    queries: List[str] = Field(default_factory=list)

class State(TypedDict):
    topic:str
    needs_research: bool
    queries: List[str]
    evidence: List[EvidenceItem]
    plan: Optional[Plan]
    sections: Annotated[List[tuple[int, str]], operator.add] 
    merged_md: str
    final_text: str
    output_file: str