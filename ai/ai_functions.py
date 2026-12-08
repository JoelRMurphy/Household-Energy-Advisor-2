import ollama
import json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from services.storage import get_records

from ai.knowledge_base import appliance_energy_knowledge


# Calculate energy usage
def calculate_energy(appliances):
    if not appliances:
        return pd.DataFrame(), 0, 0

    data = pd.DataFrame(appliances)

    # Support the existing Appliance Manager column name
    if "kilowatts" not in data.columns:
        data["kilowatts"] = data["kilowatts per hour"]

    # Convert values to numbers
    data["quantity"] = pd.to_numeric(data["quantity"])
    data["kilowatts"] = pd.to_numeric(data["kilowatts"])
    data["hours"] = pd.to_numeric(data["hours"])

    # Calculate energy consumption
    data["daily_kwh"] = (
        data["quantity"]
        * data["kilowatts"]
        * data["hours"]
    )

    data["monthly_kwh"] = data["daily_kwh"] * 30

    total_daily_kwh = data["daily_kwh"].sum()
    total_monthly_kwh = data["monthly_kwh"].sum()

    # Calculate percentage of household consumption
    data["percentage"] = (
        data["daily_kwh"] / total_daily_kwh * 100
        if total_daily_kwh > 0
        else 0
    )

    data = data.sort_values("daily_kwh", ascending=False)

    return data, total_daily_kwh, total_monthly_kwh


# Use Term Frequency- Inverse Document Frequency (TF- IDF) to retrieve info
def retrieve_information(question):
    documents = [
        " ".join(item["keywords"]) + " " + item["text"]
        for item in appliance_energy_knowledge
    ]  # retrieves info under text
    vectorizer = TfidfVectorizer(
        stop_words="english",  # stop_words="english" ignores filler words like "the" "is" etc.
        ngram_range=(1, 2),
    )  # look at both one word term and two word phrases e.g "air", "air conditioner"

    document_vectors = vectorizer.fit_transform(
        documents
    )  # fit-learns rare and common words, transform-turns dot fit info into column blueprint with rarity ratings
    question_vector = vectorizer.transform(
        [question]
    )  # converts question rarity to matrix table

    scores = cosine_similarity(
        question_vector, document_vectors
    ).flatten()  # compares similarity between question and documents, .flatten()changes multidimensional structure like a table to a 1D structure

    best_indeces = scores.argsort()[::-1][:3]  # finds the three most relevant documents
    # argsort sorts from lowest to highest with indeces, [::-1]-reverses the list,[:3]-returns top 3
    results = []
    for index in best_indeces:
        if scores[index] > 0:
            results.append(
                {
                    "topic": appliance_energy_knowledge[index]["topic"],
                    "keywords": appliance_energy_knowledge[index]["keywords"],
                    "text": appliance_energy_knowledge[index]["text"],
                    # "scores": float(scores[index]) #shows the similarity score
                }
            )
    return results


