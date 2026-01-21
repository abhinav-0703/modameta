from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import database
import google.generativeai as genai

app = FastAPI()

# 1. CORS CONFIGURATION (Allows your HTML to talk to this Python server)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. DATABASE INITIALIZATION
database.Base.metadata.create_all(bind=database.engine)

# 3. AI CONFIGURATION & AUTOMATIC MODEL DISCOVERY
# Replace with your actual API Key
genai.configure(api_key="AIzaSyD54b8eKhbCYNcF2OGWeKKUk1MZiTDlaMY")

model = None
try:
    # This automatically finds which Gemini model is allowed for your key
    available_models = [m.name for m in genai.list_models() 
                       if 'generateContent' in m.supported_generation_methods]
    
    if 'models/gemini-1.5-flash' in available_models:
        model = genai.GenerativeModel('gemini-1.5-flash')
    elif 'models/gemini-pro' in available_models:
        model = genai.GenerativeModel('gemini-pro')
    else:
        model = genai.GenerativeModel(available_models[0])
    
    print(f"--- ModaMeta AI Connected using: {model.model_name} ---")
except Exception as e:
    print(f"--- AI SETUP ERROR: {e} ---")

# 4. API ROUTES

@app.get("/")
def status_check():
    return {"status": "ModaMeta is perfectly online"}

@app.post("/add")
def add_item(name: str, cat: str, col: str, db: Session = Depends(database.get_db)):
    # Note: No image_url is needed here anymore
    new_item = database.ClothingItem(name=name, category=cat, color=col)
    db.add(new_item)
    db.commit()
    return {"message": "Success"}

@app.get("/items")
def list_items(db: Session = Depends(database.get_db)):
    # Returns all clothes for the Gallery view
    return db.query(database.ClothingItem).all()

@app.delete("/delete/{item_id}")
def delete_item(item_id: int, db: Session = Depends(database.get_db)):
    item = db.query(database.ClothingItem).filter(database.ClothingItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return {"message": "Item deleted"}

@app.get("/stylist")
def ask_ai(
    occasion: str, 
    gender: str, 
    body_type: str, 
    skin_tone: str, 
    db: Session = Depends(database.get_db)
):
    items = db.query(database.ClothingItem).all()
    closet_list = ", ".join([f"{i.color} {i.name}" for i in items]) if items else "No items"
    
    prompt = (
        f"You are a professional fashion stylist. "
        f"Client Profile: Gender: {gender}, Body Type: {body_type}, Skin Tone: {skin_tone}. "
        f"Occasion: {occasion}. "
        f"Closet: {closet_list}. "
        f"Instruction: Recommend a {gender} outfit that fits this profile. "
        f"Also, list 3 missing items to BUY to complete the look. Format as 'BUY: Item1, Item2, Item3'"
    )
    
    try:
        response = model.generate_content(prompt)
        return {"ai_advice": response.text}
    except Exception as e:
        return {"ai_advice": "AI Stylist error."}