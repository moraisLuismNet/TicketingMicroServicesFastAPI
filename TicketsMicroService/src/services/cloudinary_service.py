import logging
import os

from cloudinary import config, uploader

from src.core.config.settings import settings

logger = logging.getLogger(__name__)

config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET,
)


class CloudinaryService:
    def upload_image(self, file_path: str) -> str:
        try:
            result = uploader.upload(file_path, folder="ticketing_app")
            if os.path.exists(file_path):
                os.remove(file_path)
            return result["secure_url"]
        except Exception as e:
            logger.error("Cloudinary upload error: %s", e)
            raise Exception("Failed to upload image to Cloudinary")

    def delete_image(self, public_id: str) -> None:
        try:
            uploader.destroy(public_id)
        except Exception as e:
            logger.error("Cloudinary delete error: %s", e)
