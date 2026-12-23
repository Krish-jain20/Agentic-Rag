"""Downloads the embedding model once, while the Docker image is built."""

from huggingface_hub import snapshot_download

from app.config import Settings

if __name__ == "__main__":
    settings = Settings()
    snapshot_download(
        settings.embedding_model,
        revision=settings.embedding_revision,
        ignore_patterns=["onnx/*", "*.bin"],  # the same weights in other formats
    )
