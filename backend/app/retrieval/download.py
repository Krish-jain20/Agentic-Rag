"""Downloads the local models once, while the Docker image is built."""

from huggingface_hub import snapshot_download

from app.config import Settings

if __name__ == "__main__":
    settings = Settings()
    for model, revision in [
        (settings.embedding_model, settings.embedding_revision),
        (settings.rerank_model, settings.rerank_revision),
        (settings.nli_model, settings.nli_revision),
    ]:
        # The files left out are the same weights in other formats
        snapshot_download(
            model,
            revision=revision,
            ignore_patterns=["onnx/*", "openvino/*", "*.bin", "*.ot", "*.h5"],
        )
