# Pre-Submission Checklist (KK34302 Group Assignment 2)

Follow these steps before uploading `[GroupNo]_KK34302_Assignment2.zip` to ITEL:

## 1. Fill in Group Details
1. Open `process/doc_builders/config_group.json`.
2. Replace:
   - `"group_no"`: e.g. `"G04"`
   - `"members"`: Real full names, matric numbers, and verify/customize each member's contribution reflection if needed (supports 4 or 5 members).

## 2. Record & Upload Mandatory Video Demonstration (2–3 Minutes)
1. Follow `process/video_demonstration/VIDEO_SCRIPT_AND_STORYBOARD.md`.
2. Record at 1080p showing:
   - Application folder structure
   - DOS (Java RMI) server + client execution
   - DFS (TCP sockets) upload, list, download across clients
   - DWBS (FastAPI REST) JSON requests & responses
   - Error handling (invalid requests + stopped server)
3. Upload to YouTube as **Unlisted** and copy the `https://youtu.be/...` link.
4. Paste the link into `"youtube_url"` inside `process/doc_builders/config_group.json`.

## 3. Rebuild Report & Slides with Final Info
Run from `process/doc_builders/`:
```powershell
python build_report.py
python build_slides.py
```
Verify:
- `submission/report/KK34302_Assignment2_Technical_Report.pdf` is **8–10 pages** and the YouTube link is clickable.
- `submission/slides/KK34302_Assignment2_Presentation.pdf` (and `.pptx`) has **10–15 slides** and displays your Group No and member names.

## 4. Package Final Zip File
Run from `process/doc_builders/`:
```powershell
powershell -ExecutionPolicy Bypass -File package_submission.ps1
```
This creates `[GroupNo]_KK34302_Assignment2.zip` at the workspace root containing **only** the clean `submission/` deliverables (source code, PDF report, slides, README).

## 5. Submit via ITEL
- Upload `[GroupNo]_KK34302_Assignment2.zip` to ITEL.
- Also paste the clickable YouTube Unlisted URL in the ITEL submission text/comments box as required by Section 5.4.
