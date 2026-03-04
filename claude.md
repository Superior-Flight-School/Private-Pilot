# Private Pilot License Study Project

## Project Overview

This folder contains course materials (PDFs) for a **Private Pilot License (PPL)** class taught by **Superior Flight School** under **FAA Part 141** standards. The goal of this project is to:

1. **Process and organize** the existing PDF lesson materials
2. **Create new study PDFs** — e.g., summaries, flashcard sheets, practice Q&A documents, key terms, etc.
3. **Build a GPT setup guide** — a set of instructions that Dennis (or anyone) can use to configure a Custom GPT in ChatGPT so other students can use it as an interactive study guide for this course

## Folder Structure

```
Private_Pilot/
├── claude.md              ← This file
├── Stage 1/               ← Lessons 1–7 (Fundamentals)
│   ├── PP L1GL1 - Discovering Aviation.pdf
│   ├── PP L2GL2 - Airplane Systems.pdf
│   ├── PP L3GL2x - Airplane Systems - Flight Instruments.pdf
│   ├── PP L4GL3 - Aerodynamic Principles.pdf
│   ├── PP L5 GL4 The Flight Environment.pdf
│   ├── PP L6GL4x - The Flight Environment - Airspace.pdf
│   └── PP L7 GL5 Communications and Flight Information.pdf
├── Stage 2/               ← Lessons 9, 11, 16 (Weather, Regulations)
│   ├── PP L9 GL7 Meteorology for Pilots.pdf
│   ├── PP L11 GL8 FARs.pdf
│   └── PP L16 GL9 - Interpreting Weather Data.pdf
└── Stage 3/               ← Lessons 14–18 (Performance, Navigation, XC Flight)
    ├── PP L14 GL11 - Airplane Performance.pdf
    ├── PP L14 GL11x - Airplane Performance - Weight and Balance.pdf
    ├── PP L15 GL12 Navigation.pdf
    ├── PP L16 GL13 Human Factors.pdf
    ├── PP L17 GL14 Flying Cross-Country.pdf
    └── PP L18 GL14x The Flight.pdf
```

## Lesson Map (GL = Ground Lesson)

| Stage | Lesson | Topic |
|-------|--------|-------|
| 1 | L1 / GL1 | Discovering Aviation |
| 1 | L2 / GL2 | Airplane Systems |
| 1 | L3 / GL2x | Airplane Systems – Flight Instruments |
| 1 | L4 / GL3 | Aerodynamic Principles |
| 1 | L5 / GL4 | The Flight Environment |
| 1 | L6 / GL4x | The Flight Environment – Airspace |
| 1 | L7 / GL5 | Communications and Flight Information |
| 2 | L9 / GL7 | Meteorology for Pilots |
| 2 | L11 / GL8 | FARs (Federal Aviation Regulations) |
| 2 | L16 / GL9 | Interpreting Weather Data |
| 3 | L14 / GL11 | Airplane Performance |
| 3 | L14x / GL11x | Airplane Performance – Weight and Balance |
| 3 | L15 / GL12 | Navigation |
| 3 | L16 / GL13 | Human Factors |
| 3 | L17 / GL14 | Flying Cross-Country |
| 3 | L18 / GL14x | The Flight |

## Completed Work

### ✅ Combined Stage PDFs (completed 2026-03-04)

Three merged PDFs have been created — one per stage — each containing all lessons for that stage in a single file. These are the **primary knowledge files** intended for upload to a Custom GPT.

| File | Lessons | Pages | Size |
|------|---------|-------|------|
| `Stage 1 - Combined.pdf` | L1, L2, L3, L4, L5, L6, L7 | 436 | 54.4 MB |
| `Stage 2 - Combined.pdf` | L9, L11, L16 | 193 | 22.5 MB |
| `Stage 3 - Combined.pdf` | L14, L14x, L15, L16, L17, L18 | 260 | 41.3 MB |

Each combined PDF contains:
- **Cover / Table of Contents page** listing all lessons with page numbers and AI usage instructions
- **Lesson separator page** before each lesson — clearly labels lesson number (e.g. L2), ground lesson reference (e.g. GL2), and full title so an AI can locate and scope answers to a specific lesson
- **PDF bookmarks / outline** for one-click navigation to each lesson
- **Embedded metadata** with lesson keywords for AI retrieval

The script that generated these is saved at `merge_stages.py`. Re-run it any time source PDFs change:
```
python3 merge_stages.py
```

### AI Reference Format

When using the combined PDFs with an AI, lessons can be referenced as:
- `"L2 – Airplane Systems"` (lesson number + title)
- `"GL2"` (ground lesson reference alone)
- `"Lesson 2"` (plain English)
- `"Stage 1"` (entire stage)

## Remaining Deliverables

- **ChatGPT Custom GPT setup guide** — system prompt, knowledge file upload instructions, and configuration guide so students can use a GPT as an interactive study tool for this Part 141 course ← **NEXT UP**
- **Study PDFs** per lesson or stage — summaries, key terms, flashcard sheets, practice Q&A (optional / future)

## Notes

- Student: Dennis Hurst (dennis.hurst@gmail.com)
- School: Superior Flight School
- Program type: FAA Part 141
- All source PDFs are in the `Stage 1`, `Stage 2`, and `Stage 3` subfolders
- Combined PDFs are at the root of this folder
