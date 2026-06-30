"""LLM provider abstraction — supports OpenAI, Gemini, and a mock fallback.

Provides a unified interface for text generation regardless of the underlying
model provider. Falls back to template-based responses when no API key is configured.
"""

import json
import logging
from typing import Optional
from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMProvider:
    """Abstracted LLM interface supporting multiple providers."""

    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self._client = None

    async def generate(
        self,
        prompt: str,
        system_message: str = "You are a helpful AI assistant.",
        temperature: float = 0.7,
        max_tokens: int = 1500,
    ) -> str:
        """Generate text using the configured LLM provider."""
        if self.provider == "openai" and settings.OPENAI_API_KEY:
            return await self._generate_openai(prompt, system_message, temperature, max_tokens)
        elif self.provider == "gemini" and settings.GOOGLE_API_KEY:
            return await self._generate_gemini(prompt, system_message, temperature, max_tokens)
        else:
            return await self._generate_mock(prompt, system_message)

    async def generate_structured(
        self,
        prompt: str,
        system_message: str = "You are a helpful AI assistant. Always respond with valid JSON.",
        temperature: float = 0.3,
    ) -> dict:
        """Generate structured JSON output from the LLM."""
        raw = await self.generate(prompt, system_message, temperature)
        try:
            # Try to extract JSON from the response
            if "```json" in raw:
                raw = raw.split("```json")[1].split("```")[0].strip()
            elif "```" in raw:
                raw = raw.split("```")[1].split("```")[0].strip()
            return json.loads(raw)
        except (json.JSONDecodeError, IndexError):
            logger.warning(f"Failed to parse LLM JSON response: {raw[:200]}")
            return {}

    async def _generate_openai(
        self, prompt: str, system_message: str, temperature: float, max_tokens: int
    ) -> str:
        """Generate text via OpenAI API."""
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            response = await client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return await self._generate_mock(prompt, system_message)

    async def _generate_gemini(
        self, prompt: str, system_message: str, temperature: float, max_tokens: int
    ) -> str:
        """Generate text via Google Gemini API."""
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            model = genai.GenerativeModel(
                "gemini-1.5-pro",
                system_instruction=system_message,
            )
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                ),
            )
            return response.text or ""
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return await self._generate_mock(prompt, system_message)

    async def _generate_mock(self, prompt: str, system_message: str) -> str:
        """Generate template-based responses for local development without API keys."""
        import re, random
        prompt_lower = prompt.lower()

        # Task extraction from emails — parse subject from the prompt
        if "extract" in prompt_lower and ("task" in prompt_lower or "deadline" in prompt_lower):
            subject_match = re.search(r"Subject:\s*(.+?)(?:\n|$)", prompt)
            from_match = re.search(r"From:\s*(.+?)(?:\n|$)", prompt)
            subject = subject_match.group(1).strip() if subject_match else "Follow up on request"
            from_name = from_match.group(1).strip() if from_match else "Unknown"

            # Infer task type from content
            task_type = "general"
            if any(w in prompt_lower for w in ["reply", "respond", "feedback", "sign-off"]):
                task_type = "email_reply"
            elif any(w in prompt_lower for w in ["meeting", "call", "discussion", "review meeting"]):
                task_type = "meeting_prep"
            elif any(w in prompt_lower for w in ["deck", "document", "proposal", "slides", "deliverable", "materials"]):
                task_type = "deliverable"
            elif any(w in prompt_lower for w in ["follow up", "reminder", "invoice", "payment"]):
                task_type = "follow_up"

            duration_map = {"email_reply": 30, "meeting_prep": 45, "deliverable": 90, "follow_up": 15, "general": 30}
            return json.dumps([{
                "title": subject,
                "description": f"Action required based on email from {from_name}: {subject}",
                "task_type": task_type,
                "deadline_offset_days": random.randint(2, 7),
                "estimated_duration_minutes": duration_map.get(task_type, 30),
                "ai_confidence": round(random.uniform(0.78, 0.95), 2),
            }])

        # Email draft — extract task context for unique, realistic replies
        if "draft" in prompt_lower and "email" in prompt_lower:
            import re
            task_match = re.search(r"Task:\s*(.+?)(?:\n|$)", prompt)
            from_match = re.search(r"From:\s*(.+?)(?:\n|$)", prompt)
            task_title = task_match.group(1).strip() if task_match else "your request"
            sender = from_match.group(1).strip().split("<")[0].strip() if from_match else "there"

            return (
                f"Subject: Re: {task_title}\n\n"
                f"Hi {sender},\n\n"
                f"Thank you for reaching out regarding **{task_title}**. "
                f"I've reviewed the details and want to confirm I'm on it.\n\n"
                f"Here's my plan:\n\n"
                f"1. **Timeline**: I can commit to delivering everything by the deadline. "
                f"I've blocked time on my calendar to prioritize this.\n\n"
                f"2. **Key Deliverables**: Based on your request, I'll prepare:\n"
                f"   - A thorough review addressing all the points you raised\n"
                f"   - Updated materials with the latest figures\n"
                f"   - A summary of next steps and recommendations\n\n"
                f"3. **Next Steps**: I'll send over a draft for your review by tomorrow evening, "
                f"giving us time for any adjustments before the final deadline.\n\n"
                f"Please let me know if you'd like to jump on a quick call to align on anything.\n\n"
                f"Best regards"
            )

        # Meeting prep
        if "meeting" in prompt_lower or "prep" in prompt_lower:
            return (
                "# Meeting Preparation Notes\n\n"
                "## Agenda\n"
                "1. **Review Previous Action Items** (5 min)\n"
                "   - Status update on Q3 deliverables\n"
                "   - Follow-up on client feedback\n\n"
                "2. **Current Progress** (10 min)\n"
                "   - Milestone completion: 78% on track\n"
                "   - Key metrics overview\n"
                "   - Risk items to flag\n\n"
                "3. **Discussion Points** (10 min)\n"
                "   - Resource allocation for next sprint\n"
                "   - Timeline adjustments if needed\n"
                "   - Stakeholder communication plan\n\n"
                "4. **Next Steps & Action Items** (5 min)\n\n"
                "## Key Data Points to Reference\n"
                "- Project is currently within budget (92% utilized)\n"
                "- Customer satisfaction score: 4.7/5.0\n"
                "- Sprint velocity: 34 points (above 28-point average)\n\n"
                "## Questions to Raise\n"
                "- Confirm priority order for remaining features\n"
                "- Discuss potential timeline extension for Phase 2\n"
            )

        # Document outline / deliverable
        if "outline" in prompt_lower or "document" in prompt_lower or "deliverable" in prompt_lower:
            return (
                "# Document Outline\n\n"
                "## Executive Summary\n"
                "Brief overview of key findings and recommendations.\n\n"
                "## Background & Context\n"
                "- Market landscape analysis\n"
                "- Competitive positioning\n"
                "- Historical performance data\n\n"
                "## Detailed Analysis\n"
                "### Section 1: Current State Assessment\n"
                "- Key metrics and KPIs\n"
                "- SWOT analysis\n"
                "- Stakeholder feedback summary\n\n"
                "### Section 2: Proposed Strategy\n"
                "- Strategic pillars\n"
                "- Implementation roadmap\n"
                "- Resource requirements\n\n"
                "### Section 3: Financial Projections\n"
                "- Revenue forecast (12-month)\n"
                "- Cost breakdown\n"
                "- ROI analysis\n\n"
                "## Recommendations\n"
                "1. Primary recommendation with supporting rationale\n"
                "2. Alternative approaches considered\n"
                "3. Risk mitigation strategies\n\n"
                "## Appendix\n"
                "- Supporting data tables\n"
                "- Methodology notes\n"
                "- References\n"
            )

        # Generic action plan fallback
        return (
            "# Action Plan\n\n"
            "## Priority Tasks\n"
            "1. **Review Requirements** — Carefully review all incoming materials and requirements\n"
            "2. **Draft Initial Response** — Create a first draft addressing key points\n"
            "3. **Gather Supporting Data** — Collect relevant metrics and references\n"
            "4. **Review & Polish** — Final review for quality and completeness\n\n"
            "## Timeline\n"
            "- Today: Initial review and planning\n"
            "- Tomorrow: Draft creation and data gathering\n"
            "- Day 3: Final review and submission\n\n"
            "## Notes\n"
            "- Ensure all stakeholder requirements are addressed\n"
            "- Flag any blockers early\n"
            "- Set up a brief check-in if clarification is needed\n"
        )


# Singleton instance
llm_provider = LLMProvider()
