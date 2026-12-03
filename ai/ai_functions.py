import requests
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ai.knowledge_base import appliance_energy_knowledge

#Calculate energy usage
def calculate_energy(appliances):
    if not appliances:
        return pd.DataFrame(),0,0 #handles empty dataframe
    
    data=pd.DataFrame(appliances)
#==============================================================
# Ensures that values are numeric values    
#==============================================================    
    data["quantity"] = pd.to_numeric(
        data["quantity"]
    )

    data["kilowatts per hour"] = pd.to_numeric(
        data["kilowatts per hour"]
    )

    data["hours"] = pd.to_numeric(
        data["hours"]
    )
#=========================================================================
    data["daily_kwh"]= data["quantity"] * data["kilowatts per hour"] * data["hours"]# add new column "daily_kwh" and multiply to get value
    data["monthly_kwh"]=data["daily_kwh"] * 30

    total_daily_kwh=data["daily_kwh"].sum()
    total_monthly_kwh=data["monthly_kwh"].sum()

    data["percentage"]=(data["daily_kwh"] / total_daily_kwh * 100 #calculate daily percentage
    if total_daily_kwh > 0 else 0) # prevents error by setting percentage to 0

    data=data.sort_values("daily_kwh", ascending= False) #sorts values by daily_kwh in descending order
    return data, total_daily_kwh, total_monthly_kwh

#Use Term Frequency- Inverse Document Frequency (TF- IDF) to retrieve info
def retrieve_information(question):
    documents= [" ".join(item["keywords"]) + " " + item["text"] 
                for item in appliance_energy_knowledge] #retrieves info under text
    vectorizer=TfidfVectorizer(stop_words="english", #stop_words="english" ignores filler words like "the" "is" etc.
                               ngram_range=(1,2))    #look at both one word term and two word phrases e.g "air", "air conditioner"
    
    document_vectors= vectorizer.fit_transform(documents) #fit-learns rare and common words, transform-turns dot fit info into column blueprint with rarity ratings
    question_vector= vectorizer.transform([question]) #converts question rarity to matrix table

    scores=cosine_similarity(
        question_vector,
        document_vectors).flatten()# compares similarity between question and documents, .flatten()changes multidimensional structure like a table to a 1D structure

    best_indeces= scores.argsort()[::-1][:3]# finds the three most relevant documents
                                            # argsort sorts from lowest to highest with indeces, [::-1]-reverses the list,[:3]-returns top 3
    results=[]
    for index in best_indeces:
        if scores[index] > 0:
            results.append({
                "topic": appliance_energy_knowledge[index]["topic"],
                "keywords": appliance_energy_knowledge[index]["keywords"],
                "text": appliance_energy_knowledge[index]["text"]
                # "scores": float(scores[index]) #shows the similarity score
            })
    return results

