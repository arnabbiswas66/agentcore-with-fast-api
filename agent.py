from fastapi import FastAPI
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
import uvicorn
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Dict, Any
from datetime import datetime
from fastapi import HTTPException
import os
load_dotenv()
app = FastAPI()
model = ChatOpenAI(model="gpt-4o-mini")
agent = create_agent(model=model, tools=[])

@app.get("/")
def read_root():
    
    result =  agent.invoke(
    {"messages": [{"role": "user", "content": "what is Agentic Framework"}]}
    )
    message = result["messages"][-1].content    
    return {"message": message}


class InvocationRequest(BaseModel):
    input: Dict[str, Any]

class InvocationResponse(BaseModel):
    output: Dict[str, Any]

@app.post("/invocations", response_model=InvocationResponse)
async def invoke_agent(request: InvocationRequest):
    try:
        user_message = request.input.get("prompt", "")
        if not user_message:
            raise HTTPException(
                status_code=400, 
                detail="No prompt found in input. Please provide a 'prompt' key in the input."
            )

        result =  agent.invoke(
        {"messages": [{"role": "user", "content": user_message}]}
        )
        message = result["messages"][-1].content    
        response = {
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        }
        print(response)
        return InvocationResponse(output=response)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent processing failed: {str(e)}")

@app.get("/ping")
async def ping():
    return {"status": "Healthy"}



if __name__ == "__main__":
    uvicorn.run("agent:app", host="0.0.0.0", port=8000, reload=True)
