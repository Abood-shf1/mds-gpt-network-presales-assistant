from datetime import datetime

from presales_assistant import (
    BASE_DIR,
    load_finetuned_model,
    search_products,
    build_product_context,
    build_prompt,
    generate_recommendation,
    build_deterministic_report,
)


TEST_CASES_FILE = BASE_DIR / "data" / "test_cases" / "presales_requirements.txt"
OUTPUT_DIR = BASE_DIR / "outputs" / "batch_presales_tests"


def load_test_cases():
    with open(TEST_CASES_FILE, "r", encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]


def clean_unsafe_phrases(text):
    unsafe_phrases = [
        "validated last verified date",
        "confirmed as compatible",
        "validated against",
        "approved solution",
        "final solution",
        "confirmed solution",
        "validated solution",
    ]

    for phrase in unsafe_phrases:
        text = text.replace(phrase, "requires validation against")

    return text


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading fine-tuned model once for batch testing...")
    tokenizer, model = load_finetuned_model()

    test_cases = load_test_cases()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = OUTPUT_DIR / f"batch_presales_test_{timestamp}.md"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("# Batch Pre-Sales Assistant Test\n\n")

        for index, customer_requirement in enumerate(test_cases, start=1):
            print("=" * 100)
            print(f"Test Case {index}: {customer_requirement}")

            search_results = search_products(customer_requirement, top_k=3)
            product_context = build_product_context(search_results)
            prompt = build_prompt(customer_requirement, product_context)

            model_summary = generate_recommendation(tokenizer, model, prompt)
            model_summary = clean_unsafe_phrases(model_summary)

            final_answer = build_deterministic_report(
                customer_requirement=customer_requirement,
                search_results=search_results,
                model_summary=model_summary,
            )

            file.write("\n\n---\n\n")
            file.write(f"# Test Case {index}\n\n")
            file.write(final_answer)
            file.write("\n")

            print("Done.")

    print("\nBatch test completed.")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()