import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_api():
    print("--- 1. Testing Root ---")
    r = requests.get("http://localhost:5000/")
    print("Root response:", r.json())
    assert r.status_code == 200

    print("\n--- 2. Testing Analyze Endpoint ---")
    resume_sample = """RAHUL SHARMA
Full Stack Software Developer
Skills: Java, SQL, HTML, CSS, JavaScript, React.js, Node.js
Experience: Software Intern building web applications."""
    
    r_analyze = requests.post(f"{BASE_URL}/analyze", json={"resumeText": resume_sample})
    print("Analyze status:", r_analyze.status_code)
    print("Analyze response:", r_analyze.json())
    assert r_analyze.status_code == 200
    profile_data = r_analyze.json()["data"]

    print("\n--- 3. Testing Match Endpoint ---")
    job_sample = """We are looking for a Java Developer with knowledge of Java, Spring Boot, MySQL, REST APIs and Git."""
    
    match_payload = {
        "resumeText": resume_sample,
        "jobDescription": job_sample,
        "parsedProfile": profile_data
    }
    r_match = requests.post(f"{BASE_URL}/match", json=match_payload)
    print("Match status:", r_match.status_code)
    if r_match.status_code != 200:
        print("Match error body:", r_match.text)
    assert r_match.status_code == 200
    print("Match response:", json.dumps(r_match.json(), indent=2))
    match_data = r_match.json()["data"]
    assert "matchScore" in match_data
    assert "matchedSkills" in match_data
    assert "missingSkills" in match_data

    print("\n--- 4. Testing History Endpoint ---")
    r_hist = requests.get(f"{BASE_URL}/history")
    print("History status:", r_hist.status_code)
    assert r_hist.status_code == 200
    hist_data = r_hist.json()["data"]
    print("History count:", len(hist_data))
    assert len(hist_data) > 0

    item_id = hist_data[0]["id"]
    print(f"\n--- 5. Testing History Detail Endpoint (ID: {item_id}) ---")
    r_detail = requests.get(f"{BASE_URL}/history/{item_id}")
    print("History detail status:", r_detail.status_code)
    assert r_detail.status_code == 200

    print("\n[SUCCESS] ALL BACKEND API TESTS PASSED PERFECTLY!")

if __name__ == "__main__":
    test_api()
