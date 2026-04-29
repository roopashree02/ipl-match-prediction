import requests

# Paste your API key here
API_KEY = "f51ea276-71bd-4043-a454-159d25245fb3"

# CricAPI endpoint
url = f"https://api.cricapi.com/v1/currentMatches?apikey={API_KEY}&offset=0"

response = requests.get(url)

data = response.json()

print("\n=== LIVE IPL MATCHES ===\n")

if data["status"] != "success":
    print("API Error")
    print(data)
else:
    matches = data["data"]

    if not matches:
        print("No live matches currently available")
    else:
        for match in matches:
            print("Match Name:", match.get("name"))
            print("Match Status:", match.get("status"))
            print("Venue:", match.get("venue"))
            print("Date:", match.get("date"))
            print("Teams:", match.get("teams"))

            print("\nScore:")

            if "score" in match and match["score"]:
                for score in match["score"]:
                    print(
                        f"{score.get('inning')} → "
                        f"{score.get('r')}/{score.get('w')} "
                        f"in {score.get('o')} overs"
                    )
            else:
                print("Score not available")

            print("\n" + "=" * 50 + "\n")