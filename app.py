import os
import gradio as gr
from google import genai
from supabase import create_client, Client

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def ambil_memori():
    response = supabase.table("memori_jarvis").select("role, content").order("id", desc=True).limit(20).execute()
    data = list(reversed(response.data))
    return "\n".join([f"{item['role'].upper()}: {item['content']}" for item in data])

def chat_jarvis(pesan_user, history):
    supabase.table("memori_jarvis").insert({"role": "user", "content": pesan_user}).execute()
    memori_lama = ambil_memori()
    prompt_sistem = (
        "Kamu adalah Jarvis, asisten AI pribadi yang cerdas, ringkas, dan membantu. "
        "Gunakan riwayat percakapan berikut sebagai ingatan jangka panjangmu:\n\n"
        f"{memori_lama}\n\nUSER: {pesan_user}\nJARVIS:"
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt_sistem
    )
    jawaban = response.text
    supabase.table("memori_jarvis").insert({"role": "model", "content": jawaban}).execute()
    return jawaban

demo = gr.ChatInterface(
    fn=chat_jarvis,
    title="Jarvis AI Assistant",
    description="Asisten pribadi dengan memori jangka panjang tersinkronisasi."
)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)
