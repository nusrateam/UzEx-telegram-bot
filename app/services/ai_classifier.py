import logging
import os
import re
from typing import List, Optional, Dict, Any
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AIClassifier:
    """AI-based announcement classifier with keyword fallback."""

    def __init__(self):
        self.provider = settings.ai_provider
        self.api_key = settings.ai_api_key
        self.model = settings.ai_model
        self._client = None

    def _get_client(self):
        if self._client is not None:
            return self._client

        if self.provider == "openai" and self.api_key:
            try:
                import openai
                self._client = openai.AsyncOpenAI(api_key=self.api_key)
            except ImportError:
                logger.warning("openai package not installed, using keyword classifier")
                self._client = None
        return self._client

    async def classify(
        self,
        title: str,
        description: Optional[str] = None,
        organization: Optional[str] = None,
        categories: Optional[List[Dict[str, Any]]] = None,
    ) -> Optional[str]:
        """
        Classify an announcement and return category slug.
        Returns None if classification fails or no match found.
        """
        text = f"{title or ''} {description or ''} {organization or ''}".strip()
        if not text:
            return None

        client = self._get_client()
        if client:
            try:
                return await self._classify_with_ai(text, categories)
            except Exception as e:
                logger.error(f"AI classification failed: {e}")

        return self._classify_with_keywords(text)

    async def _classify_with_ai(
        self,
        text: str,
        categories: Optional[List[Dict[str, Any]]] = None,
    ) -> Optional[str]:
        client = self._get_client()
        if not client:
            return None

        cat_list = ""
        if categories:
            cat_list = "\n".join([f"- {c.get('name', '')} ({c.get('slug', '')})" for c in categories])

        prompt = f"""
Classify the following announcement into one of these categories:
{cat_list}

Announcement: {text}

Return only the category slug. If no category matches, return "other".
"""

        try:
            response = await client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=50,
            )
            result = response.choices[0].message.content.strip().lower()
            return result if result else None
        except Exception as e:
            logger.error(f"AI API call failed: {e}")
            return None

    def _classify_with_keywords(self, text: str) -> Optional[str]:
        """Fallback keyword-based classification."""
        text_lower = text.lower()

        keyword_map = {
            "qurilish-va-qurilish-materiallari": [
                "beton", "sement", "armatura", "qurilish", "stroitel", "kirpich",
                "keramit", "qo‘rg‘och", "gravel", "shisha", "betonlar",
            ],
            "tamirlash-va-montaj-ishlari": [
                "tamirlash", "montaj", "remont", "rekonstruktsiya", "isologo",
                "elektrik", "gaz", "suv taminoti",
            ],
            "oziq-ovqat-mahsulotlari": [
                "non", "g‘usht", "sabzi", "mayda", "nonushta", "makaron",
                "shakar", "suv", "non", "o‘rik", "un",
            ],
            "tibbiyot-va-farmatsevtika": [
                "dorilar", "tibbiy", "farmatsevtika", "clinic", "shifoxona",
                "laboratoriya", "tibbiyot", "dori", "apparat",
            ],
            "kompyuter-va-it-texnologiyalari": [
                "kompyuter", "noutbuk", "server", "telefon", "router",
                "switch", "komp’yuter", "IT", "soft", "sayt",
            ],
            "ofis-texnikalari": [
                "printer", "skaner", "kserokopir", "ofis", "mebel",
                "stul", "stol", "shkaf",
            ],
            "mebel-va-interyer": [
                "mebel", "stol", "stul", "divan", "krovat", "shkaf",
                "interyer", "dekor",
            ],
            "kiyim-kechak-va-tekstil": [
                "kiyim", "kechak", "tekstil", "futer", "triko", "sumka",
                "po’yabzal",
            ],
            "transport-va-avtomobil": [
                "mashina", "avtobus", "traktor", "mavsum", "yog‘",
                "filter", "shina", "disk", "avtomobil",
            ],
            "yoqilg‘i-va-energetika": [
                "benzin", "dizel", "gaz", "neft", "elektr", "energetika",
                "yong‘oq", "ko‘mIR",
            ],
            "metall-va-metall-mahsulotlari": [
                "metall", "armatura", "truba", "profil", "list",
                "kulrang", "qizilmetall",
            ],
            "kimyo-mahsulotlari": [
                "kimyo", "dob", "rastavka", "kislota", "sharbat",
                "kimyoviy",
            ],
            "qishloq-xo‘jaligi": [
                "qishloq", "traktor", "suv", "maydon", "o‘simlik",
                "turmush", "sirtqi",
            ],
            "sanoat-uskunalari": [
                "sanoat", "uchqun", "mashina", "skan", "qurollar",
                "texnika",
            ],
            "xizmat-ko‘rsatish": [
                "xizmat", "ko‘rsatish", "audit", "muhandislik",
                "loyiha", "danishtar",
            ],
            "ta‘lim-xizmatlari": [
                "ta‘lim", "o‘quv", "kurs", "seminar", "trening",
            ],
            "logistika-va-transport-xizmatlari": [
                "logistika", "nekl", "sapar", "dostavka", "omorbep",
            ],
        }

        best_match = None
        best_score = 0

        for slug, keywords in keyword_map.items():
            score = sum(1 for kw in keywords if kw.lower() in text_lower)
            if score > best_score:
                best_score = score
                best_match = slug

        return best_match if best_score > 0 else "boshqa-mahsulot-va-xizmatlar"
