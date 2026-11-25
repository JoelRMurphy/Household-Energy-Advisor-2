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

# Generate 10 energy saving tips
def generate_tips(data):
    tips=[]
    for index, appliance in data.iterrows(): #python expect two results so index placeholder for second variable
        name=appliance ["name"].lower()
        percentage= appliance["percentage"]
        appliance_tips= []

        if "air conditioner" in name or name == "ac":
            appliance_tips=[
                "Reduce unnecessary air conditioning hours.",
                "Set a comfortable temperature.",
                "Clean air conditioner filters regularly.",
                "Keep doors and windows closed.",
                "Use fans to improve air circulation."
            ]

        elif "refrigerator" in name or "fridge" in name:
            appliance_tips=[
                "Avoid opening the refrigerator unnecessarily.",
                "Check refrigerator door seals.",
                "Allow sufficient ventilation around the fridge.",
                "Avoid placing hot food inside.",
                "Check the refrigerator temperature setting."
            ]

        elif "television" in name or name == "tv":
            appliance_tips=[
                "Turn off televisions when nobody is watching.",
                "Avoid unnecessary standby operation."
            ]

        elif "washing machine" in name:
            appliance_tips=[
                "Wash full loads when practical.",
                "Use cold-water washing cycles when suitable."
            ]

        elif "light" in name:
            appliance_tips=[
                "Replace inefficient light bulbs with LED bulbs.",
                "Turn off lights in empty rooms."
            ]

        elif "iron" in name:
            appliance_tips= [
                "Iron several clothing items in one session.",
                "Unplug the iron after use."
            ]

        elif "fan" in name:
            appliance_tips=[
                "Turn off fans in unoccupied rooms.",
                "Use fans to improve air circulation."
            ]

        elif "water heater" in name:

            appliance_tips=[
                "Avoid heating water unnecessarily.",
                "Use appropriate water temperature settings."
            ]
        for tip in appliance_tips:
            tips.append({
                "appliance": appliance["name"],
                "percentage":percentage,
                "tip": tip
            })

    tips.sort(key=lambda x:x["percentage"],reverse=True)#sort by electricity contribution
                                                        #reverse=True- highest first
    unique_tips=[]
    seen=set() #made as a set to prevent duplicates
    for tip in tips:
        if tip["tip"] not in seen:
            unique_tips.append(tip)
            seen.add(tip["tip"])

    general_tips = [
        "Switch off appliances when not needed.",
        "Monitor your electricity consumption weekly.",
        "Maintain appliances regularly.",
        "Compare energy labels before buying appliances.",
        "Monitor your highest-consuming appliances."
    ]
    for tip in general_tips: #loop through general_tips list
        if len(unique_tips)>= 10: #stops if 10 tips gathered
            break

        if tip not in seen:
            unique_tips.append({
                "appliance": "General",
                "percentage": 0,
                "tip":tip
            })
            seen.add(tip)
    return unique_tips

#call ollama using Retrieval Augmented Generation(RAG)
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
