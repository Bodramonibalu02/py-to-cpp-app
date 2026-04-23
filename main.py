import subprocess
import sys
import google.generativeai as genai
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# Enable CORS for your React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini LLM
# REPLACE WITH YOUR ACTUAL KEY
GEMINI_API_KEY = "AIzaSyBiQm6yPkkMi4ojPRJw-zsA4n0eAtb6HvU"
genai.configure(api_key=GEMINI_API_KEY)

def get_best_model():
    """Automatically finds an available flash model to avoid 404 errors"""
    try:
        # We look for the newest version first
        available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        
        # Priority list: 1.5 Flash is the 'workhorse' but 2.0 or 3.0 might be out
        for model_name in ["models/gemini-1.5-flash", "models/gemini-pro", "models/gemini-1.5-flash-latest"]:
            if model_name in available_models:
                print(f"Using Model: {model_name}")
                return genai.GenerativeModel(model_name)
        
        # Fallback to the first available model if none of the above are found
        return genai.GenerativeModel(available_models[0])
    except Exception as e:
        print(f"Error listing models: {e}")
        return genai.GenerativeModel('gemini-pro') # Hard fallback

llm_model = get_best_model()

class CodeRequest(BaseModel):
    source_code: str

@app.post("/run")
async def run_python(request: CodeRequest):
    """Executes Python code locally and returns stdout or stderr"""
    try:
        result = subprocess.run(
            [sys.executable, "-c", request.source_code],
            capture_output=True,
            text=True,
            timeout=5
        )
        output = result.stdout
        error = result.stderr

        if error:
            return {"output": f"Python Error:\n{error}"}
        return {"output": output if output else "Execution successful (no output)."}

    except subprocess.TimeoutExpired:
        return {"output": "Error: Execution timed out (5s limit)."}
    except Exception as e:
        return {"output": f"System Error: {str(e)}"}

@app.post("/convert")
async def convert_to_cpp(request: CodeRequest):
    """Uses Gemini LLM to actually translate Python logic into C++"""
    try:
        prompt = (
            "You are an expert polyglot programmer. "
            "Convert the following Python code into high-quality, modern C++. "
            "Include all necessary headers and a main() function. "
            "Provide ONLY the code, no conversational text.\n\n"
            f"PYTHON CODE:\n{request.source_code}"
        )

        # Call the LLM
        response = llm_model.generate_content(prompt)
        
        # Extract the code (cleaning up any markdown backticks the AI might send)
        cpp_text = response.text.replace("```cpp", "").replace("```", "").strip()
        
        return {"cpp_code": cpp_text}
    
    except Exception as e:
        return {"cpp_code": f"// AI Conversion Error: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)