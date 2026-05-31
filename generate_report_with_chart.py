import os
import requests
import json
import matplotlib.pyplot as plt
from datetime import datetime

TRENDSMCP_API_KEY = os.environ.get('TRENDSMCP_API_KEY')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

print("Clés chargées avec succès" if TRENDSMCP_API_KEY and GEMINI_API_KEY else "Erreur clés")

url = "https://api.trendsmcp.ai/api"
headers = {"Authorization": f"Bearer {TRENDSMCP_API_KEY}", "Content-Type": "application/json"}

def get_trends(keyword, source):
    data = {"source": source, "keyword": keyword}
    response = requests.post(url, json=data, headers=headers)
    body_str = response.json()["body"]
    return json.loads(body_str)

sources = {"amazon": "laptop", "google shopping": "sneakers", "youtube": "gaming mouse review"}
results = {}

for source, keyword in sources.items():
    try:
        data = get_trends(keyword, source)
        if data:
            results[source] = data[-1]["value"]
            print(f"✅ {source}: {results[source]}")
    except Exception as e:
        results[source] = None
        print(f"❌ {source}: {e}")

gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
prompt = f"Analyze e-commerce trends: Amazon laptop {results.get('amazon', 'N/A')}, Google Shopping sneakers {results.get('google shopping', 'N/A')}, YouTube gaming mouse {results.get('youtube', 'N/A')}. Give 1 sentence summary and 1 recommendation."

try:
    response = requests.post(gemini_url, json={"contents": [{"parts": [{"text": prompt}]}]})
    analysis = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    print(f"\n💡 Gemini:\n{analysis}")
except Exception as e:
    analysis = f"Erreur: {e}"

platforms = list(results.keys())
values = [results.get(p, 0) for p in platforms]

plt.figure(figsize=(8, 5))
bars = plt.bar(platforms, values, color=['#ff9900', '#4285f4', '#ff0000'])
plt.title('Weekly E-commerce Trends by Platform')
plt.ylabel('Interest Score (0-100)')
plt.ylim(0, 100)
for bar, val in zip(bars, values):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, str(val), ha='center')
plt.savefig('trends_chart.png')
print("📊 Graphique généré: trends_chart.png")

readme = f"""# E-commerce Trends Report

| Platform | Keyword | Score |
|----------|---------|-------|
| Amazon | laptop | {results.get('amazon', 'N/A')} |
| Google Shopping | sneakers | {results.get('google shopping', 'N/A')} |
| YouTube | gaming mouse review | {results.get('youtube', 'N/A')} |

![Chart](trends_chart.png)

**AI Analysis:** {analysis}

---
Generated on {datetime.now()}
"""

with open("README.md", "w") as f:
    f.write(readme)
print("✅ README.md généré")
