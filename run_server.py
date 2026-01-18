"""
Simple script to run the FastAPI server
"""
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    # Check if GROQ_API_KEY is set
    if not os.getenv("GROQ_API_KEY"):
        print("⚠️  WARNING: GROQ_API_KEY not found in environment variables!")
        print("Please set your Groq API key in .env file")
        print("Get free API key at: https://console.groq.com/")
        print()
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("Exiting...")
            exit(1)

    port = int(os.getenv("PORT", 8000))

    print(f"""
    ╔══════════════════════════════════════════════════════╗
    ║   AI-Powered Appointment Scheduler API               ║
    ║   Starting server...                                 ║
    ╚══════════════════════════════════════════════════════╝

    🚀 Server running at: http://localhost:{port}
    📚 API Docs: http://localhost:{port}/docs
    📖 ReDoc: http://localhost:{port}/redoc

    Press CTRL+C to stop the server
    """)

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
