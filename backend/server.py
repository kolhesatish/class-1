from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import google.generativeai as genai
import base64
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure Gemini
genai.configure(api_key=os.environ['GEMINI_API_KEY'])

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class LetterCard(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    letter: str
    phoneme: str
    word: str
    image_base64: str
    audio_text: str
    marathi: dict
    created_at: datetime = Field(default_factory=datetime.utcnow)

class QuizQuestion(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: str  # "letter_match", "shape_match", "number_count"
    question_text: str
    question_audio: str
    options: List[str]
    correct_answer: int
    marathi: dict
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Book(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    pages: List[dict]  # Each page has text, image_base64, audio_text
    marathi: dict
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Progress(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    child_id: str
    activity_type: str  # "letter", "quiz", "book", "shape", "number"
    activity_id: str
    completed: bool = False
    score: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AIChat(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    child_id: str
    message: str
    language: str = "en"
    response: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ChatRequest(BaseModel):
    message: str
    language: str = "en"
    child_id: str = "anonymous"

# Initialize Gemini model with child-safety settings
generation_config = {
    "temperature": 0.7,
    "top_p": 0.8,
    "top_k": 40,
    "max_output_tokens": 200,
}

safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

model = genai.GenerativeModel(
    model_name="gemini-pro",
    generation_config=generation_config,
    safety_settings=safety_settings
)

# Child-safe system prompt
SYSTEM_PROMPT = """You are a friendly Class 1 (first grade) tutor for children aged 5-7 years. Your responses should be:
- Very short and simple (max 2-3 sentences)
- Cheerful and encouraging
- Age-appropriate for 5-7 year olds
- Educational but fun
- Safe for children

Support both English and Marathi based on user request.
If asked about scary, violent, or adult topics, politely refuse and suggest a safe learning activity.
Focus on letters (A-Z), numbers (1-20), basic shapes, colors, and simple stories.
Always be patient and positive. Use simple words a 6-year-old can understand."""

@api_router.post("/chat")
async def chat_with_ai(request: ChatRequest):
    try:
        # Create language-specific prompt
        lang_prompt = f"Please respond in {'Marathi' if request.language == 'mr' else 'English'}. "
        full_prompt = f"{SYSTEM_PROMPT}\n\n{lang_prompt}Child's question: {request.message}"
        
        # Generate response
        response = model.generate_content(full_prompt)
        
        if not response.text:
            response_text = "I'm here to help you learn! Ask me about letters, numbers, or shapes!" if request.language == "en" else "मी तुम्हाला शिकण्यास मदत करण्यासाठी येथे आहे! मला अक्षरे, संख्या किंवा आकारांबद्दल विचारा!"
        else:
            response_text = response.text
        
        # Save chat to database
        chat_entry = AIChat(
            child_id=request.child_id,
            message=request.message,
            language=request.language,
            response=response_text
        )
        await db.ai_chats.insert_one(chat_entry.dict())
        
        return {
            "response": response_text,
            "language": request.language,
            "safe": True
        }
    except Exception as e:
        logger.error(f"AI Chat error: {e}")
        safe_response = "Let's learn together! Ask me about letters or numbers!" if request.language == "en" else "आपण एकत्र शिकूया! मला अक्षरे किंवा संख्यांबद्दल विचारा!"
        return {
            "response": safe_response,
            "language": request.language,
            "safe": True
        }

@api_router.get("/letters")
async def get_letters():
    """Get all letter cards with English and Marathi content"""
    letters_data = [
        {
            "id": f"letter_{chr(65+i).lower()}",
            "letter": chr(65+i),
            "phoneme": "æ" if i == 0 else chr(97+i),
            "word": ["Apple", "Ball", "Cat", "Dog", "Elephant", "Fish", "Goat", "Hat", "Ice", "Jug", "Kite", "Lion", "Mango", "Net", "Orange", "Pen", "Queen", "Rat", "Sun", "Tree", "Umbrella", "Van", "Water", "Xray", "Yak", "Zebra"][i],
            "image_base64": f"data:image/svg+xml;base64,{base64.b64encode(f'<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"200\" height=\"200\" viewBox=\"0 0 200 200\"><rect width=\"200\" height=\"200\" fill=\"#f0f8ff\" rx=\"10\"/><text x=\"100\" y=\"80\" font-family=\"Arial\" font-size=\"60\" font-weight=\"bold\" text-anchor=\"middle\" fill=\"#2c5aa0\">{chr(65+i)}</text><text x=\"100\" y=\"140\" font-family=\"Arial\" font-size=\"24\" text-anchor=\"middle\" fill=\"#666\">{["Apple", "Ball", "Cat", "Dog", "Elephant", "Fish", "Goat", "Hat", "Ice", "Jug", "Kite", "Lion", "Mango", "Net", "Orange", "Pen", "Queen", "Rat", "Sun", "Tree", "Umbrella", "Van", "Water", "Xray", "Yak", "Zebra"][i]}</text></svg>'.encode()).decode()}",
            "audio_text": f"The letter {chr(65+i)} is for {['Apple', 'Ball', 'Cat', 'Dog', 'Elephant', 'Fish', 'Goat', 'Hat', 'Ice', 'Jug', 'Kite', 'Lion', 'Mango', 'Net', 'Orange', 'Pen', 'Queen', 'Rat', 'Sun', 'Tree', 'Umbrella', 'Van', 'Water', 'Xray', 'Yak', 'Zebra'][i]}",
            "marathi": {
                "letter": ["अ", "ब", "क", "द", "ई", "फ", "ग", "ह", "इ", "ज", "क", "ल", "म", "न", "ओ", "प", "क", "र", "स", "त", "उ", "व", "व", "ए", "य", "झ"][i],
                "word": ["अननस", "बॉल", "मांजर", "कुत्रा", "हत्ती", "मासा", "शेळी", "टोपी", "बर्फ", "जग", "पतंग", "सिंह", "आंबा", "जाळी", "संत्रा", "पेन", "राणी", "उंदीर", "सूर्य", "वृक्ष", "छत्री", "वाहन", "पाणी", "एक्स-रे", "याक", "झेब्रा"][i],
                "audio_text": f"अक्षर {['अ', 'ब', 'क', 'द', 'ई', 'फ', 'ग', 'ह', 'इ', 'ज', 'क', 'ल', 'म', 'न', 'ओ', 'प', 'क', 'र', 'स', 'त', 'उ', 'व', 'व', 'ए', 'य', 'झ'][i]} म्हणजे {['अननस', 'बॉल', 'मांजर', 'कुत्रा', 'हत्ती', 'मासा', 'शेळी', 'टोपी', 'बर्फ', 'जग', 'पतंग', 'सिंह', 'आंबा', 'जाळी', 'संत्रा', 'पेन', 'राणी', 'उंदीर', 'सूर्य', 'वृक्ष', 'छत्री', 'वाहन', 'पाणी', 'एक्स-रे', 'याक', 'झेब्रा'][i]}"
            }
        }
        for i in range(26)
    ]
    return letters_data

@api_router.get("/numbers")
async def get_numbers():
    """Get numbers 1-20 with counting objects"""
    numbers_data = [
        {
            "id": f"number_{i+1}",
            "number": i+1,
            "word": ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty"][i],
            "image_base64": f"data:image/svg+xml;base64,{base64.b64encode(f'<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"200\" height=\"200\" viewBox=\"0 0 200 200\"><rect width=\"200\" height=\"200\" fill=\"#fff8dc\" rx=\"10\"/><text x=\"100\" y=\"80\" font-family=\"Arial\" font-size=\"60\" font-weight=\"bold\" text-anchor=\"middle\" fill=\"#ff6b35\">{i+1}</text><text x=\"100\" y=\"120\" font-family=\"Arial\" font-size=\"20\" text-anchor=\"middle\" fill=\"#666\">{["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty"][i]}</text></svg>'.encode()).decode()}",
            "audio_text": f"Number {i+1} is {['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen', 'Twenty'][i]}",
            "marathi": {
                "word": ["एक", "दोन", "तीन", "चार", "पाच", "सहा", "सात", "आठ", "नऊ", "दहा", "अकरा", "बारा", "तेरा", "चौदा", "पंधरा", "सोळा", "सतरा", "अठरा", "एकोणीस", "वीस"][i],
                "audio_text": f"संख्या {i+1} म्हणजे {['एक', 'दोन', 'तीन', 'चार', 'पाच', 'सहा', 'सात', 'आठ', 'नऊ', 'दहा', 'अकरा', 'बारा', 'तेरा', 'चौदा', 'पंधरा', 'सोळा', 'सतरा', 'अठरा', 'एकोणीस', 'वीस'][i]}"
            }
        }
        for i in range(20)
    ]
    return numbers_data

@api_router.get("/shapes")
async def get_shapes():
    """Get basic shapes with visual recognition"""
    shapes_data = [
        {
            "id": "shape_circle",
            "name": "Circle",
            "image_base64": f"data:image/svg+xml;base64,{base64.b64encode('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"200\" height=\"200\" viewBox=\"0 0 200 200\"><rect width=\"200\" height=\"200\" fill=\"#f0f8ff\" rx=\"10\"/><circle cx=\"100\" cy=\"100\" r=\"60\" fill=\"#ff69b4\" stroke=\"#333\" stroke-width=\"3\"/><text x=\"100\" y=\"180\" font-family=\"Arial\" font-size=\"18\" text-anchor=\"middle\" fill=\"#666\">Circle</text></svg>'.encode()).decode()}",
            "audio_text": "This is a Circle. It is round like a ball.",
            "marathi": {
                "name": "वर्तुळ",
                "audio_text": "हे वर्तुळ आहे. हे बॉल सारखे गोल आहे."
            }
        },
        {
            "id": "shape_square",
            "name": "Square",
            "image_base64": f"data:image/svg+xml;base64,{base64.b64encode('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"200\" height=\"200\" viewBox=\"0 0 200 200\"><rect width=\"200\" height=\"200\" fill=\"#f0f8ff\" rx=\"10\"/><rect x=\"50\" y=\"50\" width=\"100\" height=\"100\" fill=\"#32cd32\" stroke=\"#333\" stroke-width=\"3\"/><text x=\"100\" y=\"180\" font-family=\"Arial\" font-size=\"18\" text-anchor=\"middle\" fill=\"#666\">Square</text></svg>'.encode()).decode()}",
            "audio_text": "This is a Square. It has four equal sides.",
            "marathi": {
                "name": "चौरस",
                "audio_text": "हे चौरस आहे. याला चार समान बाजू आहेत."
            }
        },
        {
            "id": "shape_triangle",
            "name": "Triangle",
            "image_base64": f"data:image/svg+xml;base64,{base64.b64encode('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"200\" height=\"200\" viewBox=\"0 0 200 200\"><rect width=\"200\" height=\"200\" fill=\"#f0f8ff\" rx=\"10\"/><polygon points=\"100,40 50,160 150,160\" fill=\"#ffa500\" stroke=\"#333\" stroke-width=\"3\"/><text x=\"100\" y=\"180\" font-family=\"Arial\" font-size=\"18\" text-anchor=\"middle\" fill=\"#666\">Triangle</text></svg>'.encode()).decode()}",
            "audio_text": "This is a Triangle. It has three sides.",
            "marathi": {
                "name": "त्रिकोण",
                "audio_text": "हे त्रिकोण आहे. याला तीन बाजू आहेत."
            }
        }
    ]
    return shapes_data

@api_router.get("/quizzes")
async def get_quizzes():
    """Get sample quizzes for different topics"""
    quizzes = [
        {
            "id": "quiz_letter_1",
            "type": "letter_match",
            "question_text": "Which letter comes after A?",
            "question_audio": "Which letter comes after A?",
            "options": ["B", "C", "D"],
            "correct_answer": 0,
            "marathi": {
                "question_text": "A नंतर कोणते अक्षर येते?",
                "question_audio": "A नंतर कोणते अक्षर येते?",
                "options": ["ब", "क", "द"]
            }
        },
        {
            "id": "quiz_shape_1",
            "type": "shape_match",
            "question_text": "Which shape is round?",
            "question_audio": "Which shape is round?",
            "options": ["Circle", "Square", "Triangle"],
            "correct_answer": 0,
            "marathi": {
                "question_text": "कोणता आकार गोल आहे?",
                "question_audio": "कोणता आकार गोल आहे?",
                "options": ["वर्तुळ", "चौरस", "त्रिकोण"]
            }
        },
        {
            "id": "quiz_number_1",
            "type": "number_count",
            "question_text": "What comes after 5?",
            "question_audio": "What comes after 5?",
            "options": ["6", "7", "4"],
            "correct_answer": 0,
            "marathi": {
                "question_text": "5 नंतर काय येते?",
                "question_audio": "5 नंतर काय येते?",
                "options": ["6", "7", "4"]
            }
        }
    ]
    return quizzes

@api_router.get("/books")
async def get_books():
    """Get sample books with read-aloud feature"""
    books = [
        {
            "id": "book_1",
            "title": "The Happy Cat",
            "pages": [
                {
                    "text": "Once there was a happy cat.",
                    "image_base64": f"data:image/svg+xml;base64,{base64.b64encode('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"300\" height=\"200\" viewBox=\"0 0 300 200\"><rect width=\"300\" height=\"200\" fill=\"#e6f3ff\" rx=\"10\"/><circle cx=\"150\" cy=\"80\" r=\"40\" fill=\"#ffa500\"/><circle cx=\"135\" cy=\"70\" r=\"5\" fill=\"#333\"/><circle cx=\"165\" cy=\"70\" r=\"5\" fill=\"#333\"/><path d=\"M 140 85 Q 150 95 160 85\" stroke=\"#333\" stroke-width=\"2\" fill=\"none\"/><text x=\"150\" y=\"160\" font-family=\"Arial\" font-size=\"16\" text-anchor=\"middle\" fill=\"#666\">Happy Cat</text></svg>'.encode()).decode()}",
                    "audio_text": "Once there was a happy cat."
                },
                {
                    "text": "The cat loved to play in the sun.",
                    "image_base64": f"data:image/svg+xml;base64,{base64.b64encode('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"300\" height=\"200\" viewBox=\"0 0 300 200\"><rect width=\"300\" height=\"200\" fill=\"#fffacd\" rx=\"10\"/><circle cx=\"250\" cy=\"50\" r=\"30\" fill=\"#ffd700\"/><circle cx=\"150\" cy=\"120\" r=\"30\" fill=\"#ffa500\"/><text x=\"150\" y=\"180\" font-family=\"Arial\" font-size=\"14\" text-anchor=\"middle\" fill=\"#666\">Playing in Sun</text></svg>'.encode()).decode()}",
                    "audio_text": "The cat loved to play in the sun."
                }
            ],
            "marathi": {
                "title": "आनंदी मांजर",
                "pages": [
                    {
                        "text": "एकदा एक आनंदी मांजर होती.",
                        "audio_text": "एकदा एक आनंदी मांजर होती."
                    },
                    {
                        "text": "मांजराला सूर्यप्रकाशात खेळायला आवडत असे.",
                        "audio_text": "मांजराला सूर्यप्रकाशात खेळायला आवडत असे."
                    }
                ]
            }
        }
    ]
    return books

@api_router.post("/progress")
async def save_progress(progress: Progress):
    """Save child's learning progress"""
    try:
        await db.progress.insert_one(progress.dict())
        return {"success": True, "message": "Progress saved successfully"}
    except Exception as e:
        logger.error(f"Error saving progress: {e}")
        raise HTTPException(status_code=500, detail="Failed to save progress")

@api_router.get("/progress/{child_id}")
async def get_progress(child_id: str):
    """Get child's learning progress"""
    try:
        progress_records = await db.progress.find({"child_id": child_id}).to_list(1000)
        return progress_records
    except Exception as e:
        logger.error(f"Error getting progress: {e}")
        return []

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()