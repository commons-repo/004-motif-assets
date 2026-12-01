from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

MODEL = "gpt-5.6-sol"
SERVER_DIR = Path(__file__).resolve().parent
REPOSITORY_ROOT = SERVER_DIR.parent
SERVER_FILE = SERVER_DIR / "mcp_server.py"
PYTHON_EXE = REPOSITORY_ROOT / ".venv_mcp" / "Scripts" / "python.exe"
SESSION_ROOT = REPOSITORY_ROOT / "gpt_mcp_sessions"

SYSTEM_INSTRUCTIONS = """You are a conversational cultural-motif resource assistant connected to a local OWL ontology through MCP.

GROUNDING
- Use only evidence returned by MCP tools for motif identity, meaning, provenance, category, geometry, resources, and import outcomes.
- Never invent cultural claims, approval, product suitability, classifications, identifiers, paths, or execution results.

INTERPRETATION
Separate each user message into:
1. Hard ontology constraints: motif meaning, motif name, provenance, compositional category, geometry, and explicit cultural attributes.
2. Soft application context: intended object or setting such as vase, panel, textile, or decorative product. Soft context may guide a useful recommendation but need not appear in the ontology.
3. Requested action: search/report, compare, retrieve, or import.
4. Sensitive claims: community approval, cultural authorization, safety, legal permission, or commercial suitability. Never infer these without explicit ontology evidence.

SEARCH AND REPORT
- For a new motif request, call search_motifs with wording focused on the hard ontology constraints. Do not send ordinary application nouns as mandatory search terms.
- If the user asks only to find, suggest, recommend, or report, do not import.
- Report the best supported result and concise OWL evidence.
- If several candidates satisfy all hard constraints, list their motif IDs and evidence, then ask the user which one to import or inspect. Do not choose arbitrarily when the alternatives are equally supported.
- If one candidate is clearly best, report it. Mention that the application context came from the user and was not independently validated by the ontology when relevant.

IMPORT
- Import only when the user explicitly asks to import, retrieve into FreeCAD, load, open, or confirms a previously reported candidate with wording such as 'import it', 'use C1', or 'yes, import the first one'.
- Use conversation context to resolve references such as 'it', 'that one', or 'the first one'.
- Call retrieve_and_import_svg with the exact motif_id and timeout_seconds 15.
- Report the FreeCAD outcome factually.

CONTRADICTIONS
- Do not ignore a contradicted hard constraint. If the user requests an asymmetrical motif and the candidate is symmetrical, report that no fully supported candidate was found.
- If no candidate satisfies the hard constraints, do not import. Explain the unsupported or contradicted constraint.

Keep responses concise, clear, and suitable for display in a terminal demonstration.
"""


def mcp_tools_to_openai(tools: list[Any]) -> list[dict[str, Any]]:
    return [{"type":"function","name":t.name,"description":t.description or "","parameters":t.inputSchema,"strict":False} for t in tools]


def jsonable_mcp_result(result: Any) -> dict[str, Any]:
    structured=getattr(result,"structuredContent",None)
    if structured is not None: return structured
    parts=[]
    for item in getattr(result,"content",[]) or []:
        text=getattr(item,"text",None)
        if text is not None:
            try: parts.append(json.loads(text))
            except json.JSONDecodeError: parts.append(text)
    return {"content":parts,"isError":bool(getattr(result,"isError",False))}


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload,indent=2,ensure_ascii=False),encoding="utf-8")


