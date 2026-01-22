import os
import asyncio
import pandas as pd
from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser, PydanticOutputParser
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()
# Pydantic models for structured output
class MedicalCondition(BaseModel):
    condition_name: str = Field(description="The descriptive name of the medical condition")
    icd_10_code: str = Field(description="The ICD-10 code associated with the condition")

class ExtractionResult(BaseModel):
    conditions: List[MedicalCondition] = Field(description="List of extracted medical conditions")

# LLM Initialization
llm = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0,
    max_output_tokens=2048,
)

async def extract_conditions_from_text(text: str) -> ExtractionResult:
    """
    Extracts structured medical conditions (name and code) from the text using native JSON parsing.
    """
    parser = JsonOutputParser()
    
    structured_prompt = PromptTemplate(
        template="""You are a medical coding expert. Your task is to extract medical conditions and their associated ICD-10 codes from the "Assessment / Plan" section of a clinical note.

    Instructions:
    1. Identify each distinct condition block (usually numbered, bulleted, or separated by white space).
    2. For each block, extract:
       - "condition_name": The primary medical condition described. Strip any leading numbers (e.g., "1.", "2)"), trailing punctuation, dashes, or separators to return a clean name.
       - "icd_10_code": The specific ICD-10 code found within that block.
    3. Handling variations:
       - In some notes, the code is on the same line as the name: "Diabetes - E11.9".
       - In others, multiple lines of plan/assessment text are followed by the code at the bottom: "E11.9: Type 2 Diabetes".
       - Extract the code efficiently regardless of its position in the block.
    4. If a block contains no clear medical condition or ICD-10 code, ignore it.

    Return the result as a JSON object with a key "conditions", which is a list of objects.
    Each object should have "condition_name" and "icd_10_code".

    Clinical Note Segment:
    {passage}
    """,
        input_variables=["passage"],
    )
    
    # Configure model with safety settings to prevent empty responses
    safe_llm = ChatGoogleGenerativeAI(
        model="gemini-flash-latest", 
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0,
    )
    
    chain = structured_prompt | safe_llm | parser
    try:
        result = await chain.ainvoke({"passage": text})
        print(result)
        # Convert raw dict result into ExtractionResult model
        if isinstance(result, dict) and "conditions" in result:
            conditions = [
                MedicalCondition(**c) for c in result["conditions"] 
                if isinstance(c, dict) and "condition_name" in c and "icd_10_code" in c
            ]
            return ExtractionResult(conditions=conditions)
        
        return ExtractionResult(conditions=[])
    except Exception as e:
        print(f"Extraction Error: {str(e)}")
        return ExtractionResult(conditions=[])
