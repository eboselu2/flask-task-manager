import requests

url = "https://openrouter.ai/api/v1/chat/completions"
headers = {
    "Authorization": "Bearer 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",
    "Content-Type": "application/json"
}

user_goal = input("What's your goal?")
data = {
    "model": "mistralai/mixtral-8x7b-instruct",
    "messages": [
        {"role": "system", "content": "You are a helpful goal-planning assistant."},
        {"role": "user", "content": f"My goal is to: {user_goal}. Give a week-by-week plan, with 3 action points per week. Format it clearly and motivate the user."    }
    ]
}

response = requests.post(url, headers=headers, json=data)
print(response.json()["choices"][0]["message"]["content"])
