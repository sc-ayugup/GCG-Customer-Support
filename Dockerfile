# 1. Use an official, lightweight Python image
FROM python:3.10-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Install system dependencies required by ChromaDB and LangChain
RUN apt-get update && apt-get install -y build-essential gcc g++ && rm -rf /var/lib/apt/lists/*

# 4. Copy the requirements file and install Python libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. PRE-DOWNLOAD THE AI MODEL (Pro-trick to save runtime memory)
# This bakes the 2.2GB BAAI/bge-m3 model directly into the image so it doesn't download on every restart.
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-m3')"

# 6. Copy your code and your chroma_db folder into the container
COPY . .

# 7. Expose port 5000 for Flask
EXPOSE 5000

# 8. Command to run your WhatsApp bot
CMD ["python", "whatsapp_bot.py"]