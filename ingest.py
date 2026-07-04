import os
import requests
from bs4 import BeautifulSoup
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

URLS_TO_SCRAPE = [
    # Core Home Page
    "https://gcg.ae/",
    "https://gcg.ae/about-us/",
    "https://gcg.ae/contact-us/",
    
    # 1. Digital Transformation
    "https://gcg.ae/digital-transformation/",
    "https://gcg.ae/digital-transformation/asset-management-services/",
    "https://gcg.ae/digital-transformation/business-managed-services/",
    "https://gcg.ae/digital-transformation/business-process-automation/",
    "https://gcg.ae/digital-transformation/content-automation-management/",
    "https://gcg.ae/digital-transformation/low-code-no-code-development/",
    
    # 2. IT Services
    "https://gcg.ae/it-services/",
    "https://gcg.ae/it-services/it-hardware-software-services/",
    "https://gcg.ae/it-services/it-amc-services/",
    "https://gcg.ae/it-services/it-outsourcing/",
    "https://gcg.ae/it-services/it-infrastructure-services/",
    
    # 3. AV Systems
    "https://gcg.ae/audio-visual-systems/",
    "https://gcg.ae/audio-visual-systems/video-walls/",
    "https://gcg.ae/audio-visual-systems/cinema-video-system/",
    "https://gcg.ae/audio-visual-systems/smart-led-signage/",
    "https://gcg.ae/audio-visual-systems/interactive-smart-boards/",
    "https://gcg.ae/audio-visual-systems/conference-room/",
    
    # 4. Print Services
    "https://gcg.ae/mps-print-services/",
    "https://gcg.ae/mps-print-services/managed-document-services/",
    "https://gcg.ae/mps-print-services/multi-function-printers/",
    "https://gcg.ae/mps-print-services/label-printing/",
    "https://gcg.ae/mps-print-services/large-format-printers/",
    "https://gcg.ae/mps-print-services/inkjet-printers/",
    "https://gcg.ae/mps-print-services/production-printing/",
    "https://gcg.ae/mps-print-services/commercial-id-management/",
    
    # 5. Industry Solutions
    "https://gcg.ae/industry-solutions/",
    
    # 6. Media Center
    "https://gcg.ae/media-center/"
]

def ingest_data():
    print(f"1. Scraping data from {len(URLS_TO_SCRAPE)} URLs on gcg.ae...")
    
    documents = []
    
    for url in URLS_TO_SCRAPE:
        try:
            # 1. Fetch raw HTML
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.content, "html.parser")
            
            # 2. Locate the main content wrapper
            main_content = soup.find('main') or soup.find('article') or soup.find('div', {'id': 'content'}) or soup.find('body')
            
            if main_content:
                # 3. Strip out noisy elements
                for element in main_content.find_all(['header', 'footer', 'nav', 'script', 'style', 'noscript']):
                    element.decompose()
                
                # 4. Extract clean text
                clean_text = main_content.get_text(separator="\n", strip=True)
                
                # 5. Save as LangChain Document
                documents.append(Document(page_content=clean_text, metadata={"source": url}))
                
        except Exception as e:
            print(f"Failed to scrape {url}: {e}")

    print(f"2. Cleaning and chunking {len(documents)} pages of pure content...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1400, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)

    print("3. Embedding and storing in local Chroma DB...")
    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-m3")
    
    vectorstore = Chroma.from_documents(
        documents=chunks, 
        embedding=embeddings, 
        persist_directory="./chroma_db"
    )
    print(f"Success! {len(chunks)} clean chunks embedded and saved to ./chroma_db.")

if __name__ == "__main__":
    ingest_data()