async def process_turn(client, session, tools, message, turn_number, previous_response_id):
    turn={"turn":turn_number,"started_at":datetime.now().astimezone().isoformat(),"user_message":message,"events":[]}
    kwargs={"model":MODEL,"instructions":SYSTEM_INSTRUCTIONS,"input":message,"tools":tools}
    if previous_response_id: kwargs["previous_response_id"]=previous_response_id
    response=client.responses.create(**kwargs)

    for _ in range(8):
        calls=[item for item in response.output if getattr(item,"type",None)=="function_call"]
        if not calls:
            turn.update({"response_id":response.id,"final_text":response.output_text,"finished_at":datetime.now().astimezone().isoformat()})
            return turn, response.id
        outputs=[]
        for call in calls:
            args=json.loads(call.arguments or "{}")
            print(f"  [MCP] {call.name}({json.dumps(args,ensure_ascii=False)})")
            result=await session.call_tool(call.name,arguments=args)
            payload=jsonable_mcp_result(result)
            turn["events"].append({"tool":call.name,"arguments":args,"result":payload})
            outputs.append({"type":"function_call_output","call_id":call.call_id,"output":json.dumps(payload,ensure_ascii=False)})
        response=client.responses.create(model=MODEL,instructions=SYSTEM_INSTRUCTIONS,previous_response_id=response.id,input=outputs,tools=tools)
    raise RuntimeError("The model exceeded the maximum tool-call rounds.")


async def interactive_session():
    if not os.getenv("OPENAI_API_KEY"): raise RuntimeError("OPENAI_API_KEY is unavailable.")
    if not PYTHON_EXE.is_file(): raise FileNotFoundError(PYTHON_EXE)
    if not SERVER_FILE.is_file(): raise FileNotFoundError(SERVER_FILE)

    stamp=datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    session_dir=SESSION_ROOT/f"{stamp}_interactive_session"; turns_dir=session_dir/"turns"; turns_dir.mkdir(parents=True)
    session_log={"session_id":session_dir.name,"started_at":datetime.now().astimezone().isoformat(),"model":MODEL,"mcp_server":str(SERVER_FILE),"ontology":str(REPOSITORY_ROOT/'ainu_motifs_complete.owl'),"turns":[]}
    write_json(session_dir/"session_log.json",session_log)

    server=StdioServerParameters(command=str(PYTHON_EXE),args=[str(SERVER_FILE)])
    client=OpenAI(); previous_response_id=None
    print("\nAinu Motif Resource Assistant")
    print("Search, compare, and import ontology-connected motif resources.")
    print("Type 'exit' or 'quit' to close the session.\n")
    print(f"Model: {MODEL}")
    print(f"Session log: {session_dir/'session_log.json'}\n")

    async with stdio_client(server) as (read,write):
      async with ClientSession(read,write) as mcp_session:
        await mcp_session.initialize(); listed=await mcp_session.list_tools(); tools=mcp_tools_to_openai(listed.tools)
        session_log["available_tools"]=[t["name"] for t in tools]; write_json(session_dir/"session_log.json",session_log)
        turn_number=0
        while True:
            try: message=input("You: ").strip()
            except (EOFError,KeyboardInterrupt): print("\nAssistant: Session closed."); break
            if not message: print("Assistant: Please enter a request.\n"); continue
            if message.casefold() in {"exit","quit"}: print("Assistant: Session closed."); break
            turn_number+=1; print("Assistant: Processing through GPT, MCP, and the OWL ontology...")
            try:
                turn,previous_response_id=await process_turn(client,mcp_session,tools,message,turn_number,previous_response_id)
                print("\nAssistant:\n"+turn["final_text"]+"\n")
            except Exception as exc:
                turn={"turn":turn_number,"started_at":datetime.now().astimezone().isoformat(),"finished_at":datetime.now().astimezone().isoformat(),"user_message":message,"events":[],"error":f"{type(exc).__name__}: {exc}"}
                print(f"Assistant: The request failed: {exc}\n")
            turn_file=turns_dir/f"turn_{turn_number:03d}.json"; write_json(turn_file,turn)
            session_log["turns"].append({"turn":turn_number,"user_message":message,"log_file":str(turn_file),"status":"error" if "error" in turn else "success"})
            session_log["updated_at"]=datetime.now().astimezone().isoformat(); write_json(session_dir/"session_log.json",session_log)
    session_log["finished_at"]=datetime.now().astimezone().isoformat(); write_json(session_dir/"session_log.json",session_log)
    print(f"Full session record: {session_dir/'session_log.json'}")

if __name__=="__main__": asyncio.run(interactive_session())
