import argparse
import getpass

from openai import OpenAI

from app.config import Settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Check OpenAI-compatible embedding availability.")
    parser.add_argument("--prompt-api-key", action="store_true", help="Prompt for API key in the terminal.")
    args = parser.parse_args()

    settings = Settings()
    api_key = settings.embedding_api_key
    if args.prompt_api_key and not api_key:
        api_key = getpass.getpass("DashScope API key: ")

    if not api_key:
        raise SystemExit("Missing EMBEDDING_API_KEY or DASHSCOPE_API_KEY in .env")
    if not settings.embedding_base_url:
        raise SystemExit("Missing EMBEDDING_BASE_URL or LLM_BASE_URL in .env")
    if not settings.embedding_model:
        raise SystemExit("Missing EMBEDDING_MODEL in .env")

    client = OpenAI(api_key=api_key, base_url=settings.embedding_base_url)
    response = client.embeddings.create(
        model=settings.embedding_model,
        input="合同审查 embedding 连通性测试",
    )
    vector = response.data[0].embedding
    print(f"embedding_model={settings.embedding_model}")
    print(f"embedding_dimension={len(vector)}")
    print("embedding_status=ok")


if __name__ == "__main__":
    main()