# Generate 10 energy saving tips
def generate_tips(data):
    tips = []
    for (
        index,
        appliance,
    ) in (
        data.iterrows()
    ):  # python expect two results so index placeholder for second variable
        name = appliance["name"].lower()
        percentage = appliance["percentage"]
        appliance_tips = []

        if "air conditioner" in name or name == "ac":
            appliance_tips = [
                "Reduce unnecessary air conditioning hours.",
                "Set a comfortable temperature.",
                "Clean air conditioner filters regularly.",
                "Keep doors and windows closed.",
                "Use fans to improve air circulation.",
            ]

        elif "refrigerator" in name or "fridge" in name:
            appliance_tips = [
                "Avoid opening the refrigerator unnecessarily.",
                "Check refrigerator door seals.",
                "Allow sufficient ventilation around the fridge.",
                "Refridgerate perishable leftovers promptly using shallow containers.",
                "Check the refrigerator temperature setting.",
            ]

        elif "television" in name or name == "tv":
            appliance_tips = [
                "Turn off televisions when nobody is watching.",
                "Avoid unnecessary standby operation.",
            ]

        elif "washing machine" in name:
            appliance_tips = [
                "Wash full loads when practical.",
                "Use cold-water washing cycles when suitable.",
            ]

        elif "light" in name:
            appliance_tips = [
                "Replace inefficient light bulbs with LED bulbs.",
                "Turn off lights in empty rooms.",
            ]

        elif "iron" in name:
            appliance_tips = [
                "Iron several clothing items in one session.",
                "Unplug the iron after use.",
            ]

        elif "fan" in name:
            appliance_tips = [
                "Turn off fans in unoccupied rooms.",
                "Use fans to improve air circulation.",
            ]

        elif "water heater" in name:

            appliance_tips = [
                "Avoid heating water unnecessarily.",
                "Use appropriate water temperature settings.",
            ]
        for tip in appliance_tips:
            tips.append(
                {"appliance": appliance["name"], "percentage": percentage, "tip": tip}
            )

    tips.sort(
        key=lambda x: x["percentage"], reverse=True
    )  # sort by electricity contribution
    # reverse=True- highest first
    unique_tips = []
    seen = set()  # made as a set to prevent duplicates
    for tip in tips:
        if tip["tip"] not in seen:
            unique_tips.append(tip)
            seen.add(tip["tip"])

    general_tips = [
        "Switch off appliances when not needed.",
        "Monitor your electricity consumption weekly.",
        "Maintain appliances regularly.",
        "Compare energy labels before buying appliances.",
        "Monitor your highest-consuming appliances.",
    ]
    for tip in general_tips:  # loop through general_tips list
        if len(unique_tips) >= 10:  # stops if 10 tips gathered
            break

        if tip not in seen:
            unique_tips.append({"appliance": "General", "percentage": 0, "tip": tip})
            seen.add(tip)
    return unique_tips[:10]


# Connect the AI to your JSON storage
def get_application_context():
    application_context = {
        "saved_calculations": get_records("calculations")[-5:],
        "energy_reminders": get_records("alerts")[-10:],
        "meter_readings": get_records("meter_readings")[-5:],
        "electricity_bills": get_records("bills")[-5:],
    }

    return json.dumps(application_context, indent=2, ensure_ascii=False)


# call ollama using Retrieval Augmented Generation(RAG)
def ask_ai(question, data, daily_usage, monthly_usage, chat_history=None):

    knowledge = retrieve_information(question)

    retrieved_text = ""

    for item in knowledge:
        retrieved_text = retrieved_text + f"""
        Topic: {item['topic']}
        keywords: {item['keywords']}
        Information: {item['text']}
        """

    # Prepare household information
    if data.empty:
        household_data = "No appliances registered."

    else:
        household_data = data[
            ["name", "daily_kwh", "monthly_kwh", "percentage"]
        ].to_string(index=False)

    # Retrieve saved application information
    application_context = get_application_context()

    # AI prompt
    system_prompt = f"""
    You are a friendly Jamaican Household Energy Advisor.

    Your job is to help households understand
    their electricity consumption.

    Explain everything in simple everyday English.

    Use the actual household information provided.

    Do not invent electricity readings or savings.

    HOUSEHOLD INFORMATION:
    {household_data}

    Total daily electricity usage:
    {daily_usage:.2f} kWh

    Total monthly electricity usage:
    {monthly_usage:.2f} kWh

    SAVED APPLICATION INFORMATION:
    {application_context}

    Appliance consumption figures are estimates.

    Do not confuse estimated appliance consumption
    with actual electricity meter readings.

    Do not present estimated energy charges as
    complete JPS electricity bills.

    Do not recommend unsafe electrical repairs.

    If no appliances are registered, explain that
    personalized consumption estimates are unavailable. 
    
    RETRIEVED ENERGY KNOWLEDGE:
    {retrieved_text}

    Give a helpful, clear and practical answer.

    Explain technical terms in simple language.

    Recommend realistic ways to reduce electricity usage.

    If the information is insufficient, explain what is missing.

    Do not pretend that missing information was recieved.

    If the question is unrelated to household energy, politely explain the advisor's purpose.
    """

    messages = [{"role": "system", "content": system_prompt}]

    # Include previous conversation messages
    if chat_history:
        messages.extend(chat_history[-10:])

    # Include the current question
    messages.append({"role": "user", "content": question})

    # Send messages to Ollama
    response = ollama.chat(
        model="qwen2.5:3b",
        messages=messages,
        options={"temperature": 0.3, "num_predict": 500},
        stream=True,
    )

    # Stream the AI response
    for chunk in response:
        yield chunk["message"]["content"]
