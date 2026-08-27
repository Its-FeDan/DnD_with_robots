import base64
import uuid
import os
from pathlib import Path
from config import config
from services.openrouter_client import openrouter_client


class ImageService:
    """Service for generating and saving images"""

    def __init__(self):
        # Ensure assets directory exists
        Path(config.ASSETS_DIR).mkdir(parents=True, exist_ok=True)

    async def generate_and_save_avatar(self, description: str, character_name: str) -> str:
        """
        Generate an avatar image and save it
        Returns the relative URL path to the image
        """
        try:
            # Generate image prompt
            prompt = (
                f"Square 1:1 character portrait of {character_name}, {description}, "
                "RPG bust shot, centered face, head and shoulders, no text, no gore, no violence"
            )

            image_data = await openrouter_client.generate_image(prompt, size="1024x1024")

            if not image_data:
                prompt = (
                    f"Square 1:1 portrait of {character_name}, fantasy RPG character, "
                    "bust shot, centered face, no text"
                )
                image_data = await openrouter_client.generate_image(prompt, size="1024x1024")

            if not image_data:
                return self._get_placeholder_avatar()

            # Save image
            filename = f"avatar_{character_name.replace(' ', '_')}_{uuid.uuid4().hex[:8]}.png"
            filepath = Path(config.ASSETS_DIR) / filename

            # Handle base64 or URL
            if image_data.startswith("http"):
                # It's a URL, download it
                import httpx
                async with httpx.AsyncClient() as client:
                    response = await client.get(image_data)
                    response.raise_for_status()
                    with open(filepath, "wb") as f:
                        f.write(response.content)
            else:
                # It's base64
                image_bytes = base64.b64decode(image_data)
                with open(filepath, "wb") as f:
                    f.write(image_bytes)

            return f"/assets/{filename}"

        except Exception as e:
            print(f"Error generating avatar: {e}")
            return self._get_placeholder_avatar()

    async def generate_and_save_background(self, description: str, location_name: str) -> str:
        """
        Generate a background image and save it
        Returns the relative URL path to the image
        """
        try:
            # Generate image prompt
            prompt = f"{description}, fantasy landscape, RPG game background, wide shot, detailed environment"

            # Generate image
            image_data = await openrouter_client.generate_image(prompt)

            if not image_data:
                return self._get_placeholder_background()

            # Save image
            filename = f"bg_{location_name.replace(' ', '_')}_{uuid.uuid4().hex[:8]}.png"
            filepath = Path(config.ASSETS_DIR) / filename

            # Handle base64 or URL
            if image_data.startswith("http"):
                # It's a URL, download it
                import httpx
                async with httpx.AsyncClient() as client:
                    response = await client.get(image_data)
                    response.raise_for_status()
                    with open(filepath, "wb") as f:
                        f.write(response.content)
            else:
                # It's base64
                image_bytes = base64.b64decode(image_data)
                with open(filepath, "wb") as f:
                    f.write(image_bytes)

            return f"/assets/{filename}"

        except Exception as e:
            print(f"Error generating background: {e}")
            return self._get_placeholder_background()

    async def generate_and_save_icon(self, description: str, icon_type: str) -> str:
        """
        Generate an icon image and save it
        Returns the relative URL path to the image
        """
        try:
            # Generate image prompt
            prompt = f"{description}, game icon, simple, clear, fantasy RPG style"

            # Generate image
            image_data = await openrouter_client.generate_image(prompt)

            if not image_data:
                return self._get_placeholder_icon()

            # Save image
            filename = f"icon_{icon_type}_{uuid.uuid4().hex[:8]}.png"
            filepath = Path(config.ASSETS_DIR) / filename

            # Handle base64 or URL
            if image_data.startswith("http"):
                # It's a URL, download it
                import httpx
                async with httpx.AsyncClient() as client:
                    response = await client.get(image_data)
                    response.raise_for_status()
                    with open(filepath, "wb") as f:
                        f.write(response.content)
            else:
                # It's base64
                image_bytes = base64.b64decode(image_data)
                with open(filepath, "wb") as f:
                    f.write(image_bytes)

            return f"/assets/{filename}"

        except Exception as e:
            print(f"Error generating icon: {e}")
            return self._get_placeholder_icon()

    def _get_placeholder_avatar(self) -> str:
        """Return placeholder avatar URL"""
        return "/assets/placeholder_avatar.png"

    def _get_placeholder_background(self) -> str:
        """Return placeholder background URL"""
        return "/assets/placeholder_background.png"

    def _get_placeholder_icon(self) -> str:
        """Return placeholder icon URL"""
        return "/assets/placeholder_icon.png"


# Global instance
image_service = ImageService()
