# apt_estimator

Estimates what a bank will appraise a Tbilisi apartment at, from a myhome.ge or ss.ge listing link.

| Folder | What it is |
| --- | --- |
| [`engine/`](engine/) | The estimator: reads the listing and its photos, finds comparable ads in a local copy of the market, prices the flat. Also the market crawler. Python. |
| [`backend/`](backend/) | Users, the per-user quote limit and the request log, in front of the engine. Not built yet. |
| [`frontend/`](frontend/) | The website. Not built yet. |

Each part runs on its own; see each folder's README.

## Run

`make` lists the commands. The main ones: `make test`, `make run` (the API here), `make up` / `make down` (the API in
Docker, at http://localhost:8000/docs), `make login` (Google login for Gemini), `make crawl` (fresh myhome.ge copy,
every 3 days). Docker mounts `engine/data`, `backend/data` and the Google login; none of them is in the image.
