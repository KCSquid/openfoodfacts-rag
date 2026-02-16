import requests
import json
from prompts import (
    USER_PROMPT_TEMPLATE,
    REFORMATTER_PROMPT,
    USER_PROFILE_REFORMATTER_PROMPT,
    COMPARISON_PROMPT,
)


def prompt_llm_agent(prompt):
    url = "http://localhost:11434/api/generate"
    agent = "llama3.1:latest"
    payload = {"model": agent, "prompt": prompt, "temperature": 0, "think": False}

    response = requests.post(url, json=payload).text

    full_response = ""
    for line in response.strip().split("\n"):
        if line:
            data = json.loads(line)
            full_response += data.get("response", "")

    return full_response


def get_product_by_barcode(barcode):
    fields = "allergens_tags,ingredients,product_name,traces_tags,nutriments,serving_size,brands,categories"
    url = f"https://world.openfoodfacts.net/api/v2/product/{barcode}?fields={fields}"
    response = requests.get(url).json()["product"]

    return response


def get_user_information():
    with open("user.json", "r") as f:
        data = json.load(f)

    return data


def convert_user_data_to_markdown(user_data):
    formatted_prompt = USER_PROFILE_REFORMATTER_PROMPT.format(
        raw_user_profile=user_data
    )
    response = prompt_llm_agent(formatted_prompt)
    return response


def convert_food_data_to_markdown(raw_data):
    formatted_user_prompt = REFORMATTER_PROMPT.format(raw_data=raw_data)
    response = prompt_llm_agent(formatted_user_prompt)
    return response


def execute_user_prompt(product_markdown, user_data, prompt):
    formatted_user_prompt = USER_PROMPT_TEMPLATE.format(
        product_data=product_markdown, user_profile_json=user_data, user_query=prompt
    )
    response = prompt_llm_agent(formatted_user_prompt)
    return response


def ask_question_about_product(barcode, user_prompt):
    product = get_product_by_barcode(barcode)
    product_markdown = convert_food_data_to_markdown(product)

    user_data = get_user_information()
    user_markdown = convert_user_data_to_markdown(user_data)

    answer = execute_user_prompt(product_markdown, user_markdown, user_prompt)
    return answer


def execute_comparison_prompt(user_data, product_a, product_b):
    formatted_prompt = COMPARISON_PROMPT.format(
        user_profile_json=user_data,
        product_a_markdown=product_a,
        product_b_markdown=product_b,
    )
    response = prompt_llm_agent(formatted_prompt)
    return response


def compare_two_products(barcode_a, barcode_b):
    user_data = get_user_information()
    user_markdown = convert_user_data_to_markdown(user_data)

    product_a = get_product_by_barcode(barcode_a)
    product_a_markdown = convert_food_data_to_markdown(product_a)

    product_b = get_product_by_barcode(barcode_b)
    product_b_markdown = convert_food_data_to_markdown(product_b)

    response = execute_comparison_prompt(
        user_markdown, product_a_markdown, product_b_markdown
    )
    return response


def get_barcode_from_input(prompt):
    while True:
        barcode = input(prompt).strip()
        if barcode.isdigit():
            break
        print("Invalid barcode. Please enter a numeric barcode.")
    return barcode


# milk        | 6111266962187
# cheerios    |   16000435094
# froot loops |   64100595729
def main():
    while True:
        c = input(
            "Select your mode\n\n a) Analyze safety to user\n b) Ask question about product\n c) Compare two products\n\n> "
        ).lower()

        if c == "a" or c == "b":
            barcode = get_barcode_from_input("Enter product barcode: ")

            if c == "a":
                user_prompt = (
                    "Analyze if this product is safe and optimal for the user based on their profile. "
                    "Highlight any 'Dealbreakers' (allergies/restrictions) and 'Warnings' (targets)."
                )
                answer = ask_question_about_product(barcode, user_prompt)
                print(answer)
            elif c == "b":
                user_prompt = input("Enter your question about the product: ")
                answer = ask_question_about_product(barcode, user_prompt)
                print(answer)
        elif c == "c":
            barcode_a = get_barcode_from_input("First product barcode: ")
            barcode_b = get_barcode_from_input("Second product barcode: ")
            result = compare_two_products(barcode_a, barcode_b)
            print(result)
        else:
            print("Invalid option. Please select a, b, or c.")


main()
