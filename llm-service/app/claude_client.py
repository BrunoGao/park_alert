"""
Claude API Client
Handles communication with Anthropic Claude or OpenRouter
"""
import os
from typing import List, Optional
from loguru import logger
from anthropic import Anthropic
import json


class ClaudeClient:
    """Client for interacting with Claude API"""

    def __init__(self):
        """Initialize Claude client"""
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.openrouter_key = os.getenv("OPENROUTER_API_KEY")

        if self.api_key:
            # Use Anthropic Claude directly
            self.client = Anthropic(api_key=self.api_key)
            self.provider = "anthropic"
            self.model = "claude-3-5-sonnet-20241022"
            logger.info("Initialized Anthropic Claude client")
        elif self.openrouter_key:
            # Use OpenRouter
            self.client = None
            self.provider = "openrouter"
            self.model = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3-sonnet")
            logger.info("Initialized OpenRouter client")
        else:
            logger.warning("No API key found. Claude client will not be functional.")
            self.client = None
            self.provider = None

    def call_claude(
        self,
        messages: List[dict],
        system: Optional[str] = None,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> str:
        """
        Call Claude API with messages

        Args:
            messages: List of message dicts with 'role' and 'content'
            system: System prompt
            max_tokens: Maximum tokens in response
            temperature: Temperature for generation

        Returns:
            Generated text response

        Raises:
            ValueError: If no API key configured
            Exception: If API call fails
        """
        if not self.provider:
            raise ValueError("No API key configured for Claude")

        try:
            if self.provider == "anthropic":
                return self._call_anthropic(messages, system, max_tokens, temperature)
            elif self.provider == "openrouter":
                return self._call_openrouter(messages, system, max_tokens, temperature)
            else:
                raise ValueError(f"Unknown provider: {self.provider}")

        except Exception as e:
            logger.error(f"Claude API call failed: {e}")
            raise

    def _call_anthropic(
        self,
        messages: List[dict],
        system: Optional[str],
        max_tokens: int,
        temperature: float
    ) -> str:
        """Call Anthropic Claude API"""
        params = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": messages
        }

        if system:
            params["system"] = system

        response = self.client.messages.create(**params)

        # Extract text from response
        if response.content and len(response.content) > 0:
            return response.content[0].text
        else:
            raise Exception("Empty response from Claude")

    def _call_openrouter(
        self,
        messages: List[dict],
        system: Optional[str],
        max_tokens: int,
        temperature: float
    ) -> str:
        """Call OpenRouter API"""
        import requests

        # Add system message if provided
        api_messages = messages.copy()
        if system:
            api_messages.insert(0, {"role": "system", "content": system})

        headers = {
            "Authorization": f"Bearer {self.openrouter_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": api_messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )

        response.raise_for_status()
        result = response.json()

        if "choices" in result and len(result["choices"]) > 0:
            return result["choices"][0]["message"]["content"]
        else:
            raise Exception("Empty response from OpenRouter")

    def format_event_for_prompt(self, event: dict) -> str:
        """
        Format event data for LLM prompt

        Args:
            event: Event dictionary

        Returns:
            Formatted event description
        """
        parts = [
            f"事件ID: {event.get('event_id', 'N/A')}",
            f"事件类型: {event.get('event_type', 'N/A')}",
            f"设备ID: {event.get('source_device_id', 'N/A')}",
            f"时间: {event.get('timestamp', 'N/A')}",
            f"置信度: {event.get('confidence', 0) * 100:.1f}%",
        ]

        # Add location if available
        location = event.get('location', {})
        if location and location.get('area_name'):
            parts.append(f"位置: {location.get('area_name')}")

        # Add extra info if available
        extra = event.get('extra', {})
        if extra:
            parts.append(f"附加信息: {json.dumps(extra, ensure_ascii=False)}")

        return "\n".join(parts)


# Global client instance
claude_client = ClaudeClient()