# Generate personalized energy-saving tips
def generate_tips(data, max_tips=10):
    tips = []
    if data.empty:
        return tips

    # Sort appliances by highest energy consumption
    data = data.sort_values(
        "daily_kwh",
        ascending=False
    )

    for index, appliance in data.iterrows():
        name = str(appliance["name"]).lower()

        percentage = float(appliance["percentage"])
        daily_kwh = float(appliance["daily_kwh"])

        # Get actual operating hours
        hours = float(appliance["hours"])

        appliance_tips = []

        # --------------------------------
        # AIR CONDITIONER
        # --------------------------------
        if "air conditioner" in name or name == "ac":
            if hours >= 8:
                appliance_tips.append(
                    "Your air conditioner operates for "
                    f"{hours:.1f} hours daily. Consider reducing "
                    "unnecessary operating hours."
                )
            if percentage >= 20:
                appliance_tips.append(
                    "Your air conditioner contributes "
                    f"{percentage:.1f}% of household electricity "
                    "usage. Keep doors and windows closed "
                    "while cooling."
                )

            appliance_tips.append(
                "Clean air conditioner filters regularly "
                "to maintain efficient operation."
            )

        # --------------------------------
        # REFRIGERATOR
        # --------------------------------
        elif "refrigerator" in name or "fridge" in name:

            if percentage >= 20:
                appliance_tips.append(
                    "Your refrigerator accounts for "
                    f"{percentage:.1f}% of household usage. "
                    "Check door seals and avoid opening "
                    "the door unnecessarily."
                )

            appliance_tips.append(
                "Allow sufficient ventilation around "
                "your refrigerator."
            )

        # --------------------------------
        # TELEVISION
        # --------------------------------
        elif "television" in name or name == "tv":
            if hours >= 6:
                appliance_tips.append(
                    f"Your television operates for {hours:.1f} "
                    "hours daily. Reduce unnecessary viewing "
                    "time and switch it off when not in use."
                )

            appliance_tips.append(
                "Avoid leaving your television on standby "
                "unnecessarily."
            )

        # --------------------------------
        # WASHING MACHINE
        # --------------------------------
        elif "washing machine" in name:

            appliance_tips = [
                "Wash full loads where practical.",
                "Use cold-water washing cycles when suitable."
            ]

        # --------------------------------
        # LIGHTING
        # --------------------------------
        elif "light" in name or "bulb" in name:
            if hours >= 8:
                appliance_tips.append(
                    f"Your lighting operates for {hours:.1f} "
                    "hours daily. Turn off lights in "
                    "unoccupied rooms."
                )

            appliance_tips.append(
                "Replace inefficient bulbs with LED bulbs."
            )

        # --------------------------------
        # ELECTRIC IRON
        # --------------------------------
        elif "iron" in name:

            appliance_tips = [
                "Iron several clothing items in one session.",
                "Unplug the iron after use."
            ]

        # --------------------------------
        # FAN
        # --------------------------------
        elif "fan" in name:
            if hours >= 8:
                appliance_tips.append(
                    f"Your fan operates for {hours:.1f} hours "
                    "daily. Switch it off when the room "
                    "is unoccupied."
                )

            appliance_tips.append(
                "Use fans to improve air circulation "
                "and comfort."
            )

        # --------------------------------
        # WATER HEATER
        # --------------------------------
        elif "water heater" in name:
            appliance_tips = [
                "Avoid heating water unnecessarily.",
                "Use appropriate water temperature settings."
            ]

        # --------------------------------
        # OTHER APPLIANCES
        # --------------------------------
        else:

            appliance_tips = [
                "Switch off this appliance when it is "
                "not needed.",
                "Check whether the appliance has "
                "energy-saving settings."
            ]

        # --------------------------------
        # DETERMINE PRIORITY
        # --------------------------------
        if percentage >= 30:
            priority = "High"

            reason = (
                f"This appliance accounts for "
                f"{percentage:.1f}% of your household "
                "electricity consumption."
            )

        elif percentage >= 15:
            priority = "Medium"

            reason = (
                f"This appliance contributes "
                f"{percentage:.1f}% of your household "
                "electricity consumption."
            )

        else:
            priority = "Low"

            reason = (
                f"This appliance contributes "
                f"{percentage:.1f}% of your household "
                "electricity consumption."
            )

        # --------------------------------
        # STORE PERSONALIZED RECOMMENDATIONS
        # --------------------------------
        for tip in appliance_tips:

            tips.append({
                "appliance": appliance["name"],
                "percentage": percentage,
                "daily_kwh": daily_kwh,
                "priority": priority,
                "reason": reason,
                "tip": tip
            })

    # --------------------------------
    # SORT BY HIGHEST CONSUMPTION
    # --------------------------------
    tips.sort(
        key=lambda x: x["percentage"],
        reverse=True
    )

    # --------------------------------
    # REMOVE DUPLICATES
    # --------------------------------
    unique_tips = []
    seen = set()

    for tip in tips:

        key = (
            tip["appliance"].lower(),
            tip["tip"].lower()
        )

        if key not in seen:
            unique_tips.append(tip)
            seen.add(key)

    # --------------------------------
    # ADD GENERAL TIPS IF NECESSARY
    # --------------------------------
    general_tips = [
        "Monitor your household electricity "
        "consumption regularly.",

        "Switch off appliances when they "
        "are not needed.",

        "Maintain household appliances regularly.",

        "Compare energy labels before purchasing "
        "new appliances."
    ]

    for general_tip in general_tips:
        if len(unique_tips) >= max_tips:
            break

        unique_tips.append({
            "appliance": "General",
            "percentage": 0,
            "daily_kwh": 0,
            "priority": "General",
            "reason": (
                "This recommendation can help "
                "improve overall household energy efficiency."
            ),
            "tip": general_tip
        })

    return unique_tips[:max_tips]


def ask_ai(question, data, daily_usage, monthly_usage):
    knowledge = retrieve_information(question)

    retrieved_text = ""
    for item in knowledge:
        retrieved_text = retrieved_text + f"""
        Topic: {item['topic']}
        keywords: {item['keywords']}
        Information: {item['text']}

        """
    
    household_data = data[    #appliance info
        [
            "name",
            "daily_kwh",
            "monthly_kwh",
            "percentage"
        ]
    ].to_string(index=False) #converts table to plain text for easier insertion in prompt

    #AI prompt
    prompt = f"""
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

    RETRIEVED ENERGY KNOWLEDGE:
    {retrieved_text}

    USER QUESTION:
    {question}

    Give a helpful, clear and practical answer.

    Explain technical terms in simple language.

    Recommend realistic ways to reduce electricity usage.

    If the information is insufficient, explain what is missing.

    Do not pretend that missing information was recieved.

    If the question is unrelated to household energy, politely explain the advisor's purpose.
    """

    # Send the prompt to Ollama
    response = requests.post(
        "http://localhost:11434/api/generate",

        json={
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False  #only sends text when response is fully generated
        },
        timeout=120
    )
    response.raise_for_status()  # checks for connection errors

    answer = response.json()["response"] # get the AI-generated answer

    return answer
