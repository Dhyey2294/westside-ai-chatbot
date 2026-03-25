from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from chatbot.chain import WestsideChatbot
import uvicorn

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize chatbot
chatbot = WestsideChatbot()

class ChatRequest(BaseModel):
    query: str

class Product(BaseModel):
    name: str = ""
    title: str = ""
    price: float = 0
    image: Optional[str] = None
    url: str = ""
    category: Optional[str] = ""
    brand: Optional[str] = ""
    gender: Optional[str] = ""
    availability: Optional[bool] = True
    discount: Optional[str] = None

class ChatResponse(BaseModel):
    message: str
    products: List[Product]

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        result = chatbot.chat(request.query)
        
        message = result.get("response") or result.get("message") or "Here are some options for you."
        
        raw_products = result.get("products") or []
        
        products = []
        for p in raw_products:
            # BUG 3: Robust Image Mapping (Multiple Fields)
            raw_img = p.get("image") or p.get("images") or p.get("image_url") or p.get("img")
            image = ""
            
            if isinstance(raw_img, list) and len(raw_img) > 0:
                image = raw_img[0]
            elif isinstance(raw_img, str) and raw_img:
                image = raw_img
            
            # Fix URL protocol
            if image:
                if image.startswith("//"):
                    image = "https:" + image
                elif not image.startswith("http"):
                    image = "https://" + image
                
            title = p.get("title", p.get("name", ""))
            
            products.append({
                "name": title,
                "title": title,
                "price": float(p.get("price", 0)),
                "image": image,
                "url": p.get("url", ""),
                "category": p.get("category", ""),
                "brand": p.get("brand", ""),
                "gender": p.get("gender", ""),
                "availability": p.get("availability", True),
                "discount": p.get("discount", None),
            })
        
        return {
            "message": message,
            "products": products
        }
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "message": "I'm here to help you find products at Westside.",
            "products": []
        }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
