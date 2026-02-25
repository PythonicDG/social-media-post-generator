from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

load_dotenv()

app = FastAPI(title="Social Post Generator")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

api_key = os.getenv("GROQ_API_KEY")
print(f"Debug: Loaded API Key starts with: {api_key[:10] if api_key else 'None'}")
if not api_key:
    print("Warning: GROQ_API_KEY not found in environment variables.")

llm = ChatGroq(
    temperature=0.7,
    model="llama-3.1-8b-instant",
    api_key=api_key
)

import json
from langchain_core.output_parsers import StrOutputParser

parser = StrOutputParser()

template_string = """
You are a creative digital marketing expert.

Your task is to convert technical product specifications into engaging, platform-specific social media posts.

Product Specs:
{product_specs}

Target Audience:
{target_audience}

Brand Tone:
{brand_tone}

Create:
1. LinkedIn Post (professional, value-driven, use relevant hashtags)
2. Twitter Post (short, catchy, punchy, use emojis and hashtags)
3. Instagram Post (emotional, lifestyle-focused, use aesthetic emojis and hashtags)
4. Product Tagline (short, memorable)

IMPORTANT: Your response must be a valid JSON object only. Do not include any intro, outro, or conversation. 
Follow this exact structure:
{{
    "linkedin": "content here",
    "twitter": "content here",
    "instagram": "content here",
    "tagline": "content here"
}}
"""

prompt = PromptTemplate(
    template=template_string,
    input_variables=["product_specs", "target_audience", "brand_tone"],
)

chain = prompt | llm | parser

@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/generate")
async def generate_posts(
    product_specs: str = Form(...),
    target_audience: str = Form(...),
    brand_tone: str = Form(...)
):
    print(f"Debug: Generating for {product_specs}, {target_audience}, {brand_tone}")
    try:
        raw_result = chain.invoke({
            "product_specs": product_specs,
            "target_audience": target_audience,
            "brand_tone": brand_tone
        })
        
        json_str = raw_result.strip()
        if json_str.startswith("```json"):
            json_str = json_str[7:]
        if json_str.endswith("```"):
            json_str = json_str[:-3]
        
        result = json.loads(json_str.strip())
        return JSONResponse(content=result)
    except Exception as e:
        import traceback
        print(f"Error: {e}")
        traceback.print_exc()
        try:
            return JSONResponse(content={
                "linkedin": "Error parsing output",
                "twitter": "Error parsing output",
                "instagram": "Error parsing output",
                "tagline": "Error parsing output",
                "error": str(e),
                "raw": raw_result if 'raw_result' in locals() else ""
            }, status_code=500)
        except:
             raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
