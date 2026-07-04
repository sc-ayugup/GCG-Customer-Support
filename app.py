import streamlit as st
import os
from dotenv import load_dotenv
import asyncio
import sys
import time

# Windows compatibility fix
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# LangChain Imports
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_classic.chains import ConversationalRetrievalChain
from langchain_core.prompts import PromptTemplate
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.callbacks import BaseCallbackHandler


class StreamHandler(BaseCallbackHandler):
    """
    Catches tokens as they arrive from the API and updates the Streamlit UI in real-time.
    """
    def __init__(self, container, status_box=None, initial_text=""):
        self.container = container
        self.status_box = status_box
        self.text = initial_text
        self.active = False
        self.status_updated = False

    def on_llm_start(self, serialized, prompts, **kwargs) -> None:
        # FIX: We only activate streaming for the final Answer phase.
        # We look for "CRITICAL IDENTITY:", which ONLY exists in our main prompt, 
        # ensuring we ignore LangChain's background memory tasks.
        if prompts and any("CRITICAL IDENTITY:" in p for p in prompts):
            self.active = True
        else:
            self.active = False

    def on_llm_new_token(self, token: str, **kwargs) -> None:
        if self.active:
            if self.status_box and not self.status_updated:
                self.status_box.update(label="Ready!", state="complete", expanded=False)
                self.status_updated = True
            
            # Maintain the typewriter cadence feel
            time.sleep(0.015)
            
            self.text += token
            self.container.markdown(self.text)

# =====================================================================
# 1. INITIALIZATION & UI HEADERS (Renders instantly to prevent blank loading screen)
# =====================================================================
load_dotenv()
st.set_page_config(page_title="GCG Support", page_icon="🖨️", layout="centered")

st.title("🖨️ GCG Customer Support Engine")
st.markdown("""
    <p style="font-size: 16px; color: rgba(128, 128, 128, 0.8);">
        Your professional assistant for B2B IT, AV, and Print solutions
    </p>
""", unsafe_allow_html=True)
st.markdown("---")

# =====================================================================
# 2. CACHED ENGINE (Wrapped in visual spinner initialization block)
# =====================================================================
@st.cache_resource
def get_engine():
    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-m3")
    vectorstore = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
    
    # Enable streaming at the model level
    llm = ChatGroq(
        model_name="openai/gpt-oss-20b",
        temperature=0.0,
        groq_api_key=os.getenv("GROQ_API_KEY"),
        streaming=True 
    )
    return vectorstore, llm

with st.spinner("Initializing AI Engine components..."):
    vectorstore, llm = get_engine()

# =====================================================================
# 3. SESSION STATE
# =====================================================================
if "qa_chain" not in st.session_state:

    system_template = """You are a B2B support agent for GCG Enterprise Solutions. 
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

    
    PROMPT = PromptTemplate(template=system_template, input_variables=["context", "question"])
    
    # ==========================================
    # 🛑 CUSTOM HINGLISH CONDENSE PROMPT
    # ==========================================
    condense_template = """Given the following conversation and a follow-up question, rephrase the follow-up question to be a standalone question. 

    CRITICAL INSTRUCTION FOR PRONOUNS:
    If the follow-up question uses pronouns (like "it", "this", "these") or Hinglish pronouns (like "isse", "inki", "inka", "iske"), you MUST replace them with the specific product, service, or topic being discussed in the Chat History.

    Chat History:
    {chat_history}

    Follow Up Input: {question}
    Standalone question:"""
    
    CONDENSE_PROMPT = PromptTemplate(
        template=condense_template, 
        input_variables=["chat_history", "question"]
    )
    # ==========================================

    st.session_state.chain_memory = ConversationBufferWindowMemory(
        memory_key="chat_history", return_messages=True, output_key="answer", k=3
    )
    
    st.session_state.qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(search_type="mmr", search_kwargs={"k": 4, "fetch_k": 30}), 
        memory=st.session_state.chain_memory,
        combine_docs_chain_kwargs={"prompt": PROMPT},
        condense_question_prompt=CONDENSE_PROMPT  # <-- ADD THIS LINE HERE
    )

# =====================================================================
# 4. UI LOGIC (Messages & Interactive Execution)
# =====================================================================
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hello. Welcome to GCG. How can I assist you with your business printing, AV, or IT needs today?"}]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_query := st.chat_input("Enter your query..."):
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        try:
            status_placeholder = st.status("Thinking...", expanded=True)
            response_placeholder = st.empty()
            
            # --- B2C INTERCEPTION LAYER ---
            b2c_keywords = [
                "do you print",
                "can you print",
                "can i print",
                "print for me",
                "what do you print on", 
                "materials do you print",
                "file format", 
                "send for printing", 
                "print my", 
                "minimum order", 
                "brochure", 
                "flyer",

                # "print proof",
                "custom packaging",
                "dpi resolution",
                "turnaround time",
                "bulk discount",
                "business cards",
                "print run",
                "what do you print on", 
                "materials do you print",

                #Hindi/Hinglish Terms
                "print karwana", "print kar doge", "chapai", "visiting card", 
                "shaadi card", "shaadi ka card", "parche", "box chapna", 
                "print nikalna", "kitne ka print"
            ]
            
            if any(keyword in user_query.lower() for keyword in b2c_keywords):
                time.sleep(0.015)  
                # Updated to English/Hinglish only (No Devanagari)
                fallback_text = "I do not have that specific information available, but our team would be happy to assist you further. / Mere paas yeh specific information available nahi hai, par hamari team aapki madad karne mein khush hogi.\n\n📞 Phone: +971 4 5281000 | ✉️ Email: info@gcg.ae"
                
                status_placeholder.update(label="Ready!", state="complete", expanded=False)
                response_placeholder.markdown(fallback_text)
                st.session_state.messages.append({"role": "assistant", "content": fallback_text})
            
            else:
                # Normal execution pipeline for valid B2B tech/software queries
                status_placeholder.write("Searching GCG database and analyzing history...")
                stream_handler = StreamHandler(response_placeholder, status_placeholder)
                
                result = st.session_state.qa_chain.invoke(
                    {"question": user_query},
                    config={"callbacks": [stream_handler]}
                )
                
                full_response = result["answer"]
                
                # If the fallback triggered but no stream happened, finalize the UI box
                if not stream_handler.status_updated:
                    status_placeholder.update(label="Ready!", state="complete", expanded=False)
                    response_placeholder.markdown(full_response)
                
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"Error: {e}")