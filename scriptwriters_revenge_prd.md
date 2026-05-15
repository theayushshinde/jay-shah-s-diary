# PRD: The Scriptwriter’s Revenge (2-Hour Prototype)

## 1. Objective
Build a functional AI pipeline that generates satirical "leaked" IPL scripts based on real-time match anomalies and fan drama.

## 2. The 2-Hour Tech Stack (GCP Centric)
| Component | Technology | Why? |
| :--- | :--- | :--- |
| **Logic/Backend** | Python 3.11 | Fastest for prototyping. |
| **AI Orchestration** | Vertex AI (Gemini 1.5 Flash) | Low latency, high context window for commentary. |
| **Data Ingestion** | Cloud Functions (Gen 2) | Serverless, handles "jugaad" scrapers easily. |
| **Real-time Store** | Firestore | No-SQL, sub-second updates for live commentary. |
| **Web UI** | Streamlit on Cloud Run | "Zero-CSS" UI that deploys in < 3 minutes. |
| **PDF Generation** | FPDF (Python Library) | Lightweight for "Leaked" document creation. |

## 3. Multi-Agent Prototype Flow (Sequential)
To save time, agents will run in a linear chain:
1. **The Scout (Data Ingestor):** Pulls Cricbuzz commentary (last 20 balls) and Reddit live thread (last 50 comments).
2. **The Analyst (Logic):** Prompts Gemini to identify "suspicious" moments (e.g., 2 dots followed by a boundary in a high-pressure over).
3. **The Scriptwriter (Creative):** Takes the "Suspicion" and writes a 3-over script formatted as a "BCCI Confidential Leak."

## 4. Implementation Plan (120 Minutes)

### Phase 1: The "Jugaad" Scrapers (0-30m)
* **Reddit:** Fetch `https://www.reddit.com/r/Cricket/comments/[THREAD_ID].json`.
* **Cricbuzz:** Basic `requests` + `BeautifulSoup` to grab the text within `.cb-col-67` class.
* Store raw strings in a single Firestore document.

### Phase 2: Vertex AI Prompting (30-70m)
* **System Prompt:** "You are a cynical IPL scriptwriter. Analyze this commentary and betting data. Create a wild conspiracy theory for the next 3 overs. Use memes like 'Thala for a reason' or 'Ambani check cleared'."
* Test in Vertex AI Studio and export the Python code.

### Phase 3: Integration & UI (70-100m)
* Create a Streamlit app with:
    * A 'Generate Leak' button.
    * A live feed of the commentary being analyzed.
    * A 'Download Leaked PDF' button.

### Phase 4: Deploy (100-120m)
* `gcloud run deploy` to push the Streamlit container to Google Cloud.

## 5. Success Metrics for Prototype
* Script generated in < 10 seconds.
* Narrative includes at least one specific detail from the current match (e.g., a specific bowler's name).
* The output looks like a "Confidential" document.
