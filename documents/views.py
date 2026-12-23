import markdown
from django.shortcuts import render
from django.http import HttpResponse
from django.core.files.storage import default_storage
from pypdf import PdfReader
from pptx import Presentation
from sentence_transformers import SentenceTransformer
from sentence_transformers import CrossEncoder
import  chromadb
import os
from dotenv import load_dotenv
from google import genai
import uuid
import pytesseract
from io import BytesIO
from PIL import Image
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
load_dotenv()
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

# Create your views here.
def documents_home(request): 
      answer=""
      sources=[]
      if request.method == 'GET':
         request.session['pdf_names'] = []

         chroma_client=chromadb.PersistentClient(path="chroma_db")
         try:
             chroma_client.delete_collection(name="research_papers")
         except Exception:
             pass    
      if request.method =='POST':
             chroma_client=chromadb.PersistentClient(path="chroma_db")
             if 'pdf_file'in request.FILES:
               pdf=request.FILES['pdf_file'] 
               file_path =  default_storage.save(pdf.name,pdf)
               text=""
               try:
                 if pdf.name.lower().endswith(".pdf"):
                    reader = PdfReader(default_storage.path(file_path))
                 
                    for page in reader.pages:
                       text+=page.extract_text() or ""
                 elif pdf.name.lower().endswith(".pptx"):
                     presentation=Presentation(default_storage.path(file_path))
                     for slide in presentation.slides:
                         for shape in slide.shapes:
                             if shape.has_text_frame:
                                 text+=shape.text+"\n"
                             elif shape.shape_type==13:
                                 img=Image.open(BytesIO(shape.image.blob))
                                 text+=pytesseract.image_to_string(img)+"\n"          
                 else:
                     answer="Please upload a PDF or PPTX "               
                 text = text.encode("utf-8", "ignore").decode("utf-8")  
               except Exception:
                   answer="Unable to read this file"
               if not text:
                   answer="Invalid or empty file.Please upload a document containing readable text or images."
                   default_storage.delete(file_path)    
                               
               if text:
                   model=SentenceTransformer('all-MiniLM-L6-v2')   
                   chunks=[]
                   for i in range(0, len(text), 1000):
                          chunk = text[i:i+1000]
                          if chunk.strip():
                             chunks.append(chunk.strip())
                   if not chunks:
                       answer="No readable content found in this document" 
                   else:             
                      embeddings = model.encode(chunks)
                      collection=chroma_client.get_or_create_collection(name="research_papers")
                      ids=[]
                      for i in range(len(chunks)):
                         ids.append(str(uuid.uuid4()))  
                      metadatas=[{"source":pdf.name} for chunk in chunks]  
                      collection.add(
                      documents=chunks,embeddings=embeddings.tolist(),ids=ids,
                      metadatas=metadatas
                      )
                      request.session['pdf_names'] = request.session.get('pdf_names', []) + [pdf.name]
             else:        
               question=request.POST.get('question')
               if not question:
                   answer="please enter a question"
               else:
                    collection=chroma_client.get_collection(name="research_papers")
                    model=SentenceTransformer('all-MiniLM-L6-v2')
                    question_embeddings=model.encode([question]).tolist() 
                    results=collection.query(
                        query_embeddings=question_embeddings,
                        n_results=6,
                        include=["documents","metadatas"])
                    pairs=[[question,chunk] for chunk in results["documents"][0]]
                    scores=reranker.predict(pairs)
                    top_indices=scores.argsort()[::-1][:3]
                    context=""
                    for i in top_indices:
                         context+=results["documents"][0][i]+"\n" 
                    sources=[]
                    for i in top_indices:
                        item=results["metadatas"][0][i]
                        if item["source"] not in sources:
                               sources.append(item["source"])
                    prompt=f"""
                    Answer the question using only the context given below.
                    Formatting instructions:
                    1. First check whether the context contains enough information to answer the question.
                    2. If the answer is supported by the context, start with STATUS: FOUND.
                    3. If the answer is not supported by the context, start with STATUS: NOT_FOUND.
                    4. Never use general knowledge to answer.
                    5. Put the actual answer on the lines after the status.
                    6. Use clear headings for main topics.
                    7. Use bullet points for explanations under each heading.
                    8. Do not number every sentence or point.
                    9. Use numbered lists only for actual steps or sequences.
                    10. Keep each point on a separate line.
                    11. Use simple and professional language.
                    12. Leave a blank line between sections.
                    13. Write formulas in plain text.
                    14. Do not use LaTeX or $$ symbols.
                    15. Make every main topic a Markdown heading using ##.
                    16. Pay special attention to mathematical formulas and symbols.
                    17. Correct obvious OCR mistakes in mathematical expressions.
                    18. Use proper mathematical symbols such as √, π, θ, Δ, ≤ and ≥.
                    19. Preserve fractions, powers, subscripts and equations correctly.
                    20. If a mathematical expression is unclear, do not guess or invent a formula.
                    21. Keep the mathematical meaning unchanged.

                    Context:
                   {context}

                   Sources:
                   {sources}

                    Question:
                    {question}
                    """
                    try: 
                      response=gemini_client.models.generate_content(
                      model="gemini-3.5-flash-lite",
                      contents=prompt
                      )
                      answer=response.text
                      if "STATUS: NOT_FOUND" in answer:
                          sources=[]
                          answer=answer.replace("STATUS: NOT_FOUND", "")
                      elif "STATUS: FOUND" in answer:
                            answer=answer.replace("STATUS: FOUND", "")
                    except Exception:
                     
                       answer="sorry,something went wrong . please try again"    
               answer=markdown.markdown(answer)
            
               
            
               
               
      return render(request,'documents/home.html',{'answer':answer, 'sources':sources})

