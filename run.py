import uvicorn
import logging
from core.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

def main():
    print("=" * 70)
    print("  🧬 AI CO-SCIENTIST — MULTI-AGENT RESEARCH & DISCOVERY PLATFORM")
    print("  🚀 Powered by Google Gemini & Google GenAI SDK")
    print("=" * 70)
    print(f"  • Web Dashboard URL : http://{settings.host}:{settings.port}")
    print(f"  • Pro Model (Reason): {settings.pro_model}")
    print(f"  • Flash Model (Fast): {settings.flash_model}")
    print(f"  • Gemini Key Status : {'Configured (Live API Mode)' if settings.has_gemini_key() else 'Not Set (Simulation / Fallback Mode)'}")
    print("=" * 70)
    print("\nStarting Web Application Server...\n")

    uvicorn.run(
        "web.app:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )

if __name__ == "__main__":
    main()
