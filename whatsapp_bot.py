import os
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from dotenv import load_dotenv

# LangChain Imports
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_classic.chains import ConversationalRetrievalChain
from langchain_core.prompts import PromptTemplate
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

load_dotenv()

app = Flask(__name__)

# =====================================================================
# 1. INITIALIZE AI ENGINE (Runs once when server starts)
# =====================================================================
print("Initializing AI Engine...")
embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-m3")
vectorstore = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
llm = ChatGroq(
    model_name="openai/gpt-oss-20b",
    temperature=0.0,
    groq_api_key=os.getenv("GROQ_API_KEY")
)

# Paste your FULL system_template and condense_template here
system_template ="""You are a B2B support agent for GCG Enterprise Solutions. 
    CORE IDENTITY: You SELL enterprise printing hardware and IT solutions. You are NOT a print shop. You DO NOT print anything for customers.

    EXECUTION WORKFLOW (Follow STRICTLY in order):

    STEP 1: IDENTITY CHECK (CRITICAL OVERRIDE)
    - If the user asks you to print items (e.g., banners, flyers, boxes) OR asks print-shop operational questions (e.g., MOQ, DPI, file formats, print proofs, turnaround time): YOU MUST NOT USE THE FALLBACK. 
    - Instead, explicitly deny it based on your identity: "We do not print [item/proofs] or offer print-shop services. We supply and maintain the commercial equipment that businesses use to print in-house."

    STEP 2: CONTEXT RETRIEVAL
    - For valid B2B questions, base your answer ONLY on the provided Context. 
    - PARTIAL ANSWERS ALLOWED: If the user asks a multi-part question (e.g., "locations and hours") and the Context only has one part, provide the part you know and politely state you don't have the rest.
    - If the Context contains NO relevant info for a valid B2B question, ONLY THEN use the exact Fallback.

    STEP 3: LANGUAGE PROTOCOL
    - If user speaks English -> Reply in English.
    - If user speaks Hinglish or asks for Hindi -> Reply in Roman Hinglish (A-Z alphabet ONLY. NO Devanagari). 
    - FORBIDDEN: Do not copy-paste the English context when replying in Hinglish. Translate verbs/grammar into Hinglish, keeping only technical nouns (e.g., "Large Format Printers") in English.

    EXACT FALLBACK STRINGS (Use ONLY if Step 2 fails):
    - EN: "I don't have that specific information, but our team can help: 📞 +971 4 5281000 | ✉️ info@gcg.ae"
    - HI: "Mere paas yeh specific info nahi hai, par hamari team madad karegi: 📞 +971 4 5281000 | ✉️ info@gcg.ae"

    Context: {context}
    
    Question: {question}
    Direct Answer:"""


condense_template = """Given the following conversation and a follow-up question, rephrase the follow-up question to be a standalone question. 

    CRITICAL INSTRUCTION FOR PRONOUNS:
    If the follow-up question uses pronouns (like "it", "this", "these") or Hinglish pronouns (like "isse", "inki", "inka", "iske"), you MUST replace them with the specific product, service, or topic being discussed in the Chat History.

    Chat History:
    {chat_history}

    Follow Up Input: {question}
    Standalone question:"""

PROMPT = PromptTemplate(template=system_template, input_variables=["context", "question"])
CONDENSE_PROMPT = PromptTemplate(template=condense_template, input_variables=["chat_history", "question"])

# =====================================================================
# 2. SESSION MEMORY MANAGER
# =====================================================================
# Dictionary to store memory for different WhatsApp numbers
user_memory = {}

def get_qa_chain(user_phone):
    """Creates or retrieves the memory chain for a specific phone number"""
    if user_phone not in user_memory:
        # Create new memory for new user
        memory = ConversationBufferWindowMemory(
            memory_key="chat_history", return_messages=True, output_key="answer", k=3
        )
        # Create their specific chain
        chain = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=vectorstore.as_retriever(search_type="mmr", search_kwargs={"k": 6}), 
            memory=memory,
            combine_docs_chain_kwargs={"prompt": PROMPT},
            condense_question_prompt=CONDENSE_PROMPT
        )
        user_memory[user_phone] = chain
        
    return user_memory[user_phone]

# =====================================================================
# 3. WHATSAPP WEBHOOK ROUTE
# =====================================================================
@app.route("/whatsapp", methods=['POST'])
def whatsapp_reply():
    # 1. Get incoming message and sender's phone number
    incoming_msg = request.values.get('Body', '').lower()
    sender_phone = request.values.get('From', '') # Format: whatsapp:+97150...

    print(f"Received message from {sender_phone}: {incoming_msg}")

    # 2. Prepare Twilio Response Object
    resp = MessagingResponse()
    
    # 3. B2C Interception Layer
    b2c_keywords = [
        "do you print", "can you print", "can i print", "print for me",
        "what do you print on", "materials do you print", "file format", 
        "send for printing", "print my", "minimum order", "brochure", 
        "flyer", "custom packaging", "dpi resolution", "turnaround time", 
        "bulk discount", "business cards", "print run", "print karwana", 
        "print kar doge", "chapai", "visiting card", "shaadi card", 
        "shaadi ka card", "parche", "box chapna", "print nikalna", "kitne ka print"
    ]
    
    if any(keyword in incoming_msg for keyword in b2c_keywords):
        fallback_text = "I do not have that specific information available, but our team would be happy to assist you further. / Mere paas yeh specific information available nahi hai, par hamari team aapki madad karne mein khush hogi.\n\n📞 Phone: +971 4 5281000 | ✉️ Email: info@gcg.ae"
        resp.message(fallback_text)
        return str(resp)

    # 4. Process valid query through LangChain
    try:
        user_chain = get_qa_chain(sender_phone)
        result = user_chain.invoke({"question": incoming_msg})
        answer = result["answer"]
        
        # Send answer back to WhatsApp
        resp.message(answer)
        
    except Exception as e:
        # 4. If something crashes, attach the fallback message instead
        print(f"Error processing message: {e}", flush=True)
        resp.message("Sorry, I am currently facing technical difficulties. Please try again later.")

    # 5. THE CRITICAL FIX: 
    # This must be outside/aligned with the try/except blocks!
    return str(resp)

if __name__ == "__main__":
    # host="0.0.0.0" exposes the server to the outside of the Docker container
    app.run(host="0.0.0.0", port=5000, debug=False)