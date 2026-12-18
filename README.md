# Electricity Theft Detection Assistant
 
An assistant for DISCO monitoring teams (Project 3: AI Product MVP, Introduction to Applied AI, Department of Electronics).
 
**Team:** Zubeda Raheem, Fatima Akhtar, Luqman Khan
 
## What it does
1. Answers questions from official documents (NEPRA Consumer Service Manual 2021 and a billing FAQ) and shows the source and page.
2. Calculates unusual changes in consumption (for example readings that drop from 400 to 120 units).
3. Creates inspection requests only after the user presses **Confirm**. Nothing with side effects runs without it.
 
If the documents do not contain the answer, the assistant says so instead of guessing.
 
## Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit chat interface: sources, confirmation, ratings, friendly errors, event log |
| `product.py` | Adapter: `answer()` and `execute_action()` connect the app to the RAG and the agent |
| `theft_server.py` | MCP tool server used by the agent (document search, consumption check, inspection request) |
| `index_chunks.json`, `index_embeddings.npy` | Document index for retrieval |
| `requirements.txt` | Python packages |
| `Lab12_Week12_Analysis_Team.ipynb` | Week 12 analysis notebook (SUS, task success, issues, quality chart) |
 
## Run locally
```
pip install -r requirements.txt
set LLM_API_KEY=your_key_here        (Windows)   |   export LLM_API_KEY=your_key_here   (Mac/Linux)
streamlit run app.py
```
Run it from the folder that contains `app.py`, `product.py` and `theft_server.py`. Never put the key in the code.
 
## Deploy (Streamlit Community Cloud)
1. Push these files to a GitHub repository (`app.py` in the repo root).
2. At share.streamlit.io choose **Create app**, select the repo, branch `main`, main file `app.py`.
3. Under **Advanced settings, Secrets**, add: `LLM_API_KEY = "your_key_here"`.
4. Deploy and test a cited answer, a refusal and a confirmed action. The first question is slow while the embedding model downloads.
 
Live app: [PASTE YOUR STREAMLIT LINK HERE]
Code: [PASTE YOUR GITHUB REPO LINK HERE]
Analysis notebook: [PASTE YOUR KAGGLE NOTEBOOK LINK HERE]
 
## Week 12: MVP and User Testing
- Riskiest assumption: staff will trust an answer because it shows its source (task T1 checks it).
- Users: 5 (2 billing staff, 1 field inspector, 1 customer service officer, 1 new intern); consent recorded; sessions 15 and 16 Dec 2026.
- Task success (finished without help): T1 find the rule 3/5 (95% interval 23% to 88%); T2 size of the change 4/5 (36% to 98%); T3 book an inspection 4/5 (36% to 98%).
- SUS mean 65.5 (68 is average); the 95% interval is about 31 to 100 with n = 5, so we cannot say we are above or below average.
- Top issues (severity x users, blockers first): rule hard to find (3 x 4), percentage change misread (2 x 2), date not saved when booking (3 x 1), unfamiliar term "average billing" (2 x 1). No severity-4 issues.
- Fixed after the AI-assisted design review: no invented steps and show calculations; readable source names; rating buttons hidden during confirmation.
- Planned from the sessions: more visible source line, starter questions, short explanations of terms.
- Quality Weeks 9 to 12: facts 1.00 (W9) and 0.97 (W10); retrieval recall 1.00 (W10); agent task success 0.93 (W11); Week 12 not evaluated. Each week used a different test set.
- App log (team testing, not users): 14 questions, 4 errors, latency p50 6.6 s and p95 25.4 s, 0 ratings, 3 inspection requests confirmed and 0 cancelled.
 
### Non-code work (for individual credit)
- [NAME]: recruiting users and facilitating sessions
- [NAME]: note-taking and analysis notebook
- [NAME]: slides, demo video, deployment
 
## Limits
Five users from four different groups, so no single group is covered well. No quality evaluation was run on the Week 12 app. The feedback log from team testing is not user data. Inspection requests are a prototype and are not sent to a real DISCO system.
 
